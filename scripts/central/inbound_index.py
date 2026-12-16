# -*- coding: utf-8 -*-
"""Recompute the internal inbound-link index for the built site. Usage: inbound_index.py ROOT"""
import collections, glob, io, json, os, re, sys
R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/') + '/'
pages = glob.glob(R + 'p/*.html') + glob.glob(R + 'en/p/*.html') + glob.glob(R + 'fr/p/*.html')
inb = collections.Counter()
for f in pages:
    s = io.open(f, encoding='utf-8', errors='replace').read()
    seen = set()
    for href in re.findall(r'href="([^"#?:]+\.html)"', s):
        if href.startswith('http'): continue
        tgt = href.lstrip('/') if href.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(f), href))
        if tgt != f: seen.add(tgt)
    for t in seen: inb[t] += 1
json.dump(dict(inb), io.open('/tmp/inbound_after.json', 'w'), indent=0)
m = glob.glob(R + 'p/m-*.html')
low = sum(1 for f in m if inb.get(f, 0) < 3)
print('match pages: %d | under 3 inbound: %d | avg inbound %.2f' % (len(m), low, sum(inb.get(f, 0) for f in m) / max(1, len(m))))
