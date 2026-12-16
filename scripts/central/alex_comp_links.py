# -*- coding: utf-8 -*-
"""Merged-tournament standalone pages: build the batch, link them from the region page, keep the sitemap in step.
Usage: alex_comp_links.py [ROOT]      (run from daily.sh; idempotent)
"""
import os, re, sys, subprocess, sqlite3
from datetime import date

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
R = ROOT + '/'
S = ROOT + '/scripts/central/'
# tier-A batch 1 (Alexandria merged tournaments) — the ones with no standalone page
BATCH = [8, 4, 6, 2, 10]
REGION = 'الإسكندرية'
REGION_PAGE = 'z-alexandria.html'

subprocess.run(['python3', S + 'merged_tournament_page.py', ROOT] + [str(x) for x in BATCH], check=True)

db = sqlite3.connect('/tmp/central/multi_v3.db')
pages = []
for tid in BATCH:
    r = db.execute("""select a.code,t.name_ar from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?""", (tid,)).fetchone()
    if not r: continue
    pages.append(('c-alex-%s.html' % r[0], r[1]))

# region page block
p = R + 'p/' + REGION_PAGE
s = open(p, encoding='utf8').read()
blk = '<!--ALEXCOMP--><h2>صفحات البطولات الكاملة</h2><p>كل مراحل البطولة ونتائجها وترتيب كل مجموعة في صفحة واحدة:</p><ul style="line-height:2;font-size:15px">'
for f, nm in pages:
    blk += '<li><a class="tl" href="%s">%s — كل المراحل والنتائج والترتيب</a></li>' % (f, nm)
blk += '</ul><!--/ALEXCOMP-->'
s = re.sub(r'<!--ALEXCOMP-->.*?<!--/ALEXCOMP-->', '', s, flags=re.S)
if '<!--ALEXCOMP-->' not in s:
    m = re.search(r'(<h2>الترتيب</h2>)', s)
    if m:
        s = s[:m.start()] + blk + s[m.start():]
    else:
        s = s.replace('</div></div></div>', blk + '</div></div></div>', 1)
open(p, 'w', encoding='utf8').write(s)

# sitemap
sp = R + 'sitemap-pages.xml'
x = open(sp, encoding='utf8').read()
today = date.today().isoformat()
added = 0
for f, nm in pages:
    loc = 'https://egybasketball.com/p/' + f
    if loc in x: continue
    x = x.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n</urlset>' % (loc, today), 1)
    added += 1
open(sp, 'w', encoding='utf8').write(x)
print('alexcomp pages %d, sitemap added %d' % (len(pages), added))
