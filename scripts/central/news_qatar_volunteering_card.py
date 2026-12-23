# -*- coding: utf-8 -*-
"""Qatar 2027 volunteering news: the site's own share card inside the article and in the social tags.

Both language pages were published without a picture, so a link preview fell back to the site's
default card and the article itself had no image. This inserts the Arabic card into the Arabic page
and the English card into the English page, and points og:image / twitter:image at the same file.
Idempotent: a second run finds its own marker and only refreshes the tags.

Usage: news_qatar_volunteering_card.py [ROOT]
"""
import io, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
MARK = '<!--QW-CARD-->'
SITE = 'https://egybasketball.com'

PAGES = [
    # page, image, alt, caption, dir-prefix
    ('p/news-qatar-2027-volunteering.html',
     'news-qatar-2027-volunteering-share.jpg',
     'كأس العالم لكرة السلة 2027: باب التطوع فتح، والتسجيل حتى 26 يناير 2027',
     'كارت الخبر: كأس العالم لكرة السلة 2027 — باب التطوع فتح حتى 26 يناير 2027',
     '../img/'),
    ('en/p/en-news-qatar-2027-volunteering.html',
     'news-qatar-2027-volunteering-share-en.jpg',
     'Basketball World Cup 2027: volunteer sign-up open until 26 January 2027',
     'Story card: FIBA Basketball World Cup 2027 volunteering, open until 26 January 2027',
     '../../img/'),
]

CSS = ('<style data-qw="1">.qwf{margin:0 0 16px;border:2px solid #E8590C;border-radius:14px;overflow:hidden;'
       'background:#FFF4E8}.qwf img{display:block;width:100%;height:auto}'
       '.qwf figcaption{font-size:12.5px;color:#6b7280;padding:7px 10px;text-align:center}</style>')


def figure(src, alt, cap):
    return ('%s%s<figure class="qwf"><img src="%s" width="1200" height="630" alt="%s" loading="eager">'
            '<figcaption>%s</figcaption></figure>' % (MARK, CSS, src, alt, cap))


def set_tag(s, attr, key, value):
    """One tag per key: replace its content, or add the tag after <head>."""
    pat = re.compile(r'<meta\b[^>]*%s=["\']%s["\'][^>]*>' % (attr, re.escape(key)), re.I)
    tag = '<meta %s="%s" content="%s">' % (attr, key, value)
    if pat.search(s):
        return pat.sub(tag, s, count=1)
    return s.replace('</head>', tag + '</head>', 1)


for page, img, alt, cap, pre in PAGES:
    fp = os.path.join(ROOT, page)
    if not os.path.exists(fp):
        print('missing', page)
        continue
    s = io.open(fp, encoding='utf8').read()
    url = SITE + '/img/' + img
    # the picture inside the article: right after the article's first block
    if MARK not in s:
        i = s.find("<div class='post-body")
        if i < 0:
            print(page, 'no post-body')
            continue
        m = re.search(r'</p>|</h1>', s[i:])
        at = i + m.end() if m else i
        s = s[:at] + figure(pre + img, alt, cap) + s[at:]
    # the social tags
    for attr, key in (('property', 'og:image'), ('name', 'twitter:image')):
        s = set_tag(s, attr, key, url)
    s = set_tag(s, 'property', 'og:image:width', '1200')
    s = set_tag(s, 'property', 'og:image:height', '630')
    s = set_tag(s, 'name', 'twitter:card', 'summary_large_image')
    io.open(fp, 'w', encoding='utf8').write(s)
    print(page, 'card ok')
