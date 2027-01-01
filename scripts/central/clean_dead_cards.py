#!/usr/bin/env python3
"""Broken-link rule for match cards: a link either gets its page or gets removed.

For every <div class="mc" ... data-mu="m-N.html"> card:
  * target page missing and the match row is gone from the DB -> drop the card (stale duplicate/deleted match)
  * target page missing but the match still exists           -> keep the card, strip data-mu (score stays visible, link goes)
Cards whose page exists are left untouched. Idempotent.

Usage: clean_dead_cards.py /tmp/gm [--apply]
"""
import io, os, re, sys, glob, sqlite3

root = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
apply = '--apply' in sys.argv
db = '/tmp/central/multi_v3.db'

ids = {r[0] for r in sqlite3.connect(db).execute('select id from matches')}

DIV = re.compile(r'<div\b[^>]*>|</div>', re.I)
CARD = re.compile(r'<div\b[^>]*class="[^"]*\bmc\b[^"]*"[^>]*>', re.I)
MU = re.compile(r'\s*data-mu="m-(\d+)\.html"')


def span(s, st):
    d = 0
    for m in DIV.finditer(s, st):
        d += 1 if m.group(0).lower().startswith('<div') else -1
        if d == 0:
            return m.end()
    return None


dropped = unlinked = 0
files = 0
for path in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    try:
        s = io.open(path, encoding='utf8').read()
    except Exception:
        continue
    if 'data-mu=' not in s:
        continue
    en = os.sep + 'en' + os.sep in path
    pdir = os.path.join(root, 'en', 'p') if en else os.path.join(root, 'p')
    out = s
    n = 0
    pos = 0
    while True:
        m = CARD.search(out, pos)
        if not m:
            break
        end = span(out, m.start())
        if end is None:
            pos = m.end()
            continue
        mu = MU.search(out[m.start():end])
        if mu:
            mid = int(mu.group(1))
            if not os.path.exists(os.path.join(pdir, 'm-%d.html' % mid)):
                if mid not in ids:
                    a_open = re.search(r'<a\b[^>]*>\s*$', out[:m.start()])
                    a_close = re.match(r'\s*</a>', out[end:])
                    s0, e0 = m.start(), end
                    if a_open and a_close:
                        s0, e0 = a_open.start(), end + a_close.end()
                    out = out[:s0] + out[e0:]
                    dropped += 1
                    n += 1
                    pos = s0
                    continue
                block = out[m.start():end]
                newblock = MU.sub('', block)
                if newblock != block:
                    out = out[:m.start()] + newblock + out[end:]
                    unlinked += 1
                    n += 1
                    pos = m.start() + len(newblock)
                    continue
        pos = end
    if n:
        files += 1
        if apply:
            io.open(path, 'w', encoding='utf8').write(out)
print(f'clean_dead_cards: dropped {dropped} deleted-match card(s), unlinked {unlinked} card(s) with no page, in {files} file(s)' + ('' if apply else ' [dry-run]'))
