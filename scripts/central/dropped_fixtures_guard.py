# -*- coding: utf-8 -*-
"""Keep owner-removed fixtures out of the site.

Reads data/dropped_fixtures.txt (one match id per line, '#' comments allowed) and for each id:
  - deletes the row from matches if it is still there
  - deletes p/m-<id>.html and its en/p, fr/p twins
  - drops its <url> block from sitemap-matches.xml
Then reads data/date_cleared_fixtures.txt: for each id it clears match_date (the fixture stays, only the
day the owner removed is gone; times and venue untouched).
Idempotent. Usage: dropped_fixtures_guard.py [ROOT] [DB]
"""
import os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = sys.argv[2] if len(sys.argv) > 2 else '/tmp/central/multi_v3.db'
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'dropped_fixtures.txt')

ids = []
if os.path.exists(LIST):
    for line in open(LIST, encoding='utf-8'):
        line = line.split('#', 1)[0].strip()
        if line.isdigit():
            ids.append(int(line))
if not ids and not CLEARED:
    print('dropped_fixtures: nothing listed')
    sys.exit(0)

def read_list(name):
    path = os.path.join(os.path.dirname(LIST), name)
    out = []
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            line = line.split('#', 1)[0].strip()
            if line.isdigit():
                out.append(int(line))
    return out


CLEARED = read_list('date_cleared_fixtures.txt')

db = sqlite3.connect(DB)
removed_rows = 0
for mid in ids:
    cur = db.execute('delete from matches where id=?', (mid,))
    removed_rows += cur.rowcount
cleared = 0
for mid in CLEARED:
    cur = db.execute('update matches set match_date=NULL where id=? and match_date is not null', (mid,))
    cleared += cur.rowcount
db.commit()

removed_pages = 0
for mid in ids:
    for sub in ('p', 'en/p', 'fr/p'):
        p = os.path.join(ROOT, sub, 'm-%d.html' % mid)
        if os.path.exists(p):
            os.remove(p)
            removed_pages += 1

smap = os.path.join(ROOT, 'sitemap-matches.xml')
if os.path.exists(smap):
    s = open(smap, encoding='utf-8').read()
    for mid in ids:
        s = re.sub(r'\s*<url>\s*<loc>[^<]*m-%d\.html</loc>.*?</url>' % mid, '', s, flags=re.S)
    open(smap, 'w', encoding='utf-8').write(s)

print('dropped_fixtures: rows %d, pages %d, dates cleared %d' % (removed_rows, removed_pages, cleared))
