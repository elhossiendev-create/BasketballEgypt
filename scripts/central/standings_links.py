# -*- coding: utf-8 -*-
"""Link the per-competition standings pages: index on p/standings.html, a «الترتيب» block on the
homepage, and a standings line at the top of each competition page (owner via Main, 14 Dec 2026).
Idempotent: everything sits between <!--STB--> and <!--/STB-->.
Usage: standings_links.py ROOT [--apply]
"""
import html
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'
BODYRE = re.compile(r"<div class='post-body entry-content float-container'[^>]*>")


def insert_body(s, block):
    m = BODYRE.search(s)
    return s[:m.end()] + block + s[m.end():] if m else s
SEASON = '٢٠٢٦/٢٠٢٧'

# (page file, arabic label, competition page for the top-of-page line or None)
PAGES = [
    ('standings-murtabit-women.html', 'دوري المرتبط سيدات', None),
    ('standings-premier-b-men.html', 'الممتاز (ب) رجال', None),
    ('standings-premier-b-women.html', 'الممتاز (ب) سيدات', None),
    ('standings-first-men.html', 'الدرجة الأولى رجال', None),
    ('standings-first-women.html', 'الدرجة الأولى سيدات', None),
    ('standings-alexandria-u14-boys.html', 'الإسكندرية ناشئين ١٤', 's-alexandria-u14.html'),
    ('standings-alexandria-u14-girls.html', 'الإسكندرية ناشئات ١٤', 's-alexandria-u14.html'),
    ('standings-alexandria-u16-boys.html', 'الإسكندرية ناشئين ١٦', 's-alexandria-u16.html'),
    ('standings-alexandria-u16-girls.html', 'الإسكندرية ناشئات ١٦', 's-alexandria-u16.html'),
    ('standings-alexandria-u18-boys.html', 'الإسكندرية ناشئين ١٨', 's-alexandria-u18.html'),
    ('standings-alexandria-u18-girls.html', 'الإسكندرية ناشئات ١٨', 's-alexandria-u18g.html'),
    ('standings-alexandria-u20-men.html', 'الإسكندرية شباب ٢٠', 's-alexandria-u20.html'),
    ('standings-alexandria-u20-women.html', 'الإسكندرية شابات ٢٠', 's-alexandria-u20.html'),
    ('standings-alexandria-first-men.html', 'الإسكندرية درجة أولى رجال', 's-alexandria-first-men.html'),
    ('standings-alexandria-first-women.html', 'الإسكندرية درجة أولى سيدات', 's-alexandria-first-women.html'),
]
PAGES = [p for p in PAGES if os.path.exists(P + p[0])]

def li(href, label):
    return '<li style="margin:4px 0"><a href="%s">%s</a></li>' % (href, html.escape(label))

# 1) hub: index on standings.html + title/description
f = P + 'standings.html'
s = open(f, encoding='utf8').read()
title = 'ترتيب البطولات %s — الممتاز ب، المرتبط، الدرجة الأولى والإسكندرية' % SEASON
desc = ('جداول ترتيب كل بطولة على حدة موسم %s: الممتاز (ب) رجال وسيدات، دوري المرتبط، الدرجة الأولى، '
        'وبطولات الإسكندرية — كل جدول في صفحة مستقلة.' % SEASON)
s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % html.escape(title, quote=False), s, count=1, flags=re.S)
s = re.sub(r'<meta name="description" content="[^"]*">',
           '<meta name="description" content="%s">' % html.escape(desc, quote=True), s, count=1)
block = ('<!--STB--><div class="nw" id="st-index" style="background:#FFF4E8;border:1px solid #E8590C;'
         'border-radius:12px;padding:10px 14px;margin:10px 0"><h2 style="margin:4px 0;font-size:19px">ترتيب كل بطولة</h2>'
         '<ul style="margin:6px 0;padding-inline-start:20px;columns:2;column-gap:24px">'
         + ''.join(li(p[0], 'ترتيب ' + p[1]) for p in PAGES)
         + '</ul></div><!--/STB-->')
if '<!--STB-->' in s:
    s = re.sub(r'<!--STB-->.*?<!--/STB-->', block, s, count=1, flags=re.S)
else:
    s = insert_body(s, block)
if APPLY:
    open(f, 'w', encoding='utf8').write(s)

# 2) homepage block
f = ROOT + '/index.html'
s = open(f, encoding='utf8').read()
top = [p for p in PAGES if not p[0].startswith('standings-alexandria')]
block = ('<!--STB--><div class="nw" id="st-home" style="margin:10px 0"><h2 style="font-size:19px;margin:6px 0">'
         '<a href="p/standings.html" style="color:#1B2A41;text-decoration:none">الترتيب</a></h2>'
         '<p style="margin:4px 0">' + ' · '.join('<a href="p/%s">%s</a>' % (p[0], html.escape(p[1])) for p in top)
         + ' · <a href="p/standings.html">كل الجداول</a></p></div><!--/STB-->')
if '<!--STB-->' in s:
    s = re.sub(r'<!--STB-->.*?<!--/STB-->', block, s, count=1, flags=re.S)
else:
    s = insert_body(s, block)
if APPLY:
    open(f, 'w', encoding='utf8').write(s)

# 3) a standings line at the top of each competition page that has one
added = 0
for page, label, comp_page in PAGES:
    if not comp_page:
        continue
    cp = P + comp_page
    if not os.path.exists(cp):
        continue
    s = open(cp, encoding='utf8').read()
    line = ('<!--STB--><p style="font-size:15px;margin:8px 0"><a href="%s">ترتيب %s %s</a></p><!--/STB-->'
            % (page, html.escape(label), SEASON))
    if '<!--STB-->' in s:
        s = re.sub(r'<!--STB-->.*?<!--/STB-->', line, s, count=1, flags=re.S)
    else:
        s = insert_body(s, line)
        added += 1
    if APPLY:
        open(cp, 'w', encoding='utf8').write(s)

print('%s: hub index %d pages, homepage block, %d competition pages' % ('applied' if APPLY else 'would change', len(PAGES), added))
