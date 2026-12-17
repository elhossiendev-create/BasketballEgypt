# -*- coding: utf-8 -*-
"""Match pages whose match row is gone from the DB (merge redirects and leftovers)
must not be indexed or submitted in a sitemap.

For every p/m-<id>.html (and its en/p, fr/p twins) whose id is not in the matches table:
  - set <meta name="robots" content="noindex,follow"> (keeps the redirect working)
  - drop its <url> block from sitemap-matches.xml
Pages are never deleted. Idempotent.

Usage: orphan_noindex.py [ROOT]
"""
import glob, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
db = sqlite3.connect('/tmp/central/multi_v3.db')
live = {r[0] for r in db.execute('select id from matches')}
ROBOTS = re.compile(r'<meta name="robots" content="[^"]*">')

noindexed, removed = [], 0
for path in (glob.glob(ROOT + '/p/m-*.html') + glob.glob(ROOT + '/en/p/m-*.html')
             + glob.glob(ROOT + '/fr/p/m-*.html')):
    mid = int(re.search(r'm-(\d+)\.html', path).group(1))
    if mid in live:
        continue
    with open(path, encoding='utf-8') as f:
        s = f.read()
    if ROBOTS.search(s):
        new = ROBOTS.sub('<meta name="robots" content="noindex,follow">', s, count=1)
    else:
        new = s.replace('<head>', '<head><meta name="robots" content="noindex,follow">', 1)
    if new != s:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new)
        noindexed.append(mid)

sm = ROOT + '/sitemap-matches.xml'
if os.path.exists(sm):
    with open(sm, encoding='utf-8') as f:
        src = f.read()
    BLOCK = re.compile(r'<url>.*?</url>\n?', re.S)
    LOC = re.compile(r'<loc>[^<]*/p/m-(\d+)\.html</loc>')

    def repl(m):
        global removed
        loc = LOC.search(m.group(0))
        if loc and int(loc.group(1)) not in live:
            removed += 1
            return ''
        return m.group(0)

    out = BLOCK.sub(repl, src)
    if out != src:
        with open(sm, 'w', encoding='utf-8') as f:
            f.write(out)

print('noindex set on %d orphan match pages, %d sitemap urls removed' % (len(noindexed), removed))
