# -*- coding: utf-8 -*-
"""Remove a stray «noindex» robots meta from pages that also declare index,follow.

Search Console refused an indexing request for p/legend-soraya-mohamed.html on 28 Dec 2026 with
«indexing issues were detected with the URL»: the page carried two robots metas, its own
«index,follow,max-image-preview:large» and a template leftover «noindex, nofollow». Google applies
the most restrictive one, so every page in that state is kept out of the index.

This keeps the page's own robots meta and drops the conflicting noindex one. A page whose only
robots meta is noindex is left alone (that is a deliberate exclusion).

Usage: fix_conflicting_robots.py [ROOT] [--dry]
"""
import glob
import io
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DRY = '--dry' in sys.argv
TAG = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>', re.I)
fixed = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'p/*.html')) + glob.glob(os.path.join(ROOT, 'en/p/*.html'))):
    h = io.open(f, encoding='utf8', errors='ignore').read()
    tags = TAG.findall(h)
    if len(tags) < 2:
        continue
    noidx = [t for t in tags if 'noindex' in t.lower()]
    keep = [t for t in tags if 'noindex' not in t.lower()]
    if not noidx or not keep:
        continue
    for t in noidx:
        h = h.replace(t, '', 1)
    if not DRY:
        io.open(f, 'w', encoding='utf8').write(h)
    fixed += 1
print('pages fixed:', fixed, '(dry)' if DRY else '')
