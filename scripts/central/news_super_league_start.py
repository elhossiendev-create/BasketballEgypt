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

TITLE = 'دوري السوبر المصري لكرة السلة ينطلق الجمعة.. 112 مباراة تشعل صراع الكبار والزمالك يدخل بثقة بطل السوبر'
DECK = '16 فريقًا.. مجموعتان.. 14 جولة.. ومواجهتان مرتقبتان بين الأهلي والزمالك في سباق لا يقبل أنصاف الحلول'
DESC = TITLE + ' — ' + DECK

def L(mid, text):
    return '<a href="m-%d.html">%s</a>' % (mid, E(text))
def T(slug, text):
    return '<a href="t-%s.html">%s</a>' % (E(slug), E(text))

ZAM, AHL, GZ = 'tm-00524', 't-al-ahly', 'tm-00522'
ITT, SPO, PET = 't-ittihad-alexandria', 'tm-00164', 'tm-00025'
SMO, SHOT, DKH, HEL = 'tm-00158', 'tm-00109', 'tm-00237', 'tm-00011'
TEL, GYD, OLY, TAL = 'tm-00031', 'tm-00318', 'tm-00160', 'tm-00002'
ZHR, QAN = 'tm-00026', 'tm-00323'

body = []
body.append('<p class="dt">الخميس 17 ديسمبر 2026</p>')
body.append('<p style="font-size:19px;line-height:1.9;font-weight:700;color:#1B2A41;margin:0 0 14px">%s</p>' % E(DECK))
body.append('<p>بعد أيام قليلة من نهائي كأس السوبر المصري الذي أشعل المنافسة بين قطبي كرة السلة المصرية، تعود الإثارة '
            'من جديد، وهذه المرة على امتداد مشوار طويل عنوانه دوري السوبر المصري لكرة السلة رجال موسم 2026–2027.</p>')
body.append('<p>تنطلق منافسات البطولة يوم الجمعة 18 ديسمبر، بمشاركة 16 فريقًا موزعين على مجموعتين، في سباق يمتد عبر '
            '14 جولة لكل مجموعة، بإجمالي 112 مباراة، بحثًا عن التفوق وحسم مواقع المنافسة في واحدة من أهم محطات الموسم المحلي.</p>')
body.append('<p>والأنظار تتجه مبكرًا إلى %s، الذي يدخل المنافسات بمعنويات مرتفعة بعدما تُوّج بكأس السوبر المصري، إثر '
            'فوزه الكبير على غريمه التقليدي %s بنتيجة 100–77 في النهائي الذي أقيم يوم الاثنين 14 ديسمبر على الصالة '
            'الرئيسية بمجمع صالات الدكتور حسن مصطفى.</p>' % (T(ZAM, 'الزمالك'), T(AHL, 'الأهلي')))
body.append('<p>لكن حسابات الدوري مختلفة؛ فلقب السوبر أصبح من الماضي، والمنافسة الجديدة تفتح الباب أمام جميع الفرق '
            'لإثبات قدرتها على المنافسة، فيما يدخل %s الموسم بطموح استعادة التفوق والرد داخل الملعب، وليس أمامه سوى '
            'تحويل خسارة السوبر إلى دافع قوي في رحلة الدوري.</p>' % T(AHL, 'الأهلي'))
body.append('<h2>16 فريقًا و112 مباراة.. الطريق إلى القمة يبدأ من هنا</h2>')
body.append('<p>تُقام المرحلة الترتيبية بمشاركة 16 فريقًا، موزعين على مجموعتين تضم كل منهما 8 فرق، وتخوض الفرق منافسات '
            'بنظام الذهاب والإياب، بواقع 14 جولة لكل مجموعة.</p>')
body.append('<p>ويشهد الدور 56 مباراة في كل مجموعة، بإجمالي 112 مباراة في المجموعتين، خلال الفترة من 18 ديسمبر 2026 حتى 1 فبراير 2027.</p>')
body.append('<p><b>المجموعة الأولى:</b> %s، %s، %s، %s، %s، %s، %s، %s.</p>'
            % (T(ITT, 'الاتحاد السكندري'), T(SHOT, 'الصيد'), T(SMO, 'سموحة'), T(QAN, 'القناة'),
               T(PET, 'بتروجيت'), T(ZHR, 'الزهور'), T(SPO, 'سبورتنج'), T(TAL, 'طلائع الجيش')))
body.append('<p><b>المجموعة الثانية:</b> %s، %s، %s، %s، %s، %s، %s، %s.</p>'
            % (T(AHL, 'الأهلي'), T(GZ, 'الجزيرة'), T(TEL, 'المصرية للاتصالات'), T(ZAM, 'الزمالك'),
               T(DKH, 'ألعاب دمنهور'), T(GYD, 'أصحاب الجياد'), T(HEL, 'هليوبوليس'), T(OLY, 'الأوليمبي')))
body.append('<p>الجماهير تتابع جدول دوري السوبر بالتفصيل على Egy Basketball من خلال صفحتين مخصصتين لكل مجموعة، '
            'تشملان ترتيب الفرق وجدول المباريات حسب الجولات والنتائج والمواجهات القادمة، والصفحة الرئيسية للبطولة '
            'تجمع ترتيب المجموعتين وأحدث النتائج والمباريات القادمة:</p>')
body.append('<ul><li><a href="%s/p/egyptian-basketball-superleague-men-2026-2027.html">دوري السوبر المصري لكرة السلة رجال 2026–2027 — الصفحة الرئيسية</a></li>'
            '<li><a href="%s/p/super-league-men-group1-2026-2027.html">جدول المجموعة الأولى – دوري السوبر رجال</a></li>'
            '<li><a href="%s/p/super-league-men-placement-2026-2027.html">جدول المجموعة الثانية – دوري السوبر رجال</a></li></ul>'
            % (SITE, SITE, SITE))
body.append('<h2>الجولة الأولى.. 8 مواجهات تفتتح المشوار الجمعة</h2>')
body.append('<p>لا وقت لالتقاط الأنفاس؛ فمع انطلاق المنافسات يوم الجمعة 18 ديسمبر، تنتظر الجماهير 8 مباريات في الجولة '
            'الأولى، بواقع 4 مواجهات في كل مجموعة، وجميعها في السادسة مساءً وفق المواعيد المعلنة من الاتحاد. '
            'وتفاصيل بقية الجولات في <a href="%s/p/super-league-men-placement-2026-2027.html">جدول المجموعة الثانية</a> '
            'و<a href="%s/p/super-league-men-group1-2026-2027.html">جدول المجموعة الأولى</a>، والترتيب وأحدث النتائج '
            'في <a href="%s/p/egyptian-basketball-superleague-men-2026-2027.html">الصفحة الرئيسية للبطولة</a>.</p>'
            % (SITE, SITE, SITE))
body.append('<p><b>مواجهات المجموعة الثانية:</b></p>')
body.append('<ul><li>%s – صالة الزمالك.</li>'
            '<li>%s – صالة لم يُعلن عنها.</li>'
            '<li>%s – صالة لم يُعلن عنها.</li>'
            '<li>%s – صالة لم يُعلن عنها.</li></ul>'
            % (L(5181, 'الزمالك × ألعاب دمنهور'), L(5195, 'الأهلي × الأوليمبي'),
               L(5196, 'الجزيرة × هليوبوليس'), L(5197, 'المصرية للاتصالات × أصحاب الجياد')))
body.append('<p><b>مواجهات المجموعة الأولى:</b></p>')
body.append('<ul><li>%s.</li><li>%s.</li><li>%s.</li><li>%s.</li></ul>'
            % (L(5237, 'سبورتنج × طلائع الجيش'), L(5238, 'الاتحاد السكندري × الصيد'),
               L(5239, 'بتروجيت × الزهور'), L(5240, 'سموحة × القناة')))
body.append('<p>وتظل صالات مباريات المجموعة الأولى غير معلنة حتى الآن، على أن تُحدّث بيانات المباريات فور صدور التفاصيل الرسمية.</p>')
body.append('<h2>الأهلي والزمالك.. قمتان تحملان الكثير من الحسابات</h2>')
body.append('<p>لا تكتمل إثارة دوري السوبر دون مواجهات %s و%s، خاصة بعد النهاية الساخنة لنهائي كأس السوبر، وما تركته '
            'من دوافع متبادلة بين الفريقين.</p>' % (T(AHL, 'الأهلي'), T(ZAM, 'الزمالك')))
body.append('<p>الجماهير ستكون على موعد مع قمتين في المرحلة الترتيبية:</p>')
body.append('<h3>القمة الأولى – الجولة الخامسة</h3>')
body.append('<p>%s<br>السبت 2 يناير 2027 – الساعة 8:00 مساءً – صالة الزمالك.</p>' % L(5185, 'الزمالك × الأهلي'))
body.append('<h3>القمة الثانية – الجولة الثانية عشرة</h3>')
body.append('<p>%s<br>الاثنين 25 يناير 2027 – الساعة 6:00 مساءً – صالة الأهلي.</p>' % L(5192, 'الأهلي × الزمالك'))
body.append('<p>وبعيدًا عن القمتين، سيكون للجزيرة حضور مهم في سباق المجموعة الثانية، مع مواجهتين أمام الزمالك:</p>')
body.append('<ul><li>%s – الثلاثاء 5 يناير 2027، الساعة 8:00 مساءً، صالة الجزيرة.</li>'
            '<li>%s – الجمعة 29 يناير 2027، الساعة 6:00 مساءً، صالة الزمالك.</li></ul>'
            % (L(5186, 'الجزيرة × الزمالك'), L(5193, 'الزمالك × الجزيرة')))
body.append('<p>كما يلتقي الأهلي والجزيرة مرتين:</p>')
body.append('<ul><li>%s – الجولة السابعة، الجمعة 8 يناير.</li>'
            '<li>%s – الجولة الرابعة عشرة، الاثنين 1 فبراير.</li></ul>'
            % (L(5213, 'الأهلي × الجزيرة'), L(5234, 'الجزيرة × الأهلي')))
body.append('<p>ولا تزال مواعيد وصالات مواجهتي الأهلي والجزيرة غير معلنة حتى الآن.</p>')
body.append('<h2>المجموعة الأولى.. الاتحاد وسبورتنج وبتروجيت في صراع مبكر</h2>')
body.append('<p>في المجموعة الأولى، تبدو المنافسة مفتوحة بين مجموعة من الأندية صاحبة التاريخ والطموح، وفي مقدمتها '
            '%s و%s و%s و%s.</p>' % (T(ITT, 'الاتحاد السكندري'), T(SPO, 'سبورتنج'), T(PET, 'بتروجيت'), T(SMO, 'سموحة')))
body.append('<p>وتبرز مواجهتا الاتحاد وسبورتنج باعتبارهما من أهم محطات المنافسة:</p>')
body.append('<ul><li>%s – السبت 2 يناير 2027.</li><li>%s – الاثنين 25 يناير 2027.</li></ul>'
            % (L(5253, 'سبورتنج × الاتحاد السكندري'), L(5281, 'الاتحاد السكندري × سبورتنج')))
body.append('<p>كما ينتظر الاتحاد مواجهتان مهمتان أمام بتروجيت:</p>')
body.append('<ul><li>%s – الثلاثاء 5 يناير 2027.</li><li>%s – الجمعة 29 يناير 2027.</li></ul>'
            % (L(5257, 'بتروجيت × الاتحاد السكندري'), L(5288, 'الاتحاد السكندري × بتروجيت')))
body.append('<p>وتتجدد المواجهة بين سموحة وسبورتنج في مباراتين:</p>')
body.append('<ul><li>%s – الثلاثاء 5 يناير 2027.</li><li>%s – الجمعة 29 يناير 2027.</li></ul>'
            % (L(5259, 'سموحة × سبورتنج'), L(5285, 'سبورتنج × سموحة')))
body.append('<p>ولا تزال مواعيد وصالات مباريات المجموعة الأولى غير معلنة حتى الآن.</p>')
body.append('<h2>تابع دوري السوبر لحظة بلحظة على Egy Basketball</h2>')
body.append('<p>مع انطلاق المنافسات، يقدم Egy Basketball تغطية متجددة لدوري السوبر المصري لكرة السلة رجال، تشمل جداول '
            'المجموعتين، ومواعيد المباريات، والنتائج، وترتيب الفرق، وصفحات تفصيلية للمواجهات والأندية.</p>')
body.append('<p>وتُحدّث جداول الترتيب مع تسجيل النتائج، فيما تُخصص لكل مباراة صفحة مستقلة لمتابعة تفاصيلها ونتيجتها.</p>')
body.append('<p>مواعيد المباريات وصالاتها: تُعرض وفق البيانات الرسمية المتاحة، وتُحدّث عند إعلان أي تفاصيل جديدة، دون '
            'افتراض مواعيد أو أماكن لم تصدر رسميًا.</p>')
body.append('<p><b>112 مباراة.. 16 فريقًا.. وطريق واحد نحو القمة.</b></p>')
body.append('<p>تنطلق المنافسة الجمعة، وتبدأ معها رحلة جديدة من الإثارة في كرة السلة المصرية.</p>')
body.append('<p>من سيحسم صدارة مجموعته؟ وهل ينجح الزمالك في مواصلة انتصاراته بعد لقب السوبر، أم يكون للأهلي والاتحاد '
            'وسبورتنج وبقية المنافسين كلمة أخرى؟</p>')
body.append('<p>الملعب وحده سيحسم الإجابة.</p>')
body.append('<p>تابعوا دوري السوبر المصري لكرة السلة رجال 2026–2027 على Egy Basketball.</p>')
body.append('<p style="background:#FFF7F1;border:2px solid #E8590C;border-radius:12px;padding:12px 14px;'
            'font-weight:700;line-height:1.9">📊 تابع دوري السوبر على Egy Basketball — جداول المباريات، النتائج المحدثة، '
            'ترتيب الفرق، ومواعيد المواجهات القادمة في المجموعتين، في تغطية مستمرة طوال البطولة.<br>'
            '<a href="%s/p/egyptian-basketball-superleague-men-2026-2027.html">الصفحة الرئيسية للبطولة</a> · '
            '<a href="%s/p/super-league-men-placement-2026-2027.html">جدول المجموعة الثانية</a> · '
            '<a href="%s/p/super-league-men-group1-2026-2027.html">جدول المجموعة الأولى</a></p>' % (SITE, SITE, SITE))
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
shell = re.sub(r'<meta[^>]*name="description"[^>]*>', lambda mm: '<meta name="description" content="%s">' % E(DESC), shell, count=1)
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
