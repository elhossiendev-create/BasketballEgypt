# -*- coding: utf-8 -*-
"""Homepage WBLA 2026 block, built from the database (owner via Main, 2026-12-14).

A finished match shows as a result card (teams + score + date + group + link to the match
page); a match that has not been played yet shows as a preview. Newest result first, then the
next fixtures. Nothing is typed by hand: the block is regenerated from the DB.
Run: python3 scripts/wbla_home_results.py [ROOT] [--dry]
"""
import io, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
DB = '/tmp/central/multi_v3.db'
if not os.path.exists(DB):
    DB = '/home/sandbox/basketball/central/multi_v3.db'
CLUBS = {c['team_id']: c for c in json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']}
GROUP_AR = {275: 'المجموعة الأولى', 276: 'المجموعة الثانية', 277: 'المجموعة الثالثة'}
GROUP_EN = {275: 'Group A', 276: 'Group B', 277: 'Group C'}
MONTH_AR = {12: 'ديسمبر'}
DAY_AR = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
DAY_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MONTH_EN = {12: 'December'}
AR_D = '٠١٢٣٤٥٦٧٨٩'


def ar_num(n):
    return ''.join(AR_D[int(ch)] if ch.isdigit() else ch for ch in str(n))


def short_ar(tid):
    c = CLUBS.get(tid)
    if not c:
        return 'فريق %s' % tid
    m = re.search(r'\(([^)]+)\)', c['ar'])
    return m.group(1) if m else c['ar_full']


def short_en(tid):
    c = CLUBS.get(tid)
    return c['en'] if c else str(tid)


def ar_date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return '%s %s %s' % (ar_num(d.day), MONTH_AR[d.month], ar_num(d.year))


def en_date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return '%d %s %d' % (d.day, MONTH_EN[d.month], d.year)


def hh_ar(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    return '%s:%s %s' % (ar_num(h % 12 or 12), ar_num(m), 'صباحًا' if h < 12 else 'مساءً')


def hh_en(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    return '%d:%s %s' % (h % 12 or 12, m, 'am' if h < 12 else 'pm')


db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = db.execute("""select id,match_date,match_time,group_id,team_a_id,team_b_id,score_a,score_b,status,is_walkover
    from matches where tournament_id=115 and status!='cancelled'
    order by match_date desc, ifnull(match_time,'99:99') desc, id desc""").fetchall()

results = [r for r in rows if r['score_a'] is not None and r['status'] == 'finished']
import datetime as _dt
_today = _dt.date.today().isoformat()
upcoming = sorted([r for r in rows if r['score_a'] is None and r['status'] != 'cancelled'
                   and (r['match_date'] or '') >= _today],
                  key=lambda r: (r['match_date'], r['match_time'] or '99:99'))


WIN = 'color:#0B7A3B;font-weight:900'


def team_span(name, is_winner, lang):
    if is_winner:
        return '<b style="%s">%s <span style="font-size:12px">✓</span></b>' % (WIN, name)
    return '<span>%s</span>' % name


def card(href, kicker, head):
    return ('<a href="%s" style="background:#FFF4E8;border-radius:12px;padding:10px 12px;color:#1B2A41;'
            'text-decoration:none;display:block">'
            '<small style="display:block;color:#E8590C;font-weight:800;font-size:12px">%s</small>'
            '<span style="display:block;margin-top:4px;font-weight:700;font-size:15px;line-height:1.5">%s</span></a>'
            % (href, kicker, head))


def build(lang):
    cards = []
    for r in results[:4]:
        sa, sb = r['score_a'], r['score_b']
        note = ' (انسحاب)' if r['is_walkover'] else ''
        note_en = ' (forfeit)' if r['is_walkover'] else ''
        if lang == 'ar':
            kicker = 'النتيجة · %s · %s' % (ar_date(r['match_date']), GROUP_AR.get(r['group_id'], ''))
            aw, bw = sa > sb, sb > sa
            head = '%s %s–%s %s%s' % (team_span(short_ar(r['team_a_id']), aw, 'ar'), ar_num(sa), ar_num(sb),
                                      team_span(short_ar(r['team_b_id']), bw, 'ar'), note)
        else:
            kicker = 'Result · %s · %s' % (en_date(r['match_date']), GROUP_EN.get(r['group_id'], ''))
            aw, bw = sa > sb, sb > sa
            head = '%s %d-%d %s%s' % (team_span(short_en(r['team_a_id']), aw, 'en'), sa, sb,
                                      team_span(short_en(r['team_b_id']), bw, 'en'), note_en)
        cards.append(card('p/m-%d.html' % r['id'], kicker, head))
    for r in upcoming[:2]:
        if lang == 'ar':
            kicker = 'قادمة · %s%s · %s' % (ar_date(r['match_date']),
                                            (' ' + hh_ar(r['match_time'])) if r['match_time'] else '',
                                            GROUP_AR.get(r['group_id'], ''))
            head = '%s × %s' % (short_ar(r['team_a_id']), short_ar(r['team_b_id']))
        else:
            kicker = 'Upcoming · %s%s · %s' % (en_date(r['match_date']),
                                               (' ' + hh_en(r['match_time'])) if r['match_time'] else '',
                                               GROUP_EN.get(r['group_id'], ''))
            head = '%s v %s' % (short_en(r['team_a_id']), short_en(r['team_b_id']))
        cards.append(card('p/m-%d.html' % r['id'], kicker, head))
    if lang == 'ar':
        head_html = ('<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap">'
                     '<h2 style="margin:0;font-size:21px;color:#FFF4E8;font-weight:800">بطولة إفريقيا للأندية سيدات 2026 (WBLA)</h2>'
                     '<a href="p/wbla-2026.html" style="color:#E8590C;font-weight:800;text-decoration:none;font-size:15px">صفحة البطولة ←</a></div>'
                     '<p style="margin:6px 0 12px;font-size:14px;opacity:.92">١١ إلى ٢٠ ديسمبر في القاهرة — النتايج أولًا بأول</p>')
        block = ('<!--WBLA-NEWS--><section class="wnb" dir="rtl" style="margin:0 0 16px;background:#1B2A41;border-radius:16px;'
                 'padding:16px 18px;color:#FFF4E8;text-align:right">%s<div style="display:grid;gap:10px;'
                 'grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">%s</div></section><!--/WBLA-NEWS-->') % (head_html, ''.join(cards))
    else:
        head_html = ('<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap">'
                     '<h2 style="margin:0;font-size:21px;color:#FFF4E8;font-weight:800">FIBA Women\'s Basketball League Africa 2026</h2>'
                     '<a href="p/en-wbla-2026.html" style="color:#E8590C;font-weight:800;text-decoration:none;font-size:15px">Tournament page →</a></div>'
                     '<p style="margin:6px 0 12px;font-size:14px;opacity:.92">11-20 December in Cairo — results as they happen</p>')
        block = ('<!--WBLA-NEWS--><section class="wnb" dir="ltr" style="margin:0 0 16px;background:#1B2A41;border-radius:16px;'
                 'padding:16px 18px;color:#FFF4E8;text-align:left">%s<div style="display:grid;gap:10px;'
                 'grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">%s</div></section><!--/WBLA-NEWS-->') % (head_html, ''.join(cards))
    return block


for path, lang in (('index.html', 'ar'), ('en/index.html', 'en')):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read()
    pat = re.compile(r'<!--WBLA-NEWS-->.*?<!--/WBLA-NEWS-->', re.S)
    new = build(lang)
    if pat.search(s):
        s2 = pat.sub(lambda m: new, s, count=1)
    else:
        i = s.find('<div class="news"')
        s2 = s[:i] + new + s[i:] if i > 0 else s.replace('</body>', new + '</body>', 1)
    if s2 != s and not DRY:
        io.open(p, 'w', encoding='utf8').write(s2)
    print(path, 'updated' if s2 != s else 'unchanged')
print('results:', len(results), 'upcoming:', len(upcoming))
