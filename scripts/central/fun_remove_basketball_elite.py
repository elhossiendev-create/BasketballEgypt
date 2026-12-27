# -*- coding: utf-8 -*-
"""«الطرائف»: remove the item about Alexandria Basketball Elite and the links we had put to them.

Owner via Main (27 Dec 2026): «امسحلي من جزء الطرائف بتاعنا عن فريق باسكتبول ايليت والغي اللينك اللي كنا
حاطينه لهم».

Removes, idempotently:
  * p/fun-the-squad-alexandria-2026-12-22.html and its English twin
  * the hub card on p/fun.html and en/p/en-fun.html
  * the «حكاية جديدة» link on p/get-back-into-basketball.html
  * the sitemap entries for the removed pages
  * every anchor to their YouTube channel (@basketballelite00) and their Facebook page

Run before the link guard. Usage: fun_remove_basketball_elite.py ROOT
"""
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGES = ['p/fun-the-squad-alexandria-2026-12-22.html',
         'en/p/en-fun-the-squad-alexandria-2026-12-22.html']
SLUGS = ['fun-the-squad-alexandria-2026-12-22.html', 'en-fun-the-squad-alexandria-2026-12-22.html']
EXTERNAL = [r'https?://(?:www\.)?youtube\.com/@basketballelite00[^"\'<> ]*',
            r'https?://(?:www\.)?facebook\.com/profile\.php\?id=100086578006574[^"\'<> ]*']

removed_pages, touched = [], []

# The 25 Dec news story (AR+EN) carries the same two links inside its LIVE STREAM block. Owner via Main
# (27 Dec 2026): «شيل لينكنهم وظبط الخبر من غير لينكاتهم» — strip the anchors and leave one clean sentence,
# changing no facts. Applied before the generic sweep so no half-sentence is left behind.
NEWS_FIX = [
    ('p/fun-squad-alex-elite-story-2026-12-25.html',
     r'(<h2>LIVE STREAM[^<]*</h2>)(?:(?!<h2>).)*?(?=<h2>)',
     r'\1<p>المباراة كانت على الهواء مباشرة أونلاين.</p>'),
    ('en/p/en-fun-squad-alex-elite-story-2026-12-25.html',
     r'(<h2>LIVE STREAM[^<]*</h2>)(?:(?!<h2>).)*?(?=<h2>)',
     r'\1<p>The game was streamed live online.</p>'),
]
for rel, pat, rep in NEWS_FIX:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    if 'basketballelite00' not in s and '100086578006574' not in s:
        continue
    s2 = re.sub(pat, rep, s, count=1, flags=re.S)
    if s2 != s:
        open(p, 'w', encoding='utf-8').write(s2)
        touched.append(rel)

for rel in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        os.remove(p)
        removed_pages.append(rel)

for rel in ('p/fun.html', 'en/p/en-fun.html', 'p/get-back-into-basketball.html'):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    before = s
    for slug in SLUGS:
        s = re.sub(r'<a class="card"[^>]*href="%s"[^>]*>.*?</a>' % re.escape(slug), '', s, flags=re.S)
        s = re.sub(r'<p[^>]*>(?:(?!</p>).)*?href="%s".*?</p>' % re.escape(slug), '', s, flags=re.S)
        s = re.sub(r'<a [^>]*href="%s"[^>]*>.*?</a>' % re.escape(slug), '', s, flags=re.S)
    if s != before:
        open(p, 'w', encoding='utf-8').write(s)
        touched.append(rel)

# their channels: no anchor anywhere on the site may point at them
ext = re.compile(r'<a [^>]*href="(?:%s)"[^>]*>.*?</a>' % '|'.join(EXTERNAL), re.S)
stripped = []
for base, _dirs, files in os.walk(ROOT):
    if '/.git' in base or base.endswith('/.git'):
        continue
    for f in files:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(base, f)
        try:
            s = open(fp, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError):
            continue
        if 'basketballelite00' not in s and '100086578006574' not in s:
            continue
        s2 = ext.sub('', s)
        if s2 != s:
            open(fp, 'w', encoding='utf-8').write(s2)
            stripped.append(os.path.relpath(fp, ROOT))

# sitemaps: the removed pages must not stay listed
sm = []
for name in ('sitemap-pages.xml', 'sitemap-news.xml'):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    before = s
    for slug in SLUGS:
        s = re.sub(r'\s*<url>(?:(?!</url>).)*?%s(?:(?!</url>).)*?</url>' % re.escape(slug), '', s, flags=re.S)
    if s != before:
        open(p, 'w', encoding='utf-8').write(s)
        sm.append(name)

print('fun_remove_basketball_elite: pages removed %s; edited %s; external anchors stripped on %s; sitemaps %s'
      % (removed_pages, touched, stripped, sm))
