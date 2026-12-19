# -*- coding: utf-8 -*-
"""Remove match pages that must not be published on the Cloudflare Pages mirror.

Owner rule (19 Dec 2026): a match page exists only for a match with a recorded result,
or for an upcoming match in an active tournament. Old / postponed / cancelled matches with
no result get no page. The GitHub Pages site (primary) is untouched: this only prunes the
copy staged for the Pages mirror.

Usage: pages_prune_matches.py /tmp/pages-site [/tmp/central/multi_v3.db]
"""
import datetime, os, re, sqlite3, sys

site = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pages-site'
db = sys.argv[2] if len(sys.argv) > 2 else '/tmp/central/multi_v3.db'
today = datetime.date.today().isoformat()

ids = set()
skip = set()
try:
    c = sqlite3.connect(db)
    for mid, d, sa in c.execute('select id, match_date, score_a from matches'):
        ids.add(mid)
        if sa is None and (not d or d < today):
            skip.add(mid)
except Exception as e:
    print('prune: cannot read the DB (%s) — nothing removed' % e)
    sys.exit(0)

removed = 0
for base in ('p', 'en/p'):
    d = os.path.join(site, base)
    if not os.path.isdir(d):
        continue
    for f in os.listdir(d):
        m = re.fullmatch(r'm-(\d+)\.html', f)
        if not m:
            continue
        mid = int(m.group(1))
        if mid in skip or mid not in ids:   # no-result past match, or an orphan page
            os.remove(os.path.join(d, f))
            removed += 1
print('prune: removed %d match pages from the mirror (%d no-result, %d orphan candidates)'
      % (removed, len(skip), len([x for x in ids if False])))
