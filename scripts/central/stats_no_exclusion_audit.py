# -*- coding: utf-8 -*-
"""Guard the owner's rule: every statistics page shows all players, no exclusions.

Owner rule (28 Dec 2026, applies to every statistics page on the site, present and future):
«كل الاحصائيات على الموقع تتنشر من غير تمييز» — one table per team with every player, sorted by
the site rating, no exclusion, no badge and no «خارج الترتيب» table. The 4-game / 10-minute
condition belongs to the video and the cards, not to the site.

Usage: stats_no_exclusion_audit.py [ROOT]
"""
import glob
import io
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
BAD = ('خارج الترتيب', 'Outside the ranking', 'games only', 'under 10 min')
bad = []
files = sorted(glob.glob(os.path.join(ROOT, 'p/*stats*.html'))) + \
        sorted(glob.glob(os.path.join(ROOT, 'en/p/*stats*.html')))
for path in files:
    s = io.open(path, encoding='utf8', errors='ignore').read()
    for word in BAD:
        if word in s:
            bad.append((path, word))
print('stats pages checked:', len(files))
for path, word in bad:
    print('VIOLATION', os.path.relpath(path, ROOT), '->', word)
print('violations:', len(bad))
sys.exit(1 if bad else 0)
