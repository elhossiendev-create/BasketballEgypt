# -*- coding: utf-8 -*-
"""جدول «الدور النهائي» في صفحات بطولات البحيرة، بعد جدول الدور التمهيدي (قرار المالك ٢ يناير ٢٠٢٧).

«الدور النهائي» دورة مجمعة منفصلة عن التمهيدي، جدولها بيتحسب من الماتشات المسجلة في مرحلتها
(فوز ٢ / خسارة ١)، والبطل من متصدرها. idempotent: البلوك بيتكتب بين ماركرز ويتستبدل كل مرة.

Usage: beheira_finals_table_2027_01_02.py [ROOT] [--apply]
"""
import os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
PAGES = [(25, 'p/z-bhr-u14-boys.html'), (29, 'p/z-bhr-u14-girls.html'), (33, 'p/z-bhr-u16-boys.html'),
         (41, 'p/z-bhr-u18-boys.html'), (49, 'p/z-bhr-u20-boys.html')]
STAGE = 'الدور النهائي'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
TH = ('<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>')
TD = '<td style="border:1px solid #bbb;padding:4px">%s</td>'

for tid, rel in PAGES:
    stage = c.execute('select id from stages where tournament_id=? and name_ar=?', (tid, STAGE)).fetchone()
    if not stage:
        print('no finals stage for', tid); continue
    rows = list(c.execute('''select ta.name_ar a, tb.name_ar b, m.score_a sa, m.score_b sb
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.tournament_id=? and m.stage_id=?''', (tid, stage['id'])))
    tab = {}
    for r in rows:
        tab.setdefault(r['a'], [0, 0, 0, 0]); tab.setdefault(r['b'], [0, 0, 0, 0])
        if r['sa'] is None:
            continue
        tab[r['a']][0] += 1; tab[r['b']][0] += 1
        if r['sa'] > r['sb']:
            tab[r['a']][1] += 1; tab[r['a']][3] += 2; tab[r['b']][2] += 1; tab[r['b']][3] += 1
        else:
            tab[r['b']][1] += 1; tab[r['b']][3] += 2; tab[r['a']][2] += 1; tab[r['a']][3] += 1
    order = sorted(tab.items(), key=lambda kv: (-kv[1][3], -kv[1][1], kv[0]))
    body = ''.join('<tr>' + TD % i + TD % name + TD % v[0] + TD % v[1] + TD % v[2] + TD % v[3] + '</tr>'
                   for i, (name, v) in enumerate(order, 1))
    table = ('<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
             + TH % '#' + TH % 'الفريق' + TH % 'لعب' + TH % 'فوز' + TH % 'خسارة' + TH % 'النقاط'
             + '</tr></thead><tbody>' + body + '</tbody></table>')
    block = ('<!--BFIN%d:start--><h2>الترتيب: الدور النهائي</h2><div class="tw">%s</div><!--BFIN%d:end-->'
             % (tid, table, tid))
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', rel); continue
    s = open(path, encoding='utf8').read()
    orig = s
    if '<!--BFIN%d:start-->' % tid in s:
        s = re.sub(re.escape('<!--BFIN%d:start-->' % tid) + r'.*?' + re.escape('<!--BFIN%d:end-->' % tid),
                   block, s, flags=re.S)
        action = 'replaced'
    else:
        i = s.find('الترتيب: الدور التمهيدي')
        if i < 0:
            print('no preliminary table in', rel); continue
        j = s.find('</table>', i)
        k = s.find('</div>', j)
        s = s[:k + 6] + block + s[k + 6:]
        action = 'inserted'
    if s != orig and APPLY:
        open(path, 'w', encoding='utf8').write(s)
    print('%s t%d: %s (%d team(s), %d match(es))%s' % (rel, tid, action, len(tab), len(rows), '' if APPLY else ' [dry-run]'))
