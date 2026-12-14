# -*- coding: utf-8 -*-
"""One standings page per competition (owner via Main, 14 Dec 2026).

Slices the competition blocks already published in p/standings.html (so every number is the same
table that is live today) and writes p/standings-<slug>.html for each competition, plus the English
twin under en/p/, each with a title that carries «ترتيب» + the competition + the season.
Usage: mk_standings_pages.py ROOT [--apply]
"""
import html
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'
EN = ROOT + '/en/p/'
SEASON_AR = '٢٠٢٦/٢٠٢٧'
SEASON_EN = '2026/2027'
BASE = 'https://egybasketball.com/p/'
BASE_EN = 'https://egybasketball.com/en/p/'

# competition name as it appears in standings.html -> (slug, english name, competition page or None)
COMPS = [
    ('دوري المرتبط', 'murtabit-women', "Women's Murtabit League", None),
    ('الممتاز (ب) رجال', 'premier-b-men', 'Premier B Men', None),
    ('الممتاز (ب) سيدات', 'premier-b-women', 'Premier B Women', None),
    ('الدرجة الأولى رجال', 'first-men', 'First Division Men', 's-alexandria-first-men.html'),
    ('الدرجة الأولى سيدات', 'first-women', 'First Division Women', 's-alexandria-first-women.html'),
    ('بطولة الإسكندرية ناشئين تحت 14 سنة', 'alexandria-u14-boys', 'Alexandria U14 Boys', 's-alexandria-u14.html'),
    ('بطولة الإسكندرية ناشئات تحت 14 سنة', 'alexandria-u14-girls', 'Alexandria U14 Girls', 's-alexandria-u14.html'),
    ('بطولة الإسكندرية ناشئين تحت 16 سنة', 'alexandria-u16-boys', 'Alexandria U16 Boys', 's-alexandria-u16.html'),
    ('بطولة الإسكندرية ناشئات تحت 16 سنة', 'alexandria-u16-girls', 'Alexandria U16 Girls', 's-alexandria-u16.html'),
    ('بطولة الإسكندرية ناشئين تحت 18 سنة', 'alexandria-u18-boys', 'Alexandria U18 Boys', 's-alexandria-u18.html'),
    ('بطولة الإسكندرية ناشئات تحت 18 سنة', 'alexandria-u18-girls', 'Alexandria U18 Girls', 's-alexandria-u18g.html'),
    ('بطولة الإسكندرية شباب تحت 20 سنة', 'alexandria-u20-men', 'Alexandria U20 Men', 's-alexandria-u20.html'),
    ('بطولة الإسكندرية شابات تحت 20 سنة', 'alexandria-u20-women', 'Alexandria U20 Women', 's-alexandria-u20.html'),
    ('بطولة الإسكندرية الدرجة الأولى رجال', 'alexandria-first-men', 'Alexandria First Division Men', 's-alexandria-first-men.html'),
    ('بطولة الإسكندرية الدرجة الأولى سيدات', 'alexandria-first-women', 'Alexandria First Division Women', 's-alexandria-first-women.html'),
]

src = open(P + 'standings.html', encoding='utf8').read()
i = src.find("<div class='post-body")
head = src[:i]
tail = src[src.find("<div class='post-bottom'"):]
body = src[i:src.find("<div class='post-bottom'")]

# every <h3> heading and the tables that follow it, up to the next heading
marks = [m.start() for m in re.finditer(r'<h[23][^>]*>', body)] + [len(body)]
chunks = []
for a, b in zip(marks, marks[1:]):
    seg = body[a:b]
    h = re.match(r'<h[23][^>]*>(.*?)</h[23]>', seg, re.S)
    if not h:
        continue
    title = html.unescape(re.sub('<[^>]+>', '', h.group(1))).strip()
    if '<table' not in seg:
        continue
    chunks.append((title, seg))

by_comp = {}
for title, seg in chunks:
    name = title.split(' — ')[0].strip()
    by_comp.setdefault(name, []).append((title, seg))

made = []
for name, slug, en_name, comp_page in COMPS:
    blocks = by_comp.get(name)
    if not blocks:
        continue
    tables = ''.join(seg for _, seg in blocks)
    ar_title = 'ترتيب %s %s | Egy Basketball' % (name, SEASON_AR)
    ar_desc = ('جداول ترتيب %s موسم %s: الفريق، لعب، فوز، خسارة، النقاط — محدّثة من نتائج الموقع.'
               % (name, SEASON_AR))
    comp_link = ''
    if comp_page and os.path.exists(P + comp_page):
        comp_link = '<p style="font-size:15px"><a href="%s">صفحة المسابقة: %s</a> · <a href="standings.html">كل جداول الترتيب</a></p>' % (comp_page, html.escape(name))
    else:
        comp_link = '<p style="font-size:15px"><a href="standings.html">كل جداول الترتيب</a></p>'
    ar_body = ('<div class="nw">'
               '<p>%s</p>%s%s<p><a href="matches.html">كل المباريات</a> · <a href="results.html">النتايج</a></p></div>'
               % (html.escape(ar_desc), comp_link, tables))
    fn_ar = 'standings-%s.html' % slug
    fn_en = 'en-standings-%s.html' % slug
    page_ar = head.replace('<title>', '<title>').replace('</head>', '', 0)
    # head: swap title, description, canonical, og/twitter titles, hreflang pair
    page_ar = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(ar_title, quote=False), head, count=1, flags=re.S)
    page_ar = re.sub(r'<meta name="description" content="[^"]*">',
                     '<meta name="description" content="%s">' % html.escape(ar_desc, quote=True), page_ar, count=1)
    page_ar = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>%s%s\g<2>' % (BASE, fn_ar), page_ar, count=1)
    page_ar = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', page_ar)
    page_ar = page_ar.replace('</head>',
        '<link rel="alternate" hreflang="ar" href="%s%s"/><link rel="alternate" hreflang="en" href="%s%s"/>'
        '<link rel="alternate" hreflang="x-default" href="%s%s"/></head>' % (BASE, fn_ar, BASE_EN, fn_en, BASE, fn_ar), 1)
    made.append((fn_ar, fn_en, ar_title, name, en_name, tables, comp_link, ar_desc))

for fn_ar, fn_en, ar_title, name, en_name, tables, comp_link, ar_desc in made:
    en_title = '%s Standings %s | Egy Basketball' % (en_name, SEASON_EN)
    en_desc = ('Standings tables for the %s %s season: team, played, wins, losses, points, updated from '
               'the results on the site.' % (en_name, SEASON_EN))
    ar_out = page_ar_cache = None
    # arabic page
    head_ar = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(ar_title, quote=False), head, count=1, flags=re.S)
    head_ar = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(ar_desc, quote=True), head_ar, count=1)
    head_ar = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>%s%s\g<2>' % (BASE, fn_ar), head_ar, count=1)
    head_ar = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",
                     lambda m: m.group(1) + html.escape('ترتيب %s — %s' % (name, SEASON_AR), quote=False) + m.group(2),
                     head_ar, count=1, flags=re.S)
    head_ar = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', head_ar)
    head_ar = head_ar.replace('</head>',
        '<link rel="alternate" hreflang="ar" href="%s%s"/><link rel="alternate" hreflang="en" href="%s%s"/>'
        '<link rel="alternate" hreflang="x-default" href="%s%s"/></head>' % (BASE, fn_ar, BASE_EN, fn_en, BASE, fn_ar), 1)
    ar_body = ('<div class="nw">'
               '<p>%s</p>%s%s<p><a href="matches.html">كل المباريات</a> · <a href="results.html">النتايج</a></p></div>'
               % (html.escape(ar_desc), comp_link, tables))
    ar_page = head_ar + "<div class='post-body entry-content float-container'>" + ar_body + "</div>" + tail
    # english page
    en_head = head_ar
    en_head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(en_title, quote=False), en_head, count=1, flags=re.S)
    en_head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(en_desc, quote=True), en_head, count=1)
    en_head = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>%s%s\g<2>' % (BASE_EN, fn_en), en_head, count=1)
    en_head = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",
                     lambda m: m.group(1) + html.escape('%s Standings — %s' % (en_name, SEASON_EN), quote=False) + m.group(2),
                     en_head, count=1, flags=re.S)
    en_head = en_head.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'").replace('lang="ar"', 'lang="en"')
    en_head = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', en_head)
    en_head = en_head.replace('</head>',
        '<link rel="alternate" hreflang="ar" href="%s%s"/><link rel="alternate" hreflang="en" href="%s%s"/>'
        '<link rel="alternate" hreflang="x-default" href="%s%s"/></head>' % (BASE, fn_ar, BASE_EN, fn_en, BASE, fn_ar), 1)
    en_tables = (tables.replace('>#<', '>#<').replace('>الفريق<', '>Team<').replace('>لعب<', '>P<')
                 .replace('>فوز<', '>W<').replace('>خسارة<', '>L<').replace('>نقاط<', '>PTS<')
                 .replace('>له<', '>PF<').replace('>عليه<', '>PA<').replace('>فارق<', '>DIFF<'))
    en_body = ('<div class="nw">'
               '<p>%s</p><p><a href="../../p/standings.html">All standings tables</a></p>%s</div>'
               % (html.escape(en_desc), en_tables))
    en_page = en_head + "<div class='post-body entry-content float-container'>" + en_body + "</div>" + tail.replace("href='", "href='../../p/")
    if APPLY:
        open(P + fn_ar, 'w', encoding='utf8').write(ar_page)
        os.makedirs(EN, exist_ok=True)
        open(EN + fn_en, 'w', encoding='utf8').write(en_page)

for fn_ar, fn_en, ar_title, name, en_name, tables, comp_link, ar_desc in made:
    print('%s | %s | %s' % (fn_ar, name, ar_title))
print('%s: %d competition standings pages' % ('wrote' if APPLY else 'would write', len(made)))
