#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remove match cards whose match page does not exist from the generated pages.

A match removed from the DB (cancelled/merged) leaves its card behind on pages written by other
generators (zone hubs, feeds built before the removal). Owner rule: a link either gets its page or
gets removed. This drops the whole card block when p/m-<id>.html is missing.

Usage: drop_dead_match_cards.py [ROOT] [--apply]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
CARD = re.compile(r'<div class="mc[^"]*" data-mu="m-(\d+)\.html"')


def block_end(s, start):
    """Index just past the card's closing </div>, counting nested divs."""
    i = start
    depth = 0
    while True:
        nxt = s.find('<div', i)
        close = s.find('</div>', i)
        if close < 0:
            return len(s)
        if nxt >= 0 and nxt < close:
            depth += 1
            i = nxt + 4
            continue
        depth -= 1
        i = close + 6
        if depth == 0:
            return i


changed = 0
for d in ('p', 'en/p'):
    folder = os.path.join(ROOT, d)
    if not os.path.isdir(folder):
        continue
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.html'):
            continue
        path = os.path.join(folder, f)
        s = io.open(path, encoding='utf8').read()
        out = s
        for m in reversed(list(CARD.finditer(out))):
            mid = int(m.group(1))
            if os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % mid)):
                continue
            end = block_end(out, m.start())
            out = out[:m.start()] + out[end:]
        if out != s:
            changed += 1
            print('%s/%s: removed dead cards' % (d, f))
            if APPLY:
                io.open(path, 'w', encoding='utf8').write(out)
print('pages with dead cards: %d%s' % (changed, '' if APPLY else '  (dry run)'))
