# -*- coding: utf-8 -*-
"""Pinned news: keep the articles listed in data/news-pinned.json at the top of the news list
and of the homepage news block, with a «مميز» badge, whatever newer articles are added.

The list is data, not code: add or remove a slug in data/news-pinned.json and rerun.
Idempotent: the pinned card is rebuilt from the article page each run.
Usage: news_pin.py [ROOT]
"""
import html, io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
E = html.escape
PIN = json.load(io.open(ROOT + '/data/news-pinned.json', encoding='utf-8'))

def meta(s, pat, default=''):
    m = re.search(pat, s, re.S)
    return html.unescape(m.group(1)).strip() if m else default

def card(slug, label):
    s = io.open('%s/p/%s.html' % (ROOT, slug), encoding='utf-8').read()
    title = meta(s, r"<h1 class='post-title entry-title'>(.*?)</h1>")
    date = meta(s, r'<p class="dt">(.*?)</p>')
    desc = meta(s, r'<meta name="description" content="(.*?)">')
    badge = ('<span style="display:inline-block;background:#E8590C;color:#fff;border-radius:999px;'
             'padding:1px 10px;font-size:12px;font-weight:800;vertical-align:middle">%s</span> ' % E(label))
    li = ('<li class="pin" style="border:2px solid #E8590C;border-radius:12px;padding:10px 12px;'
          'margin:0 0 12px;background:#FFF7F1;list-style:none">%s<a href="%s.html">%s</a>'
          '<br><small>%s</small><br>%s</li>'
          % (badge, slug, E(title), E(date), E(desc)))
    box = ('<div class="nw pin" style="border:2px solid #E8590C;border-radius:12px;padding:10px 12px;'
           'margin:0 0 12px;background:#FFF7F1">%s<small>%s</small><h3><a href="p/%s.html">%s</a></h3><p>%s</p></div>'
           % (badge, E(date), slug, E(title), E(desc)))
    return li, box

for item in PIN:
    slug, label = item['slug'], item.get('label', 'مميز')
    li, box = card(slug, label)
    # news list
    p = ROOT + '/p/news.html'
    s = io.open(p, encoding='utf-8').read()
    s = re.sub(r'<li class="pin"[^>]*>.*?</li>\s*', '', s, flags=re.S)
    s = re.sub(r'<li><a href="%s\.html">.*?</li>\s*' % re.escape(slug), '', s, flags=re.S)
    s = s.replace('<ul class="nl">', '<ul class="nl">' + li, 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    # homepage block
    p = ROOT + '/index.html'
    h = io.open(p, encoding='utf-8').read()
    h = re.sub(r'<div class="nw pin"[^>]*>.*?</div>\s*', '', h, flags=re.S)
    h = re.sub(r'<div class="nw"><small>[^<]*</small><h3><a href="p/%s\.html">.*?</div>\s*' % re.escape(slug), '', h, flags=re.S)
    h = h.replace('<!--NWL-->', '<!--NWL-->' + box, 1)
    io.open(p, 'w', encoding='utf-8').write(h)
    print('pinned %s (%s) on p/news.html and index.html' % (slug, label))
