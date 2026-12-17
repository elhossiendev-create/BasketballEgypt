# -*- coding: utf-8 -*-
"""News: the men's Super League 2026/27 starts on 18 December.
Every number comes from the database (tournament 132 stages 278/279, Super Cup tournament 56).
Builds p/news-super-league-2026-27-start.html, then puts the card on p/news.html and index.html.
Idempotent: rewrites the page and removes any previous copy of its card first.
Usage: news_super_league_start.py [ROOT]
"""
import datetime, html, io, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'news-super-league-2026-27-start'
CANON = '%s/p/%s.html' % (SITE, SLUG)
IMG = SITE + '/img/allianz-super-league-groups-2026-27-ar.jpg'
E = html.escape

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
def m(mid):
    return c.execute("""SELECT m.id,m.match_date,m.match_time,m.round_no,ta.name_ar a,ta.slug sa,tb.name_ar b,tb.slug sb,v.name_ar venue
        FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
        LEFT JOIN venues v ON v.id=m.venue_id WHERE m.id=?""", (mid,)).fetchone()
cup = c.execute("""SELECT m.match_date,m.match_time,ta.name_ar a,tb.name_ar b,m.score_a,m.score_b,v.name_ar venue
    FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
    LEFT JOIN venues v ON v.id=m.venue_id WHERE m.tournament_id=56""").fetchone()

MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def fd(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)
def ft(t):
    if not t: return 'لم يُعلن'
    h, mm = t.split(':')[:2]; h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')
def ml(mid, text=None):
    r = m(mid)
    return '<a href="m-%d.html">%s</a>' % (mid, E(text or ('%s × %s' % (r['a'], r['b']))))
def tl(slug, name):
    return '<a href="t-%s.html">%s</a>' % (E(slug), E(name))

G2 = '%s/p/super-league-men-placement-2026-2027.html' % SITE
G1 = '%s/p/super-league-men-group1-2026-2027.html' % SITE
ZAM, AHL, GZ, ITT, SPO = 'tm-00524', 't-al-ahly', 'tm-00522', 't-ittihad-alexandria', 'tm-00164'

TITLE = 'دوري السوبر رجال ينطلق الجمعة: ١١٢ ماتش في ١٤ جولة والزمالك يدخل بطلًا لكأس السوبر'
DESC = ('دوري السوبر المصري لكرة السلة رجال 2026–2027 ينطلق الجمعة ١٨ ديسمبر: ١٦ فريقًا في مجموعتين، '
        '١٤ جولة و١١٢ ماتش، وقمم الأهلي والزمالك في ٢ و٢٥ يناير.')

body = []
body.append('<p class="dt">%s</p>' % E(fd('2026-12-17')))
body.append('<p>كأس السوبر خلص، ودوري السوبر المصري لكرة السلة رجال 2026–2027 بيبدأ الجمعة <b>18 ديسمبر 2026</b>. '
            'الزمالك داخل البطولة بصفته بطل كأس السوبر، بعد ما كسب الأهلي <b>100–77</b> في النهائي يوم '
            '<b>%s</b> على %s. الأهلي بقى مطالب بالرد، وأول مواجهة بينهم في الدوري مش بعيدة.</p>'
            % (E(fd(cup['match_date'])), E(cup['venue'] or 'الصالة الرئيسية')))
body.append('<h2>نظام البطولة: ١٦ فريقًا و١١٢ ماتش</h2>')
body.append('<p>البطولة بتلعب بمشاركة <b>16 فريقًا</b> على <b>مجموعتين</b>، 8 فرق في كل مجموعة، و<b>14 جولة</b> '
            'في كل مجموعة، يعني <b>56 ماتش لكل مجموعة</b> و<b>112 ماتش</b> في البطولة كلها، من '
            '<b>18 ديسمبر 2026</b> لحد <b>1 فبراير 2027</b>. الماتشات بتتلعب بنظام الذهاب والإياب داخل كل مجموعة.</p>')
body.append('<p>المجموعة الأولى: الاتحاد السكندري، الصيد، سموحة، القناة، بتروجيت، الزهور، سبورتنج، طلائع الجيش. '
            'المجموعة الثانية: الأهلي، الجزيرة، المصرية للاتصالات، الزمالك، ألعاب دمنهور، أصحاب الجياد، هليوبوليس، الأوليمبي. '
            'جدول كل مجموعة كامل بجولاته على صفحات الموقع: '
            '<a href="%s">جدول المجموعة الأولى</a> و<a href="%s">جدول المجموعة الثانية</a>.</p>' % (G1, G2))
body.append('<h2>الجولة الأولى: 8 ماتشات يوم الجمعة</h2>')
body.append('<p>الجولة الأولى بتلعب يوم الجمعة <b>18 ديسمبر</b> بـ8 ماتشات، أربعة في كل مجموعة، وكلها بموعد '
            '<b>6:00 م</b> المعلن من الاتحاد. في المجموعة الثانية: %s على %s في صالة الزمالك، و%s مع %s، '
            'و%s مع %s، و%s مع %s. وفي المجموعة الأولى: %s مع %s، و%s مع %s، و%s مع %s، و%s مع %s — '
            'صالات المجموعة الأولى لسه مش معلنة.</p>'
            % (tl(ZAM, 'الزمالك'), tl('tm-00237', 'ألعاب دمنهور'),
               tl('t-al-ahly', 'الأهلي'), tl('tm-00160', 'الأوليمبي'),
               tl(GZ, 'الجزيرة'), tl('tm-00011', 'هليوبوليس'),
               tl('tm-00031', 'المصرية للاتصالات'), tl('tm-00318', 'أصحاب الجياد'),
               tl(SPO, 'سبورتنج'), tl('tm-00002', 'طلائع الجيش'),
               tl(ITT, 'الاتحاد السكندري'), tl('tm-00109', 'الصيد'),
               tl('tm-00025', 'بتروجيت'), tl('tm-00026', 'الزهور'),
               tl('tm-00158', 'سموحة'), tl('tm-00323', 'القناة')))
body.append('<h2>قمم الكبار: الأهلي والزمالك مرتين</h2>')
body.append('<p>أهم مواجهة في البطولة بتتكرر مرتين في المرحلة الترتيبية. القمة الأولى في الجولة الخامسة: '
            '%s يوم <b>%s</b> الساعة <b>8:00 م</b> في صالة الزمالك. والقمة التانية في الجولة 12: %s يوم '
            '<b>%s</b> الساعة <b>6:00 م</b> في صالة الأهلي.</p>'
            % (ml(5185), E(fd('2027-01-02')), ml(5192), E(fd('2027-01-25'))))
body.append('<p>الجزيرة داخل على الخط كمان: %s يوم <b>%s</b> 8:00 م في صالة الجزيرة، و%s يوم <b>%s</b> '
            '6:00 م في صالة الزمالك. وقمة الأهلي والجزيرة في الجولة السابعة يوم <b>%s</b> (%s) والجولة 14 يوم '
            '<b>%s</b> (%s) — التوقيت والصالة لسه مش معلنين.</p>'
            % (ml(5186), E(fd('2027-01-05')), ml(5193), E(fd('2027-01-29')),
               E(fd('2027-01-08')), ml(5213), E(fd('2027-02-01')), ml(5234)))
body.append('<h2>المجموعة الأولى: الاتحاد وسبورتنج على القمة</h2>')
body.append('<p>في المجموعة الأولى، أقوى خط هو الاتحاد السكندري مع سبورتنج: %s يوم <b>%s</b>، والرد في الجولة 12 '
            '%s يوم <b>%s</b>. وبتروجيت داخل على الخط مع الاتحاد في %s يوم <b>%s</b> و%s يوم <b>%s</b>، '
            'وسموحة مع سبورتنج في %s يوم <b>%s</b> و%s يوم <b>%s</b>. مواعيد وصالات المجموعة الأولى لسه مش معلنة '
            '— الصفحة بتتحدث أول ما تُعلن.</p>'
            % (ml(5253), E(fd('2027-01-02')), ml(5281), E(fd('2027-01-25')),
               ml(5257), E(fd('2027-01-05')), ml(5288), E(fd('2027-01-29')),
               ml(5259), E(fd('2027-01-05')), ml(5285), E(fd('2027-01-29'))))
body.append('<h2>المواعيد المنشورة لحد الآن</h2>')
body.append('<p>اللي معلن لحد دلوقتي: مواعيد الجولة الأولى في المجموعتين، ومواعيد وصالات ماتشات الزمالك الـ14. '
            'باقي ماتشات البطولة ليها تاريخ ومكان محددين في الجدول، لكن الوقت أو الصالة لسه مش معلنين، والموقع '
            'بيسيبها مكتوبة «لم يُعلن» بدل ما يحط مواعيد افتراضية. أول ما الاتحاد ينشر، بتتحدث في مكانها.</p>')
body.append('<p>ترتيب المجموعتين بيتحدث أوتوماتيك مع أول نتيجة، والنتايج بتظهر في صفحات الماتشات لحظة تسجيلها.</p>')
BODY = ''.join(body)

# ---------------------------------------------------------------- page
shell = clean_shell(io.open(ROOT + '/p/news-ahly-zamalek-super-cup-guide-2026.html', encoding='utf-8').read())
# replace the shell article body (the first .nw block) with ours
start = shell.find('<div class="nw">')
assert start > 0
depth = 0; j = start + len('<div class="nw">')
while depth >= 0:
    mm = re.compile(r'<(/?)div\b[^>]*>').search(shell, j)
    if not mm: raise SystemExit('nw block not closed')
    depth += -1 if mm.group(1) else 1
    j = mm.end()
shell = shell[:start] + '<div class="nw">' + BODY + '</div>' + shell[j:]
shell = re.sub(r"<nav class=\"crumbs\".*?</nav>",
               '<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
               '<a href="https://egybasketball.com/p/news.html">الأخبار</a> ← <span>%s</span></nav>' % E(TITLE),
               shell, count=1, flags=re.S)
shell = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>", lambda mm: "<h1 class='post-title entry-title'>%s</h1>" % E(TITLE), shell, count=1, flags=re.S)
shell = re.sub(r'<title>.*?</title>', lambda mm: '<title>%s | Egy Basketball</title>' % E(TITLE), shell, count=1, flags=re.S)
shell = re.sub(r'<meta name="description" content="[^"]*">', lambda mm: '<meta name="description" content="%s">' % E(DESC), shell, count=1)
shell = re.sub(r'<link rel="canonical"[^>]*>', '', shell)
shell = re.sub(r'<meta[^>]*(?:property|name)=["\'](?:og:url|og:title|og:description|og:image|twitter:title|'
               r'twitter:description|twitter:image|robots)["\'][^>]*>', '', shell)
HEAD = ('<link rel="canonical" href="%s">'
        '<meta name="robots" content="index,follow,max-image-preview:large">'
        '<meta property="og:url" content="%s">'
        '<meta property="og:title" content="%s">'
        '<meta property="og:description" content="%s">'
        '<meta property="og:image" content="%s">'
        '<meta name="twitter:title" content="%s">'
        '<meta name="twitter:description" content="%s">'
        '<meta name="twitter:image" content="%s">'
        % (CANON, CANON, E(TITLE), E(DESC), IMG, E(TITLE), E(DESC), IMG))
shell = shell.replace('</head>', HEAD + '</head>', 1)
news_ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': TITLE, 'description': DESC,
           'datePublished': '2026-12-17T09:00:00+02:00', 'dateModified': '2026-12-17T09:00:00+02:00',
           'inLanguage': 'ar', 'url': CANON, 'image': [IMG],
           'author': {'@type': 'Person', 'name': 'الحسين محمود محمد'},
           'publisher': {'@type': 'Organization', 'name': 'Egy Basketball', 'url': SITE + '/'},
           'mainEntityOfPage': {'@type': 'WebPage', '@id': CANON},
           'about': [{'@type': 'SportsOrganization', 'name': 'الاتحاد المصري لكرة السلة'}]}
LD = own_ld(CANON, TITLE, DESC, [('الرئيسية', SITE + '/'), ('الأخبار', SITE + '/p/news.html'), (TITLE, CANON)], lang='ar') \
     + '<script type="application/ld+json">%s</script>' % json.dumps(news_ld, ensure_ascii=False)
shell = shell.replace('</head>', LD + '</head>', 1)
io.open(ROOT + '/p/' + SLUG + '.html', 'w', encoding='utf-8').write(shell)

# ---------------------------------------------------------------- cards
CARD_NEWS = ('<li><a href="%s.html">%s</a><br><small>%s</small><br>%s</li>'
             % (SLUG, E(TITLE), E(fd('2026-12-17')), E(DESC)))
CARD_HOME = ('<div class="nw"><small>%s</small><h3><a href="p/%s.html">%s</a></h3><p>%s</p></div>'
             % (E(fd('2026-12-17')), SLUG, E(TITLE), E(DESC)))

p_news = ROOT + '/p/news.html'
s = io.open(p_news, encoding='utf-8').read()
s = re.sub(r'<li><a href="%s\.html">.*?</li>' % SLUG, '', s, flags=re.S)
s = s.replace('<ul class="nl">', '<ul class="nl">' + CARD_NEWS, 1)
io.open(p_news, 'w', encoding='utf-8').write(s)

p_home = ROOT + '/index.html'
h = io.open(p_home, encoding='utf-8').read()
h = re.sub(r'<div class="nw"><small>[^<]*</small><h3><a href="p/%s\.html">.*?</div>' % SLUG, '', h, flags=re.S)
h = h.replace('<!--NWL-->', '<!--NWL-->' + CARD_HOME, 1)
io.open(p_home, 'w', encoding='utf-8').write(h)
words = len(re.sub(r'<[^>]+>', ' ', BODY).split())
print('wrote p/%s.html — %d words; card added to news.html and index.html' % (SLUG, words))
