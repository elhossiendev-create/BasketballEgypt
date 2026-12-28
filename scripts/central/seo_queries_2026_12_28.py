# -*- coding: utf-8 -*-
"""Search Console queries the owner sent on 28 Dec 2026, turned into on-page SEO work.

Queries (impressions/clicks as the owner gave them): دوري السلة المصري · egypt basketball league ·
كرة السلة سيدات (40) · soraya mohamed · باسكت · تعريف كرة السلة · كرة السلة · ترتيب دوري السلة
المصري 2026 · nasr city sporting club.

What this does (idempotent):
  * retitles + rewrites the description/H1 of the women's pages with «كرة السلة سيدات» in the words
    people search, and of the Nasr City club page with its English name;
  * fixes the wrong H1/breadcrumb on the Soraya Mohamed player page (it showed another legend's name)
    and puts «Soraya Mohamed» in its title;
  * builds the «تعريف كرة السلة» article in Arabic and English as new pages;
  * links them from the home page, the standings page and the tournaments page;
  * adds the new pages to sitemap-pages.xml.

Usage: seo_queries_2026_12_28.py [ROOT]
"""
import html
import io
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SITE = 'https://egybasketball.com'
E = html.escape
DEF_AR = 'ta3reef-korat-al-salla.html'
DEF_EN = 'en-ta3reef-korat-al-salla.html'
TODAY = '2026-12-28'


def rd(rel):
    return io.open(os.path.join(ROOT, rel), encoding='utf8').read()


def wr(rel, s):
    io.open(os.path.join(ROOT, rel), 'w', encoding='utf8').write(s)


def set_meta(s, title=None, desc=None):
    if title:
        s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), s, count=1, flags=re.S)
        s = re.sub(r'<meta property="og:title" content="[^"]*"',
                   '<meta property="og:title" content="%s"' % E(title), s)
    if desc:
        if re.search(r'<meta name="description"', s):
            s = re.sub(r'<meta name="description" content="[^"]*"',
                       '<meta name="description" content="%s"' % E(desc), s)
        else:
            s = s.replace('</title>', '</title>\n<meta name="description" content="%s">' % E(desc), 1)
        s = re.sub(r'<meta property="og:description" content="[^"]*"',
                   '<meta property="og:description" content="%s"' % E(desc), s)
    return s


def set_h1(s, text):
    return re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + E(text) + m.group(2), s, count=1, flags=re.S)


PAGES = {
    'p/c-premier-women.html': dict(
        title='كرة السلة سيدات 2026/2027 — ترتيب ونتائج دوري المرتبط سيدات | Egy Basketball',
        desc='كرة السلة سيدات في مصر: ترتيب ونتائج دوري المرتبط سيدات موسم ٢٠٢٦/٢٠٢٧، كل الفرق '
             'والمباريات والجداول محدّثة بعد كل جولة.',
        h1='كرة السلة سيدات — دوري المرتبط سيدات 2026/2027'),
    'p/c-premier-b-women.html': dict(
        title='كرة السلة سيدات — ترتيب ونتائج الدوري الممتاز ب سيدات 2026/2027 | Egy Basketball',
        desc='كرة السلة سيدات: ترتيب ونتائج الدوري الممتاز ب سيدات موسم ٢٠٢٦/٢٠٢٧، الفرق والجداول '
             'وكل المباريات في مكان واحد.',
        h1='كرة السلة سيدات — الدوري الممتاز ب سيدات 2026/2027'),
    'p/c-first-women.html': dict(
        title='كرة السلة سيدات — ترتيب ونتائج الدرجة الأولى سيدات 2026/2027 | Egy Basketball',
        desc='كرة السلة سيدات: ترتيب ونتائج الدرجة الأولى سيدات موسم ٢٠٢٦/٢٠٢٧، الفرق والجداول '
             'والمباريات محدّثة.',
        h1='كرة السلة سيدات — الدرجة الأولى سيدات 2026/2027'),
    'p/ahly-women-players.html': dict(
        title='لاعبات الأهلي — كرة السلة سيدات: الملفات والقوائم | Egy Basketball',
        desc='ملفات لاعبات النادي الأهلي في كرة السلة سيدات: السيرة والألقاب والمصادر، والقائمة '
             'بتكبر كل ما نوثّق لاعبة بمصدر منشور.',
        h1=None),
    'p/club-nasr-city-sporting-club.html': dict(
        title='مدينة نصر الرياضي (Nasr City Sporting Club): فرق ونتائج ومباريات كرة السلة | Egy Basketball',
        desc='Nasr City Sporting Club — مدينة نصر الرياضي: فرق كرة السلة، النتائج، الترتيب، '
             'والمباريات القادمة في بطولات منطقة القاهرة.',
        h1=None),
    'p/legend-soraya-mohamed.html': dict(
        title='ثريا محمد (Soraya Mohamed) — كليوباترا السلة المصرية | Egy Basketball',
        desc='ثريا محمد (Soraya Mohamed): صانعة لعب ومدافع مسدد، النادي الأهلي ومنتخب مصر لكرة السلة '
             'سيدات — السيرة والألقاب والمصادر.',
        h1='ثريا محمد (Soraya Mohamed)'),
    'p/tournaments.html': dict(
        title='البطولات وترتيب دوري السلة المصري 2026 | Egy Basketball',
        desc='كل بطولات كرة السلة المصرية 2026/2027 في مكان واحد: ترتيب دوري السلة المصري 2026، '
             'دوري المرتبط والممتاز ب والدرجة الأولى، ومناطق الفئات السنية.',
        h1='البطولات وترتيب دوري السلة المصري 2026'),
}

for rel, cfg in PAGES.items():
    if not os.path.exists(os.path.join(ROOT, rel)):
        print('missing', rel)
        continue
    s = rd(rel)
    s = set_meta(s, cfg['title'], cfg['desc'])
    if cfg['h1']:
        s = set_h1(s, cfg['h1'])
    if rel == 'p/legend-soraya-mohamed.html':
        s = s.replace('<span>عبد العظيم عشري | أساطير كرة السلة المصرية | Egy Basketball</span>',
                      '<span>ثريا محمد (Soraya Mohamed) | أساطير كرة السلة المصرية | Egy Basketball</span>')
    wr(rel, s)
    print('seo ok', rel)


# ---------- the «تعريف كرة السلة» article ----------
SECTIONS_AR = [
    ('تعريف كرة السلة',
     'كرة السلة رياضة جماعية بيلعبها فريقين على ملعب واحد، وكل فريق بينزل بـ٥ لاعبين. الهدف إن الفريق '
     'يسجّل نقاط أكتر من التاني عن طريق إدخال الكرة في سلة الخصم. الكرة بتتحرك بالتمرير أو بالتنطيط '
     '(الدريبل)، واللاعب ماينفعش يمشي بالكرة من غير تنطيط.'),
    ('الملعب والسلة',
     'الملعب طوله ٢٨ متر وعرضه ١٥ متر (مقاسات الاتحاد الدولي). السلة عبارة عن حلقة معدنية قطرها ٤٥ '
     'سنتيمتر، وارتفاعها ٣٫٠٥ متر عن الأرض، وخلفها لوحة.'),
    ('مدة المباراة',
     'المباراة أربع فترات (أرباع)، كل ربع ١٠ دقايق في قوانين الاتحاد الدولي، وبينهم فترات راحة. لو '
     'النتيجة متعادلة في الآخر بيلعبوا وقت إضافي ٥ دقايق، وبيتكرر لحد ما فيه فريق يكسب.'),
    ('إزاي بتتحسب النقاط',
     'التسجيل من جوه القوس = نقطتين، ومن ورا قوس التلاتة = ٣ نقاط، والرمية الحرة = نقطة واحدة. '
     'الرمية الحرة بتتحسب لما يحصل خطأ على اللاعب وهو بيصوّب.'),
    ('المخالفات الأساسية',
     'أشهر المخالفات: المشي بالكرة من غير تنطيط، التنطيط المزدوج، والخروج بالكرة بره حدود الملعب. '
     'وفي مخالفات بالوقت: ٢٤ ثانية للهجوم، ٨ ثواني لعبور الكرة للنص التاني، ٣ ثواني جوه منطقة '
     'الخصم، و٥ ثواني في رمي الكرة من بره.'),
    ('الأخطاء وخروج اللاعب',
     'اللاعب اللي بياخد ٥ أخطاء شخصية بيخرج من المباراة. الأخطاء بتتحسب لما يحصل تلامس غير قانوني، '
     'وبعض الأخطاء بيدي للفريق التاني رميات حرة أو استحواذ.'),
    ('أنواع كرة السلة',
     'فيه كرة السلة ٥ ضد ٥ (النوع الأساسي)، وكرة السلة ٣ ضد ٣ اللي بقت لعبة أولمبية، وكرة السلة '
     'سيدات اللي بتلعب بنفس القوانين. وفي مصر فيه دوري مرتبط رجال، وممتاز ب، ودرجة أولى، وبطولات '
     'للمناطق في المراحل السنية، وكلها متابَعة على الموقع بالنتايج والترتيب.'),
]
SECTIONS_EN = [
    ('What basketball is',
     'Basketball is a team sport played by two teams of five players each. The aim is to score more '
     'points than the other team by putting the ball through the opponent\'s basket. The ball moves by '
     'passing or dribbling, and a player cannot walk with the ball without dribbling.'),
    ('The court and the basket',
     'The court is 28 metres long and 15 metres wide (FIBA measurements). The rim is 45 centimetres '
     'across and sits 3.05 metres above the floor, with a backboard behind it.'),
    ('How long a game lasts',
     'A game is four quarters of 10 minutes under FIBA rules, with breaks in between. If the score is '
     'level at the end, teams play a 5-minute overtime, repeated until one team wins.'),
    ('How points are scored',
     'A basket from inside the arc is worth two points, from beyond the three-point arc three points, '
     'and a free throw one point. Free throws follow a foul on a shooter.'),
    ('The main violations',
     'The best-known violations are travelling (walking without dribbling), double dribble and taking '
     'the ball out of bounds. There are also time limits: 24 seconds to shoot, 8 seconds to cross the '
     'halfway line, 3 seconds in the opponent\'s restricted area and 5 seconds to inbound the ball.'),
    ('Fouls and disqualification',
     'A player who commits five personal fouls is out of the game. Fouls are called for illegal '
     'contact, and some of them give the other team free throws or the ball.'),
    ('Kinds of basketball',
     'There is 5-on-5 basketball (the main form), 3x3 basketball, now an Olympic sport, and women\'s '
     'basketball, played under the same rules. In Egypt the season includes the Murtabit men\'s league, '
     'Premier B, the First Division and the regional age-group competitions, all covered here with '
     'results and standings.'),
]


def build_def(lang):
    shell = rd('p/basketball-rules-for-beginners.html')
    head_end = shell.index('</head>')
    head_html = shell[:head_end]
    tail = shell[head_end:]
    if lang == 'ar':
        title = 'تعريف كرة السلة — قواعد اللعبة ببساطة | Egy Basketball'
        desc = ('تعريف كرة السلة: إيه هي اللعبة، عدد اللاعبين، مقاسات الملعب والسلة، مدة المباراة، '
                'طريقة حساب النقاط، المخالفات الأساسية، وأنواع كرة السلة ٥×٥ و٣×٣ وسيدات.')
        h1 = 'تعريف كرة السلة'
        lead = ('كرة السلة من أشهر الرياضات الجماعية في العالم وفي مصر. الصفحة دي بتشرح تعريف اللعبة '
                'وقواعدها الأساسية ببساطة، وتوصلّك لصفحات الترتيب والنتايج والفرق على الموقع.')
        secs = SECTIONS_AR
        links = ('<h2>اقرا كمان</h2><ul>'
                 '<li><a href="standings.html">ترتيب دوري السلة المصري 2026</a></li>'
                 '<li><a href="c-premier-women.html">كرة السلة سيدات — دوري المرتبط سيدات</a></li>'
                 '<li><a href="c-premier-b-women.html">الدوري الممتاز ب سيدات</a></li>'
                 '<li><a href="basketball-rules-for-beginners.html">قواعد كرة السلة الأساسية للمبتدئين</a></li>'
                 '<li><a href="results.html">نتائج مباريات كرة السلة في مصر</a></li></ul>')
        path = 'p/' + DEF_AR
        canon = SITE + '/p/' + DEF_AR
    else:
        title = 'What is basketball? The game and its basic rules | Egy Basketball'
        desc = ('What basketball is: the two teams of five, court and basket measurements, how long a '
                'game lasts, how points are scored, the main violations and the kinds of basketball.')
        h1 = 'What is basketball?'
        lead = ('Basketball is one of the most played team sports in the world and in Egypt. This page '
                'explains the game and its basic rules in plain words, and links to the standings, '
                'results and team pages on the site.')
        secs = SECTIONS_EN
        links = ('<h2>Read next</h2><ul>'
                 '<li><a href="../p/standings.html">Egyptian basketball league standings 2026</a></li>'
                 '<li><a href="../p/c-premier-women.html">Women\'s basketball — Murtabit women</a></li>'
                 '<li><a href="../p/basketball-rules-for-beginners.html">Basketball rules for beginners</a></li></ul>')
        path = 'en/p/' + DEF_EN
        canon = SITE + '/en/p/' + DEF_EN
    head_html = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), head_html, count=1, flags=re.S)
    head_html = re.sub(r'<meta name="description" content="[^"]*"',
                       '<meta name="description" content="%s"' % E(desc), head_html)
    head_html = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % canon, head_html)
    for prop, val in (('og:title', title), ('og:description', desc), ('og:url', canon)):
        head_html = re.sub(r'<meta property="%s" content="[^"]*"' % prop,
                           '<meta property="%s" content="%s"' % (prop, E(val)), head_html)
    head_html = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', head_html)
    head_html += ('<link rel="alternate" hreflang="ar" href="%s/p/%s"/><link rel="alternate" hreflang="en" '
                  'href="%s/en/p/%s"/><link rel="alternate" hreflang="x-default" href="%s/p/%s"/>'
                  % (SITE, DEF_AR, SITE, DEF_EN, SITE, DEF_AR))
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
          "inLanguage": lang, "mainEntityOfPage": canon,
          "author": {"@type": "Organization", "name": "Egy Basketball"},
          "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}}
    head_html += '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False)
    body = ['<div class="nw"><p>%s</p>' % E(lead)]
    for head, text in secs:
        body.append('<h2>%s</h2><p>%s</p>' % (E(head), E(text)))
    body.append(links + '</div>')
    m = re.search(r"<div class='post-body entry-content float-container'[^>]*>", tail)
    start = m.end()
    end = tail.index("<div class='post-bottom'") if "<div class='post-bottom'" in tail else tail.rindex('<script>')
    page = head_html + '</head>' + set_h1(tail[:start], h1) + ''.join(body) + tail[end:]
    os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
    wr(path, page)
    print('wrote', path, len(page))


build_def('ar')
build_def('en')

# ---------- internal links + sitemap ----------
HOME_BLOCK = ('<!--seo-queries-start--><div class="nw" style="margin:14px 0">'
              '<h2 style="font-size:20px;color:#1B2A41">كرة السلة في مصر</h2><ul>'
              '<li><a href="p/ta3reef-korat-al-salla.html">تعريف كرة السلة</a> — اللعبة وقواعدها ببساطة</li>'
              '<li><a href="p/standings.html">ترتيب دوري السلة المصري 2026</a></li>'
              '<li><a href="p/c-premier-women.html">كرة السلة سيدات</a> — دوري المرتبط سيدات</li>'
              '<li><a href="p/c-premier-b-women.html">الدوري الممتاز ب سيدات</a></li>'
              '<li><a href="p/tournaments.html">كل البطولات</a></li></ul></div><!--seo-queries-end-->')
h = rd('index.html')
h = re.sub(r'<!--seo-queries-start-->.*?<!--seo-queries-end-->', '', h, flags=re.S)
i = h.find('<!--/STB-->')
if i > 0:
    i += len('<!--/STB-->')
    h = h[:i] + HOME_BLOCK + h[i:]
    wr('index.html', h)
    print('home links ok at', i)
else:
    print('home anchor not found')

for rel in ('p/standings.html', 'p/tournaments.html', 'p/c-premier-women.html'):
    if not os.path.exists(os.path.join(ROOT, rel)):
        continue
    s = rd(rel)
    if 'ta3reef-korat-al-salla' in s:
        continue
    block = ('<p style="margin:12px 0"><a href="ta3reef-korat-al-salla.html" style="font-weight:700">'
             'تعريف كرة السلة</a> · <a href="standings.html">ترتيب دوري السلة المصري 2026</a> · '
             '<a href="c-premier-women.html">كرة السلة سيدات</a></p>')
    m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    if m:
        s = s[:m.end()] + block + s[m.end():]
        wr(rel, s)
        print('links ok', rel)

sp = rd('sitemap-pages.xml')
for url in (SITE + '/p/' + DEF_AR, SITE + '/en/p/' + DEF_EN):
    if url in sp:
        continue
    entry = '<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (url, TODAY)
    lines = sp.split('\n')
    idx = len(lines) - 1
    for i, ln in enumerate(lines):
        m = re.search(r'<loc>([^<]+)</loc>', ln)
        if m and m.group(1) > url:
            idx = i
            break
    lines.insert(idx, entry)
    sp = '\n'.join(lines)
wr('sitemap-pages.xml', sp)
print('sitemap ok')
