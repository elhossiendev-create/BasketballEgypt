# -*- coding: utf-8 -*-
"""Draft (preview only) legend page for Mohamed Hassanein Omran — verified sources only.
Writes /p/st-legend-hassanein-preview.html and /en/p/st-legend-hassanein-preview-en.html (noindex).
Nothing is linked from the site and the live legend URLs are untouched.
"""
import html, os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
E = lambda s: html.escape(s, quote=True)

SOURCES = [
    ('الاتحاد المصري لكرة السلة — مجلس الإدارة (قائمة الرؤساء)', 'https://egypt.basketball/%d9%85%d8%ac%d9%84%d8%b3-%d8%a5%d8%af%d8%a7%d8%b1%d8%a9-%d8%a7%d9%84%d8%a5%d8%aa%d8%ad%d8%a7%d8%af/'),
    ('جريدة الجزيرة — «اللواء حسنين عمران رئيس الاتحاد العربي للسلة» (١٤ يوليو ١٩٩٩)', 'https://www.al-jazirah.com/1999/19990714/sp1.htm'),
    ('الجزيرة نت — استقالة مجلس إدارة الاتحاد العربي لكرة السلة برئاسة حسنين عمران (٢٣ أغسطس ٢٠٠٢)', 'https://www.aljazeera.net/sport/2002/8/23/%d8%a7%d8%b3%d8%aa%d9%82%d8%a7%d9%84%d8%a9-%d9%85%d8%ac%d9%84%d8%b3-%d8%a5%d8%af%d8%a7%d8%b1%d8%a9-%d8%a7%d9%84%d8%a7%d8%aa%d8%ad%d8%a7%d8%af-%d8%a7%d9%84%d8%b9%d8%b1%d8%a8%d9%8a'),
    ('إيلاف — تصريحات رئيس الاتحادين الآسيوي والقطري عن رئيس الاتحاد العربي (١٠ يوليو ٢٠٠٢)', 'https://elaph.com/Web/Archive/1026303212587698600.htm'),
]

AR_TITLE = 'محمد حسنين عمران: رئيس الاتحاد المصري لكرة السلة ١٩٩٦–٢٠٠٠ ورئيس الاتحاد العربي'
AR_BODY = (
 '<p><b>أرشيف كرة السلة المصرية — ملف قيد الاستكمال</b></p>'
 '<p>اللواء محمد حسنين عمران إداري مصري تولى رئاسة الاتحاد المصري لكرة السلة في الفترة ١٩٩٦–٢٠٠٠، '
 'وفي الفترة نفسها كان رئيسًا للاتحاد العربي لكرة السلة، وأمينًا عامًا لاتحاد الشرطة العربية.</p>'
 '<h2>بطاقة سريعة</h2><ul>'
 '<li>رئيس الاتحاد المصري لكرة السلة: ١٩٩٦–٢٠٠٠ (موقع الاتحاد الرسمي).</li>'
 '<li>رئيس الاتحاد العربي لكرة السلة: موثّق في ١٩٩٩ وفي ٢٠٠٢ (الجزيرة ١٩٩٩، الجزيرة نت ٢٠٠٢).</li>'
 '<li>أمين عام اتحاد الشرطة العربية (الجزيرة ١٩٩٩).</li></ul>'
 '<h2>رئاسة الاتحاد المصري</h2>'
 '<p>يضع موقع الاتحاد المصري لكرة السلة اسم «محمد حسنين عمران» رئيسًا للاتحاد في الفترة ١٩٩٦–٢٠٠٠، '
 'بين يوسف كمال أبوعوف (١٩٨٨–١٩٩٦) ومحمود أحمد علي (٢٠٠٠–٢٠٠٣).</p>'
 '<h2>رئاسة الاتحاد العربي</h2>'
 '<p>في ١٤ يوليو ١٩٩٩ نشرت جريدة الجزيرة حديثًا للواء حسنين عمران بصفته «رئيس الاتحاد العربي لكرة السلة '
 'وأمين عام اتحاد الشرطة العربية»، تحدّث فيه عن خطة النشاط العربي: بطولة الشباب تحت ١٩ سنة في تونس في أكتوبر ١٩٩٩، '
 'وبطولة المنتخبات العربية في الجزائر عام ٢٠٠٠، وبطولة الأندية العربية في الإمارات، ودورات للتحكيم والتدريب بالقاهرة.</p>'
 '<p>وفي ٢٣ أغسطس ٢٠٠٢ أعلن مجلس إدارة الاتحاد العربي لكرة السلة برئاسة «المصري حسنين عمران» استقالته، '
 'وهو ما غطّته الجزيرة نت، وأشارت إليه إيلاف في السياق نفسه.</p>'
 '<h2>نقاط قيد البحث</h2>'
 '<p>هذه نقاط وصلتنا ولم نجد لها مصدرًا منشورًا مستقلًا، ولا نعتبرها حقيقة إلى أن يتوفر مصدر:</p><ul>'
 '<li>تاريخ بداية رئاسته للاتحاد العربي (يُقال ١٩٩١) — لم نجد مصدرًا يحدده.</li>'
 '<li>تاريخ ومكان الميلاد، وتاريخ الوفاة.</li>'
 '<li>علاقته بنادي الزمالك كلاعب أو إداري.</li>'
 '<li>أي إنجازات أو ألقاب محددة للمنتخبات في عهده.</li></ul>'
)
EN_TITLE = 'Mohamed Hassanein Omran: Egyptian Basketball Federation president 1996-2000'
EN_BODY = (
 '<p><b>Egyptian basketball archive — file in progress</b></p>'
 '<p>Major General Mohamed Hassanein Omran was an Egyptian sports administrator who led the Egyptian '
 'Basketball Federation from 1996 to 2000, and in the same period served as president of the Arab '
 'Basketball Federation and secretary-general of the Arab Police Sports Federation.</p>'
 '<h2>At a glance</h2><ul>'
 '<li>President, Egyptian Basketball Federation: 1996-2000 (official federation site).</li>'
 '<li>President, Arab Basketball Federation: documented in 1999 and in 2002 (Al-Jazirah 1999, Al Jazeera 2002).</li>'
 '<li>Secretary-general, Arab Police Sports Federation (Al-Jazirah 1999).</li></ul>'
 '<h2>Egyptian federation</h2>'
 '<p>The Egyptian federation website lists «Mohamed Hassanein Omran» as president for 1996-2000, '
 'between Youssef Kamal Abou Ouf (1988-1996) and Mahmoud Ahmed Ali (2000-2003).</p>'
 '<h2>Arab federation</h2>'
 '<p>On 14 July 1999 Al-Jazirah published an interview with him as «president of the Arab Basketball '
 'Federation and secretary-general of the Arab Police Sports Federation», setting out the Arab calendar: '
 'the under-19 youth championship in Tunisia in October 1999, the Arab national teams championship in '
 'Algeria in 2000 and the Arab clubs championship in the UAE, plus refereeing and coaching courses in Cairo.</p>'
 '<p>On 23 August 2002 the board of the Arab Basketball Federation, headed by «the Egyptian Hassanein Omran», '
 'announced its resignation, as reported by Al Jazeera Net and referred to by Elaph.</p>'
 '<h2>Points under research</h2>'
 '<p>These reached us without an independent published source and are not treated as fact:</p><ul>'
 '<li>The start year of his Arab federation presidency (1991 is cited) — no source found.</li>'
 '<li>Date and place of birth, and date of death.</li>'
 '<li>His role at Zamalek as a player or administrator.</li>'
 '<li>Specific titles won by national teams during his term.</li></ul>'
)


def sources_html(en):
    head = '<h2>Sources</h2>' if en else '<h2>المصادر</h2>'
    items = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (u, E(t)) for t, u in SOURCES)
    tail = ('<p class="src">Compiled from the published sources above. Corrections: '
            '<a href="contact.html">contact us</a>.</p>' if en else
            '<p class="src">أُعدّ الملف من المصادر المنشورة أعلاه. للتصحيح: <a href="contact.html">تواصل معنا</a>.</p>')
    return head + '<ul>' + items + '</ul>' + tail


def build(template, out, en, title, body):
    s = open(template, encoding='utf-8').read()
    s = re.sub(r"<title>.*?</title>", '<title>%s</title>' % E(title), s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % E(title), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="https://egybasketball.com%s"' %
               ('/en/p/st-legend-hassanein-preview-en.html' if en else '/p/st-legend-hassanein-preview.html'), s, count=1)
    s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,nofollow">', s, count=1)
    if 'name="robots"' not in s:
        s = s.replace('</head>', '<meta name="robots" content="noindex,nofollow"></head>', 1)
    i = s.find('<div class="post-body entry-content')
    if i < 0:
        i = s.find("<div class='post-body entry-content")
    j = s.find('</article>', i)
    blk_start = s.find('>', i) + 1
    inner = body + sources_html(en)
    s = s[:blk_start] + inner + s[j:]
    s = re.sub(r"<h1[^>]*>.*?</h1>", "<h1 class='post-title entry-title'>%s</h1>" % E(title), s, count=1, flags=re.S)
    # breadcrumb: last crumb must name this person, not the template's
    s = re.sub(r'(<nav class="crumbs"[^>]*>.*?)<span>.*?</span>', lambda m: m.group(1) + '<span>%s</span>' % E(title), s, count=1, flags=re.S)
    open(out, 'w', encoding='utf-8').write(s)
    print('wrote', out)

build(os.path.join(ROOT, 'p', 'legend-medhat-warda.html'),
      os.path.join(ROOT, 'p', 'st-legend-hassanein-preview.html'), False, AR_TITLE, AR_BODY)
build(os.path.join(ROOT, 'en/p', 'en-legend-medhat-warda.html'),
      os.path.join(ROOT, 'en/p', 'st-legend-hassanein-preview-en.html'), True, EN_TITLE, EN_BODY)
