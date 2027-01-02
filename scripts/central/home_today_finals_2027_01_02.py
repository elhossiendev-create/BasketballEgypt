# -*- coding: utf-8 -*-
"""الرئيسية: كارت «نتايج النهاردة» + كارت «جداول النهائيات» — قرار المالك ٢ يناير ٢٠٢٧.

• نتايج النهاردة: كل ماتش خلص النهاردة واتسجلت نتيجته، بيتحسب من الداتابيز في كل بيلد،
  فبيتحدث أوتوماتيك وبيفضى لوحده لما اليوم يخلص.
• جداول النهائيات: ترتيب مراحل النهائيات (الجيزة ناشئين ١٦ / القاهرة ناشئات ١٦ المراكز ١–٤ /
  إسكندرية ناشئات ١٦) — فوز ٢ وخسارة ١، من غير أي كلام عن الفرق اللي لسه ما لعبتش.
ونفس الجداول بتتحط فوق الماتشات على صفحة كل مرحلة. idempotent بمarkers.
Usage: home_today_finals_2027_01_02.py [ROOT] [--apply]
"""
import datetime, os, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
STAGES = [(353, 'الجيزة — ناشئين تحت ١٦ — الدور النهائي'),
          (345, 'القاهرة — ناشئات تحت ١٦ — المراكز ١–٤'),
          (281, 'الإسكندرية — ناشئات تحت ١٦')]
# الرئيسية: جداول النهائيات بس (الإسكندرية مجموعة عادية — جدولها على صفحة المرحلة فقط)
HOME_STAGES = STAGES[:2]
HSTART, HEND = '<!--TODAY:start-->', '<!--TODAY:end-->'
FSTART, FEND = '<!--FINALS:start-->', '<!--FINALS:end-->'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
today = datetime.date.today().isoformat()


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def table(rows, note=''):
    td = '<td style="padding:4px;border-bottom:1px solid #f3f3f3">%s</td>'
    head = ('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr>'
            + ''.join('<th style="border-bottom:1px solid #eee;padding:4px;text-align:right">%s</th>' % h
                      for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'النقاط')) + '</tr></thead><tbody>')
    body = ''
    for i, (name, r) in enumerate(rows, 1):
        body += ('<tr>' + td % i + td % esc(name) + td % r[0] + td % r[1] + td % r[2] + td % r[3] + '</tr>')
    tail = ('<div style="font-size:11px;opacity:.8;margin-top:4px">%s</div>' % note) if note else ''
    return head + body + '</tbody></table>' + tail


def standings(stage_id):
    ms = list(c.execute('''select m.score_a, m.score_b, ta.name_ar a, tb.name_ar b
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.stage_id=?''', (stage_id,)))
    tab = {}
    for m in ms:
        tab.setdefault(m['a'], [0, 0, 0, 0]); tab.setdefault(m['b'], [0, 0, 0, 0])
        if m['score_a'] is None:
            continue
        tab[m['a']][0] += 1; tab[m['b']][0] += 1
        if m['score_a'] > m['score_b']:
            tab[m['a']][1] += 1; tab[m['a']][3] += 2; tab[m['b']][2] += 1; tab[m['b']][3] += 1
        else:
            tab[m['b']][1] += 1; tab[m['b']][3] += 2; tab[m['a']][2] += 1; tab[m['a']][3] += 1
    rows = sorted(tab.items(), key=lambda kv: (-kv[1][3], -kv[1][1], kv[0]))
    return rows, len(ms)


# ---------- جداول النهائيات على صفحات المراحل ----------
for sid, label in STAGES:
    path = os.path.join(ROOT, 'p', 'st-%d.html' % sid)
    if not os.path.exists(path):
        print('missing', path); continue
    rows, nm = standings(sid)
    block = ('<!--FST%d:start--><h2 style="font-size:17px;margin:18px 0 8px">جدول ترتيب المرحلة</h2>'
             '<div class="tw" style="overflow-x:auto">%s</div><!--FST%d:end-->'
             % (sid, table(rows, 'فوز ٢ · خسارة ١'), sid))
    s = open(path, encoding='utf8').read()
    orig = s
    # شيل أي بلوك قديم الأول (حتى لو اتحط في مكان غلط)
    if '<!--FST%d:start-->' % sid in s and '<!--FST%d:end-->' % sid in s:
        i = s.index('<!--FST%d:start-->' % sid); j = s.index('<!--FST%d:end-->' % sid) + len('<!--FST%d:end-->' % sid)
        s = s[:i] + s[j:]
    import re as _re
    m = _re.search(r'<h2[^>]*>\s*المباريات\s*</h2>', s)
    if m:
        s = s[:m.start()] + block + s[m.start():]
    else:
        print('no matches heading in', path)
    if s != orig and APPLY:
        open(path, 'w', encoding='utf8').write(s)
    print('stage %s: %d team(s), %d match(es)' % (sid, len(rows), nm))

# ---------- الرئيسية ----------
home = os.path.join(ROOT, 'index.html')
s = open(home, encoding='utf8').read()
orig = s

# كارت نتايج النهاردة
ms = list(c.execute('''select m.score_a, m.score_b, ta.name_ar a, tb.name_ar b, tr.name_ar tour
    from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
    join tournaments tr on tr.id=m.tournament_id
    where m.match_date=? and m.score_a is not null order by m.match_time''', (today,)))
if ms:
    items = ''.join('<div style="display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-bottom:1px solid #f3f3f3;font-size:13px">'
                    '<span>%s <b>%s – %s</b> %s</span><span style="opacity:.75;font-size:11px">%s</span></div>'
                    % (esc(m['a']), m['score_a'], m['score_b'], esc(m['b']), esc(m['tour'])[:40]) for m in ms)
    today_card = ('<div class="card" style="margin:0 0 16px"><h2>نتايج النهاردة</h2>'
                  '<div style="max-height:320px;overflow:auto">%s</div></div>' % items)
else:
    today_card = '<div class="card" style="margin:0 0 16px"><h2>نتايج النهاردة</h2><div style="font-size:13px;opacity:.8">لسه مفيش نتايج مسجلة النهاردة.</div></div>'

tables = ''
for sid, label in HOME_STAGES:
    rows, nm = standings(sid)
    tables += ('<div style="margin:0 0 14px"><div style="font-size:13px;font-weight:800;margin:0 0 4px">%s</div>%s</div>'
               % (label, table(rows, 'فوز ٢ · خسارة ١')))
finals_card = ('<div class="card" style="margin:0 0 16px"><h2>جداول النهائيات</h2>'
               '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px">%s</div></div>' % tables)

block = HSTART + today_card + FSTART + finals_card + FEND + HEND
if HSTART in s and HEND in s:
    i = s.index(HSTART); j = s.index(HEND) + len(HEND)
    s = s[:i] + block + s[j:]
else:
    anchor = '<h2 class="sec">آخر الأخبار</h2>'
    s = s.replace(anchor, block + anchor, 1)
if s != orig and APPLY:
    open(home, 'w', encoding='utf8').write(s)
print('home: %d finished match(es) today' % len(ms))
