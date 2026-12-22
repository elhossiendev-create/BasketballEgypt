# -*- coding: utf-8 -*-
"""One shape for every match card: the team name is the link, with no separate «النادي» link.

Owner's review via Main, 21 Dec 2026: cards looked inconsistent — some carried a «النادي» club
link and a ✓, others did not. The club link is dropped site-wide; the team name already links to
the team page, and a finished match shows its score and the ✓ the renderer adds.

Idempotent: pages without the club link are left untouched.

Usage: cards_unify.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAT = re.compile(r'\s*<a class="clb"[^>]*>النادي</a>')

n = files = 0
for d in ('p', 'en/p', 'fr/p'):
    full = os.path.join(ROOT, d)
    if not os.path.isdir(full):
        continue
    for f in os.listdir(full):
        if not f.endswith('.html'):
            continue
        p = os.path.join(full, f)
        s = io.open(p, encoding='utf8', errors='ignore').read()
        if '>النادي</a>' not in s:
            continue
        new, c = PAT.subn('', s)
        if c:
            io.open(p, 'w', encoding='utf8').write(new)
            n += c
            files += 1
print('club links removed: %d in %d pages' % (n, files))
