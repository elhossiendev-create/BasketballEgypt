# -*- coding: utf-8 -*-
"""Point each match page's «مكان المباراة» link at the page of that match's own venue.

The venue pages are numbered by the place id the venue is aliased to (venue_alias.place_id), not by
venues.id, so a page rebuilt with the raw venue id links another venue's page. This rewrites only
the anchor inside the venue line, only when the target page exists, and only when it differs.

Idempotent. Usage: fix_match_venue_links.py [ROOT] [--apply]
"""
import glob
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
db = sqlite3.connect('/tmp/central/multi_v3.db')
VPL = {v: p for v, p in db.execute("select venue_id,min(place_id) from venue_alias "
                                   "where venue_id is not null and place_id is not null group by venue_id")}
VEN = {mid: vid for mid, vid in db.execute("select id,venue_id from matches")}

PAT = re.compile(r'(<b>مكان المباراة:</b> <a href="v-)(\d+)(\.html")')
fixed = 0
for f in glob.glob(ROOT + '/p/m-*.html'):
    m0 = re.search(r'm-(\d+)\.html$', f)
    if not m0:
        continue
    vid = VEN.get(int(m0.group(1)))
    want = VPL.get(vid)
    if not want or not os.path.exists(ROOT + '/p/v-%d.html' % want):
        continue
    s = io.open(f, encoding='utf8').read()
    m = PAT.search(s)
    if not m or int(m.group(2)) == want:
        continue
    fixed += 1
    if APPLY:
        io.open(f, 'w', encoding='utf8').write(PAT.sub(lambda x: x.group(1) + str(want) + x.group(3), s, count=1))
print('venue links to fix:', fixed, 'applied' if APPLY else 'dry-run')
