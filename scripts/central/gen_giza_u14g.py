# -*- coding: utf-8 -*-
"""Giza zone U14 girls page (p/z-gz-u14-girls.html): results and standings rebuilt from the DB.
Owner decision via Main (20 Dec 2026): the page stopped at 4 Dec and kept five duplicated result
blocks. This rewrites one results block (every stage, every match) and the standings table from
the central DB. Idempotent: the block is marked and replaced in place.
Usage: gen_giza_u14g.py [ROOT]
"""
import io, os, re, sqlite3, sys
from collections import defaultdict

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
PAGE = os.path.join(ROOT, 'p/z-gz-u14-girls.html')
TID = 26
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
TD = 'padding:8px 6px;border-bottom:1px solid #eee;text-align:center'
TH = ('padding:8px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;'
      'background:#FFF4E8;white-space:nowrap')

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
teams = {r['id']: (r['name_ar'], r['slug']) for r in db.execute('select id,name_ar,slug from teams')}
venues = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from venues')}
stages = [dict(r) for r in db.execute('select id,name_ar,display_ar,ordinal from stages where tournament_id=? order by ordinal', (TID,))]
rows = [dict(r) for r in db.execute("""select id,stage_id,match_date,match_time,team_a_id,team_b_id,score_a,score_b,
        status,venue_id from matches where tournament_id=? order by match_date, id""", (TID,))]

def ar_date(iso):
    y, m, d = [int(x) for x in iso.split('-')]
    import datetime
    wd = AR_D[datetime.date(y, m, d).weekday()]
    return '%s %d %s' % (wd, d, AR_M[m - 1])

def tlink(tid):
    name, slug = teams.get(tid, ('—', None))
    if slug:
        return '<a class="tl" href="t-%s.html">%s</a>' % (slug, name)
    return name

def results_html():
    out = ['<!--gz-u14g-db-start-->']
    for st in stages:
        ms = [r for r in rows if r['stage_id'] == st['id']]
        if not ms:
            continue
        label = st['display_ar'] or st['name_ar']
        dates = [r['match_date'] for r in ms]
        n = len(ms)
        word = 'مباراة واحدة' if n == 1 else ('مباراتان' if n == 2 else ('%d مباريات' % n if n <= 10 else '%d مباراة' % n))
        out.append('<h2>%s <span style="font-size:14px;color:#666;font-weight:400">(%s – %s · %s)</span></h2>'
                   % (label, ar_date(dates[0]), ar_date(dates[-1]), word))
        out.append('<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0">'
                   '<table style="border-collapse:collapse;width:100%%;min-width:480px;font-size:14px;direction:rtl">'
                   '<thead><tr><th style="%s">التاريخ</th><th style="%s">الفريق الأول</th><th style="%s">النتيجة</th>'
                   '<th style="%s">الفريق الثاني</th><th style="%s">الملعب</th></tr></thead><tbody>' % (TH, TH, TH, TH, TH))
        for r in ms:
            sc = ('<b dir="ltr">%d - %d</b>' % (r['score_a'], r['score_b'])) if r['score_a'] is not None else ''
            out.append('<tr><td style="%s">%s</td><td style="%s;text-align:right">%s</td><td style="%s">%s</td>'
                       '<td style="%s;text-align:right">%s</td><td style="%s">%s</td></tr>'
                       % (TD, ar_date(r['match_date']), TD, tlink(r['team_a_id']), TD, sc,
                          TD, tlink(r['team_b_id']), TD, venues.get(r['venue_id'], '')))
        out.append('</tbody></table></div>')
    out.append('<!--gz-u14g-db-end-->')
    return ''.join(out)

def standings_html():
    last = stages[-1]['id']
    ms = [r for r in rows if r['stage_id'] == last and r['score_a'] is not None]
    S = defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
    for r in ms:
        a, b, sa, sb = r['team_a_id'], r['team_b_id'], r['score_a'], r['score_b']
        for t in (a, b):
            S[t]['p'] += 1
        S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
        if sa > sb:
            S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += 1
        else:
            S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += 1
    order = sorted(S.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
    out = ['<!--gz-u14g-std-start--><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px">'
           '<thead><tr><th style="%s">#</th><th style="%s">الفريق</th><th style="%s">لعب</th><th style="%s">فوز</th>'
           '<th style="%s">خسارة</th><th style="%s">له</th><th style="%s">عليه</th><th style="%s">الفارق</th>'
           '<th style="%s">النقاط</th></tr></thead><tbody>' % ((TH,) * 9)]
    for i, (t, d) in enumerate(order, 1):
        out.append('<tr><td style="%s">%d</td><td style="%s;text-align:right">%s</td><td style="%s">%d</td>'
                   '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td>'
                   '<td style="%s">%+d</td><td style="%s"><b>%d</b></td></tr>'
                   % (TD, i, TD, tlink(t), TD, d['p'], TD, d['w'], TD, d['l'], TD, d['pf'], TD, d['pa'],
                      TD, d['pf'] - d['pa'], TD, d['pts']))
    out.append('</tbody></table><!--gz-u14g-std-end-->')
    return ''.join(out)

s = io.open(PAGE, encoding='utf-8').read()
orig = s
# 1) collapse every old results block (five duplicated ones) into one fresh block
s = re.sub(r'<!--gz-u14g-res-start-->.*?<!--gz-u14g-res-end-->', '', s, flags=re.S)
s = re.sub(r'<h2>الدور قبل النهائي \(نتائج 4 ديسمبر 2026\)</h2>.*?</table></div>', '', s, flags=re.S)
s = re.sub(r'<!--gz-u14g-db-start-->.*?<!--gz-u14g-db-end-->', '', s, flags=re.S)
m = re.search(r'(<h1 class=.post-title entry-title.>[^<]*</h1>)', s)
s = s[:m.end()] + results_html() + s[m.end():]
# 2) standings table under the «الترتيب» heading
s = re.sub(r'<!--gz-u14g-std-start-->.*?<!--gz-u14g-std-end-->', '', s, flags=re.S)
m = re.search(r'<h[23][^>]*>\s*الترتيب\s*</h[23]>', s)
if m:
    t = re.search(r'<table[^>]*>.*?</table>', s[m.end():], re.S)
    if t:
        s = s[:m.end()] + s[m.end():m.end() + t.start()] + standings_html() + s[m.end() + t.end():]
if s != orig:
    io.open(PAGE, 'w', encoding='utf-8').write(s)
print('gen_giza_u14g: %s (%d matches, %d stages)' % ('page rewritten' if s != orig else 'no change', len(rows), len(stages)))
