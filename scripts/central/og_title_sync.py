# -*- coding: utf-8 -*-
"""Make og:title / twitter:title say exactly what the page's own <title> says.

The publish gate (og_meta_guard.py) fails a page whose share card disagrees with its title. Short
share titles are fine by design but they must still be the same words: this script copies the page
title (minus the site suffix) into og:title and twitter:title, and adds og:title where it is missing.

Usage: og_title_sync.py ROOT [--changed] [--files a.html b.html]
"""
import html
import io
import os
import re
import subprocess
import sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
SUFFIX = ' | Egy Basketball'
def E(s):
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return s.replace('"', '&quot;').replace("'", '&#39;')


META_OG = re.compile(r'<meta[^>]*property=["\']og:title["\'][^>]*>', re.I)
META_TW = re.compile(r'<meta[^>]*name=["\']twitter:title["\'][^>]*>', re.I)


def files():
    if '--files' in sys.argv:
        i = sys.argv.index('--files')
        return [os.path.join(ROOT, f) if not f.startswith('/') else f for f in sys.argv[i + 1:]]
    out = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'], capture_output=True, text=True).stdout
    fs = []
    for line in out.splitlines():
        p = line[3:].strip()
        if p.endswith('.html'):
            fs.append(os.path.join(ROOT, p))
    return fs


def norm(s):
    s = html.unescape(s or '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:-len(SUFFIX)].strip() if s.endswith(SUFFIX) else s


fixed = 0
for f in files():
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding='utf8').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S | re.I)
    if not m:
        continue
    title = norm(m.group(1))
    if not title:
        continue
    out = s
    tag = '<meta property="og:title" content="%s"/>' % E(title)
    if META_OG.search(out):
        out = META_OG.sub(tag, out, count=1)
    else:
        out = out.replace('</head>', tag + '</head>', 1)
    tag2 = '<meta name="twitter:title" content="%s"/>' % E(title)
    if META_TW.search(out):
        out = META_TW.sub(tag2, out, count=1)
    if out != s:
        io.open(f, 'w', encoding='utf8').write(out)
        fixed += 1
        print('synced', os.path.relpath(f, ROOT))
print('og title sync:', fixed, 'page(s)')
