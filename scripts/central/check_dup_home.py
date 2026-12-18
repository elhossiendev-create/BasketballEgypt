# -*- coding: utf-8 -*-
"""Guard: no news card may appear twice on the homepage (same article link/title)."""
import re, sys, io, collections
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = root.rstrip('/') + '/index.html'
t = io.open(p, encoding='utf-8').read()
i = t.find('id="st-home"')
seg = t[i:] if i >= 0 else t
cards = re.findall(r'<div class="nw"[^>]*>(.*?)</div>\s*(?=<div class="nw"|<!--|$)', seg, re.S)
links, titles = [], []
for c in cards:
    m = re.search(r'<a[^>]+href="([^"]+)"', c)
    if not m: continue
    h = m.group(1)
    if not re.search(r'news|fun-|story|article', h): continue
    links.append(h.split('#')[0])
    tm = re.search(r'<h3[^>]*>\s*<a[^>]*>(.*?)</a>', c, re.S)
    if tm: titles.append(re.sub(r'<[^>]+>', '', tm.group(1)).strip())
dups = {k: v for k, v in collections.Counter(links).items() if v > 1}
tdup = {k: v for k, v in collections.Counter(titles).items() if v > 1}
if dups or tdup:
    print('DUP HOME NEWS: %d duplicate links, %d duplicate titles' % (len(dups), len(tdup)))
    for k, v in list(dups.items())[:10]: print('  link %dx %s' % (v, k))
    for k, v in list(tdup.items())[:10]: print('  title %dx %s' % (v, k[:70]))
    sys.exit(1)
print('DUP HOME NEWS: ok (%d news cards)' % len(links))
