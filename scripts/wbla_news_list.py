# -*- coding: utf-8 -*-
"""Add the WBLA 2026 stories to the homepage "latest news" list (owner request 2026-12-10).

Cards reuse the site's own .nw markup. Idempotent: they sit between
<!--WBLA-NEWS-LIST--> and <!--/WBLA-NEWS-LIST--> right inside <div class="news">.
Run: python3 scripts/wbla_news_list.py [ROOT]
"""
import os, re, sys, html, urllib.parse

R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
AR = [('p/news-wbla-cfm-kpa-2026-12-13.html', '13 ديسمبر 2026'),
      ('p/news-wbla-2026-day3-2026-12-13.html', '13 ديسمبر 2026'),
      ('p/news-wbla-2026-draw-groups.html', '8 ديسمبر 2026'),
      ('p/news-wbla-2026-draw-2026-12-09.html', '8 ديسمبر 2026'),
      ('p/news-wbla-2026-ahly-women-signings.html', '5 ديسمبر 2026'),
      ('p/news-wbla-2026-cairo-ahly-host.html', '4 ديسمبر 2026')]
EN = [('en/p/en-news-wbla-2026-draw-2026-12-09.html', '8 December 2026'),
      ('en/p/en-news-wbla-2026-ahly-women-signings.html', '5 December 2026'),
      ('en/p/en-news-wbla-2026-cairo-ahly-host.html', '4 December 2026')]
BASE = 'https://egybasketball.com/'


def txt(s):
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def info(path, href_prefix=''):
    s = open(os.path.join(R, path), encoding='utf-8').read()
    title = txt(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).split(' | ')[0]
    m = re.search(r"<div class=['\"]post-body[^>]*>(.*)", s, re.S)
    region = m.group(1) if m else s
    summary = ''
    p = re.search(r'<p[^>]*>(.*?)</p>', region, re.S)
    if p:
        summary = txt(p.group(1))
    if len(summary) > 200:
        summary = summary[:200].rsplit(' ', 1)[0] + '…'
    return title, summary


def card(path, date, label, href_prefix=''):
    title, summary = info(path)
    href = ('p/' + path.split('/')[-1]) if path.startswith('en/p/') else path
    url = BASE + path
    q = urllib.parse.quote(title + '\n' + url)
    qu = urllib.parse.quote(url, safe='')
    return ('<div class="nw"><small>%s | %s</small><h3><a href="%s">%s</a></h3><p>%s</p>'
            '<div class="nsh"><a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=%s">📲 واتساب</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=%s">فيسبوك</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=%s">X</a></div></div>'
            % (label, date, href, title, summary, q, qu, q))


JOBS = {'index.html': (AR, 'بطولة إفريقيا للأندية سيدات 2026', '<h2 class="sec">آخر الأخبار</h2><div class="news">'),
        'en/index.html': (EN, 'WBLA 2026', '<h2 class="sec">Latest news</h2><div class="news">')}
for f, (items, label, anchor) in JOBS.items():
    p = os.path.join(R, f)
    s = open(p, encoding='utf-8').read()
    block = '<!--WBLA-NEWS-LIST-->' + ''.join(card(h, d, label) for h, d in items) + '<!--/WBLA-NEWS-LIST-->'
    if '<!--WBLA-NEWS-LIST-->' in s:
        s = re.sub(r'<!--WBLA-NEWS-LIST-->.*?<!--/WBLA-NEWS-LIST-->', block, s, count=1, flags=re.S)
        act = 'replaced'
    else:
        assert s.count(anchor) == 1, (f, s.count(anchor))
        s = s.replace(anchor, anchor + block, 1)
        act = 'inserted'
    open(p, 'w', encoding='utf-8').write(s)
    print(f, act, 'cards', block.count('class="nw"'))
