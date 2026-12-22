# -*- coding: utf-8 -*-
"""Add the «إحصائيات» entry to the site menu (idempotent).

Owner request (22 Dec 2026): a statistics section in the menu. The nav is inline HTML on every
page, so this inserts one entry right after «الرئيسية» and never adds a second copy.

Usage: nav_stats_link.py [ROOT] [--apply]
"""
import glob, io, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
APPLY = '--apply' in sys.argv
SKIP = ('/scripts/', '/.git/', '/_gen/', '/fr/')

added = 0
files = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if any(s in f for s in SKIP):
        continue
    files += 1
    try:
        s = io.open(f, encoding='utf8', errors='ignore').read()
    except Exception:
        continue
    m = re.search(r"<div class=['\"]nav['\"]", s)
    if not m:
        continue
    seg_end = s.find('</div>', m.end())
    head = s[m.start():m.start() + 1200]
    if 'stats.html' in head:
        continue
    depth = os.path.relpath(f, ROOT).count(os.sep)
    prefix = '../' * depth if depth else ''
    item = "<div class='u1'><a href='%sp/stats.html'>إحصائيات</a></div>" % prefix
    # insert right after the first menu item (الرئيسية)
    k = s.find('</div>', m.end())
    if k < 0:
        continue
    ins = s[:k + 6] + item + s[k + 6:]
    if APPLY:
        io.open(f, 'w', encoding='utf8').write(ins)
    added += 1

print('nav_stats_link: %d file(s) scanned, %d updated %s' % (files, added, '' if APPLY else '(dry)'))
