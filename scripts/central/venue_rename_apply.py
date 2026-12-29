# -*- coding: utf-8 -*-
"""Carry a venue rename into every built page.

Owner (29 Dec 2026, via Main): the Giza venue was written «ملعب زايد بونداك» and the right name is
«ملعب زايد يونايتد». The database was corrected, but pages built earlier keep the old words, so the
rename is applied to the built HTML too — driven by venue_alias, so every future rename propagates the
same way instead of being hand-edited page by page.

Only text is touched (never an href or a class): each alias row whose alias differs from its venue's
current name is replaced by that name. Idempotent — a page already carrying the right name is left alone.

Usage: venue_rename_apply.py [ROOT] [--apply]
"""
import io
import os
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
pairs = []
for r in db.execute("""select va.alias, v.name_ar from venue_alias va join venues v on v.id=va.venue_id
                       where v.name_ar is not null and va.alias <> v.name_ar"""):
    if len(r['alias']) >= 6:
        pairs.append((r['alias'], r['name_ar']))
# longest first, and never apply an alias that is part of another alias or of its own target
pairs.sort(key=lambda p: -len(p[0]))
clean = []
for old, new in pairs:
    if any(old in other and old != other for other, _ in pairs):
        continue
    if new in old or old in new:
        continue
    clean.append((old, new))
pairs = clean
if not pairs:
    print('venue_rename_apply: nothing to do')
    sys.exit(0)

changed = scanned = 0
for base, _dirs, files in os.walk(ROOT):
    if '/assets' in base or '/.git' in base:
        continue
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(base, f)
        s = io.open(p, encoding='utf8', errors='ignore').read()
        scanned += 1
        t = s
        for old, new in pairs:
            t = t.replace(old, new)
        if t != s:
            changed += 1
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(t)
print('venue_rename_apply: %d page(s) %s of %d scanned (%d alias pair(s))'
      % (changed, 'rewritten' if APPLY else 'would change', scanned, len(pairs)))
