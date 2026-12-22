# -*- coding: utf-8 -*-
"""Zone home pages inherit the shell's <title>/og:title/twitter:title and post-title h1 from
p/z-kfs.html, so every zone page read «منطقة كفر الشيخ». This rewrites those four spots from the
zone name the page itself already prints in <h1 class="pt">منطقة X لكرة السلة</h1>.
Idempotent. Usage: zone_titles_fix.py ROOT
"""
import glob, html, os, re, sys

R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
n = 0
for f in sorted(glob.glob(R + '/p/z-*.html')):
    s = open(f, encoding='utf8').read()
    m = re.search(r'<h1 class="pt">منطقة (.+?) لكرة السلة</h1>', s)
    if not m:
        continue
    zn = m.group(1).strip()
    t = 'منطقة %s | Egy Basketball' % zn
    o = s
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % t, s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*(")', lambda mm: mm.group(1) + t + mm.group(2), s, count=1)
    s = re.sub(r'(name="twitter:title" content=")[^"]*(")', lambda mm: mm.group(1) + t + mm.group(2), s, count=1)
    s = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",
               lambda mm: mm.group(1) + 'منطقة ' + zn + mm.group(2), s, count=1)
    if s != o:
        open(f, 'w', encoding='utf8').write(s)
        n += 1
        print('title fixed', os.path.basename(f), '->', zn)
print('zone titles fixed:', n)
