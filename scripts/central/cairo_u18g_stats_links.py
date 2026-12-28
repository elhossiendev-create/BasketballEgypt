# -*- coding: utf-8 -*-
"""Sitemap entries + inbound links for the Cairo U18 girls finals statistics pages (idempotent)."""
import io
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SITE = 'https://egybasketball.com'
LAST = '2026-12-28'
PAGES = [SITE + '/p/cairo-u18g-finals-stats.html', SITE + '/en/p/en-cairo-u18g-finals-stats.html']

sp = os.path.join(ROOT, 'sitemap-pages.xml')
s = io.open(sp, encoding='utf8').read()
for url in PAGES:
    if url in s:
        continue
    entry = '<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (url, LAST)
    lines = s.split('\n')
    idx = len(lines) - 1
    for i, ln in enumerate(lines):
        m = re.search(r'<loc>([^<]+)</loc>', ln)
        if m and m.group(1) > url:
            idx = i
            break
    lines.insert(idx, entry)
    s = '\n'.join(lines)
io.open(sp, 'w', encoding='utf8').write(s)
print('sitemap ok')

st = os.path.join(ROOT, 'p/st-315.html')
if os.path.exists(st):
    h = io.open(st, encoding='utf8').read()
    if 'cairo-u18g-finals-stats' not in h:
        m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', h, re.S)
        block = ('<p style="margin:10px 0"><a href="cairo-u18g-finals-stats.html" style="font-weight:700">'
                 'إحصائيات لاعبات نهائيات المنطقة (تحت 18 بنات)</a></p>')
        if m:
            h = h[:m.end()] + block + h[m.end():]
            io.open(st, 'w', encoding='utf8').write(h)
            print('stage link ok')

for tm in ('t-al-ahly.html', 't-tm-00006.html', 't-tm-00011.html', 't-tm-00017.html'):
    p = os.path.join(ROOT, 'p', tm)
    if not os.path.exists(p):
        print('missing', tm)
        continue
    h = io.open(p, encoding='utf8').read()
    if 'cairo-u18g-finals-stats' in h:
        continue
    block = ('<p style="margin:10px 0"><a href="cairo-u18g-finals-stats.html" style="font-weight:700">'
             'إحصائيات لاعبات نهائيات منطقة القاهرة تحت 18</a></p>')
    m = re.search(r'<h1[^>]*>.*?</h1>', h, re.S)
    if m:
        h = h[:m.end()] + block + h[m.end():]
        io.open(p, 'w', encoding='utf8').write(h)
        print('team link ok', tm)
