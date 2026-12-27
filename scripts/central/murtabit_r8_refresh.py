# -*- coding: utf-8 -*-
"""z-ebf-murtabit-r8.html — rebuild the merged <!--T88--> section from the DB (t87 women + t88 U16 girls).

Why: comp_page_gen.py writes that merged section once and then skips the page forever, so every result
recorded after it was written was missing from the page that is the Murtabit hub (the women's final on
26 Dec, the 19 Dec placement games, the U16 girls' final series). This regenerates the section from the
DB and keeps the page's own shell, share block and last-updated line.

Idempotent: the section is rebuilt from scratch between <!--T88--> and the last-updated paragraph.
Usage: murtabit_r8_refresh.py ROOT
"""
import html
import importlib.util
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = ROOT + '/p/z-ebf-murtabit-r8.html'
DB = '/tmp/central/multi_v3.db'
TOURS = (87, 88)
E = html.escape


def ld(n):
    s = importlib.util.spec_from_file_location(n, '/tmp/central/%s.py' % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


MC = ld('match_card'); TL = ld('team_link')
MC.load_coaches(); MC.load_stages()
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

TH = 'border:1px solid #bbb;padding:4px;background:#eee'
TD = 'border:1px solid #bbb;padding:4px'

body = []
body.append('<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;'
            'margin:12px 0">الرياضة الآمنة وحماية اللاعبات: <a href="safety-girls-code.html">مدونة السلوك 2025 '
            'لحماية اللاعبات والفتيات</a> — قواعد ملزمة وقنوات شكوى لحماية النساء والفتيات في المنشآت الرياضية.</p>')

# standings: the women's stage keeps its group points table (t88's own tables live on the group pages)
for gid, gn in c.execute('select g.id,g.name_ar from groups g join stages s on s.id=g.stage_id '
                         'where s.tournament_id=87 order by g.ordinal'):
    rows = c.execute('select gp.rank,gp.team_id,tm.name_ar,gp.total_pts from group_points gp '
                     'join teams tm on tm.id=gp.team_id where gp.group_id=? order by gp.rank', (gid,)).fetchall()
    if not rows:
        continue
    body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">ترتيب %s</h3><div class="tw">'
                '<table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>'
                '<th style="%s">#</th><th style="%s">الفريق</th><th style="%s">مجموع النقاط</th></tr></thead><tbody>'
                % (E(gn.split(' (')[0]), TH, TH, TH))
    for rk, tmid, nm, pts in rows:
        lk = TL.get(ROOT, 87, tmid)
        cell = '<a class="tl" href="%s">%s</a>' % (lk, E(nm)) if lk else E(nm)
        body.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%d</td></tr>'
                    % (TD, rk, TD, cell, TD, pts))
    body.append('</tbody></table></div>')

# a knockout stage with no match yet says so instead of showing nothing
for sid, sn in c.execute('select id,name_ar from stages where tournament_id in (87,88) and has_standings=0 '
                         'order by ordinal'):
    if c.execute('select count(*) from matches where stage_id=?', (sid,)).fetchone()[0] == 0:
        body.append('<p style="color:#555">مرحلة %s: تُحدد الفرق والمواعيد بعد نهاية المرحلة السابقة.</p>' % E(sn))

# the Murtabit final is decided by the combined senior + U16 girls results: show the series as it
# stands, one line per category, and never a champion (owner via Main, 27 Dec 2026)
finals = c.execute("""select t.name_ar tname,a.name_ar an,sa.name_ar wn,m.score_a,m.score_b,m.match_date
      from matches m join stages s on s.id=m.stage_id join tournaments t on t.id=m.tournament_id
      join teams a on a.id=m.team_a_id join teams b on b.id=m.team_b_id
      join teams sa on sa.id=(case when m.score_a>m.score_b then m.team_a_id else m.team_b_id end)
      where s.tournament_id in (87,88) and s.name_ar='الدور النهائي' and m.status='finished'
        and m.score_a is not null order by m.match_date,m.id""").fetchall()
if finals:
    wins = {}
    lines = []
    for tname, an, wn, sa, sb, d in finals:
        wins[wn] = wins.get(wn, 0) + 1
        cat = 'الكبار' if 'سيدات' in (tname or '') else 'ناشئات تحت ١٦'
        lines.append('%s (%s) %d–%d' % (wn, cat, max(sa, sb), min(sa, sb)))
    score = ' · '.join('%s %d' % (k, v) for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))
    body.append('<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;'
                'margin:12px 0"><b>سلسلة نهائي دوري المرتبط:</b> اللقب بيتحسم بمجموع نتايج الكبار وناشئات تحت ١٦ '
                'مع بعض — كل لقاء بيتحسب للفريق الفايز في فئته. المسجل لحد دلوقتي: %s. '
                '<b>السلسلة %s</b>، ومفيش بطل لحد ما السلسلة تخلص.</p>' % (' · '.join(lines), score))

body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">المباريات</h3>')
for m in c.execute("""select m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,
        coalesce(ta.name_ar,m.slot_a) na,coalesce(tb.name_ar,m.slot_b) nb,ta.id ia,tb.id ib,
        v.name_ar vn,v.map_url vmu,m.id mid,m.stage_id sid,m.tournament_id tid
      from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
      left join venues v on v.id=m.venue_id
      where m.tournament_id in (87,88) and m.status!='cancelled'
      order by m.match_date is null,m.match_date,m.match_time,m.id"""):
    pa = TL.get(ROOT, m['tid'], m['ia']) if m['ia'] else None
    pb = TL.get(ROOT, m['tid'], m['ib']) if m['ib'] else None
    mh = 'm-%d.html' % m['mid'] if os.path.exists(ROOT + '/p/m-%d.html' % m['mid']) else None
    body.append(MC.card(MC.label_for(m['tid'], m['sid']), m['d'], m['tm'], m['na'], pa, m['nb'], pb,
                        m['vn'] or None, m['vmu'] or None, m['st'] == 'postponed', pref='', href=mh,
                        score=(m['sa'], m['sb'], bool(m['wo'])) if m['st'] == 'finished' else None,
                        mid=m['mid'] if mh else None, tids=(m['ia'], m['ib'])))

s = open(PAGE, encoding='utf-8').read()
i = s.find('<!--T88-->')
if i < 0:
    print('T88 marker missing in', PAGE)
    sys.exit(1)
j = s.find('<p class="dt"', i)
if j < 0:
    j = s.find('<!--SHR-->', i)
if j < 0:
    print('no end anchor after T88 in', PAGE)
    sys.exit(1)
section = '<!--T88-->' + ''.join(body)
s = s[:i] + section + s[j:]

last, n = c.execute("select max(match_date), count(*) from matches where tournament_id in (87,88) and "
                    "status='finished' and score_a is not null").fetchone()
if last:
    AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر',
                 'نوفمبر', 'ديسمبر']
    AR_DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
    import datetime as _dt
    d = _dt.date.fromisoformat(last)
    s = re.sub(r'آخر تحديث للبيانات:[^<]*',
               'آخر تحديث للبيانات: %s %d %s %d — آخر نتيجة مسجلة على الصفحة (%d نتيجة).'
               % (AR_DAYS[d.weekday()], d.day, AR_MONTHS[d.month - 1], d.year, n), s, count=1)

open(PAGE, 'w', encoding='utf-8').write(s)
print('murtabit r8 section rebuilt: %d matches, last %s, %d results' % (
    c.execute('select count(*) from matches where tournament_id in (87,88) and status!="cancelled"').fetchone()[0], last, n))
