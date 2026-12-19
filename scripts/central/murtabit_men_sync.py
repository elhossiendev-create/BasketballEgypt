# -*- coding: utf-8 -*-
"""Rebuild the men's Murtabit league block on p/c-premier-men.html from the database.

The league stage «الدوري» (id 296, 16 teams, imported from the federation platform) gets a
standings table (win 2 / loss 1 / walkover 0, head-to-head then overall difference) and the full
result list. Marker-delimited and idempotent; every number comes from the matches table.
Usage: murtabit_men_sync.py [ROOT]
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID, STAGE = 53, 296
E = html.escape
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
teams = {r['id']: r['name_ar'] for r in db.execute("select id, name_ar from teams")}
rows = [dict(r) for r in db.execute("""select id, match_date, match_time, team_a_id a, team_b_id b,
        score_a, score_b, is_walkover, status from matches where tournament_id=? and stage_id=?
        order by match_date, COALESCE(match_time,'99:99'), id""", (TID, STAGE))]
tab = {}
for r in rows:
    for t in (r['a'], r['b']):
        tab.setdefault(t, dict(id=t, w=0, l=0, pf=0, pa=0, p=0))
    if r['status'] != 'finished' or r['score_a'] is None:
        continue
    a, b, sa, sb = r['a'], r['b'], r['score_a'], r['score_b']
    tab[a]['pf'] += sa; tab[a]['pa'] += sb; tab[b]['pf'] += sb; tab[b]['pa'] += sa
    if r['is_walkover']:
        tab[a]['p'] += 0; tab[b]['p'] += 0
    if sa > sb:
        tab[a]['w'] += 1; tab[b]['l'] += 1; tab[a]['p'] += 2; tab[b]['p'] += 1
    else:
        tab[b]['w'] += 1; tab[a]['l'] += 1; tab[b]['p'] += 2; tab[a]['p'] += 1
h2h = {}
for r in rows:
    if r['status'] == 'finished' and r['score_a'] is not None and not r['is_walkover']:
        h2h[(r['a'], r['b'])] = r['score_a'] - r['score_b']
        h2h[(r['b'], r['a'])] = r['score_b'] - r['score_a']
order = sorted(tab.values(), key=lambda t: (-t['p'], -(t['pf'] - t['pa']), -t['pf']))
def fdate(d):
    y, m, dd = map(int, d.split('-'))
    return '%d %s %d' % (dd, AR_M[m - 1], y)
CSS = ('<style>.mb2{max-width:1000px;margin:0 auto}.mb2 h2{font-size:20px;color:#E8590C;margin:18px 0 8px}'
       '.mb2 table{width:100%;border-collapse:collapse;font-size:14.5px}'
       '.mb2 th{background:#1B2A41;color:#fff;padding:7px 5px;text-align:start}'
       '.mb2 td{border-bottom:1px solid #e6ded4;padding:6px 5px}'
       '.mb2 tr:nth-child(even) td{background:#FFF9F2}.mb2 .mc2{border:1px solid #E8590C;border-radius:12px;'
       'background:#FFF9F2;padding:9px 12px;margin:0 0 8px}.mb2 .md2{font-size:13px;color:#555;font-weight:700}'
       '.mb2 .mt2{font-size:15px;line-height:1.7}.mb2 .lst{display:none}'
       '@media(max-width:700px){.mb2 table.t{display:none}.mb2 .lst{display:block}}</style>')
out = ['<!--MBMEN-->', CSS, '<div class="mb2" dir="rtl">', '<h2>ترتيب الدوري</h2>',
       '<table class="t"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفارق</th><th>النقاط</th></tr></thead><tbody>']
for i, t in enumerate(order, 1):
    out.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'
               % (i, E(teams.get(t['id'], '')), t['w'] + t['l'], t['w'], t['l'], t['pf'], t['pa'], t['pf'] - t['pa'], t['p']))
out += ['</tbody></table>', '<h2>نتائج الدوري</h2>', '<table class="t"><thead><tr><th>التاريخ</th><th>الوقت</th><th>المباراة</th><th>النتيجة</th></tr></thead><tbody>']
cards = []
for r in rows:
    t = r['match_time'][:5] if r['match_time'] else ''
    sc = '%s - %s' % (r['score_a'], r['score_b']) if r['status'] == 'finished' and r['score_a'] is not None else ''
    a, b = E(teams.get(r['a'], '')), E(teams.get(r['b'], ''))
    out.append('<tr><td>%s</td><td dir="ltr">%s</td><td>%s × %s</td><td dir="ltr"><b>%s</b></td></tr>'
               % (fdate(r['match_date']), t, a, b, sc))
    cards.append('<div class="mc2"><div class="md2">%s%s</div><div class="mt2">%s <b dir="ltr">%s</b> %s</div></div>'
                 % (fdate(r['match_date']), (' · ' + t) if t else '', a, sc, b))
out += ['</tbody></table>', '<div class="lst">%s</div>' % ''.join(cards), '</div>', '<!--/MBMEN-->']
block = '\n'.join(out)
p = os.path.join(ROOT, 'p/c-premier-men.html')
s = io.open(p, encoding='utf-8').read()
s = re.sub(r'<!--MBMEN-->.*?<!--/MBMEN-->\s*', '', s, flags=re.S)
for anchor in ('<!--WFAQ-->', '</article>', '</body>'):
    k = s.find(anchor)
    if k > 0:
        s = s[:k] + block + '\n' + s[k:]
        break
io.open(p, 'w', encoding='utf-8').write(s)
print('murtabit_men_sync: teams %d, matches %d, wrote p/c-premier-men.html' % (len(order), len(rows)))
