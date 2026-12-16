# -*- coding: utf-8 -*-
"""Build the AR + EN news pages for the WBLA 2026 results of 13-14 December 2026
(Al Ahly 85-68 FBA, Primeiro de Agosto 58-65 MFM Queens).

Data comes from the site's own files:
  - p/wbla-match-4873.html / p/wbla-match-4874.html (scores, quarters)
  - scripts/central/wbla_official.json (match 4874 quarters + top scorers)
  - p/news-wbla-ahly-fba-result-2026-12-13.html (Ahly-FBA box score figures already on the site)
  - p/wbla-2026-standings.html (group records after both games)
"""
import json
import re
from urllib.parse import quote

AR_SLUG = 'news-wbla-results-2026-12-14'
EN_SLUG = 'en-news-wbla-results-2026-12-14'
AR_URL = 'https://egybasketball.com/p/%s.html' % AR_SLUG
EN_URL = 'https://egybasketball.com/en/p/%s.html' % EN_SLUG
CARD = 'https://egybasketball.com/media/women/wbla-ahly-fba-square-2026-12-13.png'
PUB = '2026-12-14T17:35:00+02:00'

AR_TITLE = 'WBLA 2026: الأهلي 85-68 إف بي إيه وبريميرو دي أجوستو 58-65 إم إف إم كوينز'
AR_H1 = 'الأهلي يكسب إف بي إيه 85–68 وبريميرو دي أجوستو يخسر 58–65 من إم إف إم كوينز'
AR_DESC = ('نتائج بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة: الأهلي كسب إف بي إيه 85 مقابل 68 '
           'في المجموعة الأولى، وإم إف إم كوينز كسب بريميرو دي أجوستو 65 مقابل 58 في المجموعة الثالثة.')
AR_KW = ('نتائج WBLA 2026, بطولة إفريقيا للأندية لكرة السلة سيدات, بطولة إفريقيا للأندية للسيدات, القاهرة, '
         'الأهلي, إف بي إيه, FBA, بريميرو دي أجوستو, إم إف إم كوينز, MFM Queens, كرة السلة سيدات, '
         'ترتيب المجموعة الأولى, ترتيب المجموعة الثالثة, سييرا ديلارد, إليزابيث دابو, إيدوبامو بيجي, '
         'Women Basketball League Africa 2026, Al Ahly, Primeiro de Agosto, MFM Queens')

EN_TITLE = 'WBLA 2026: Al Ahly 85-68 FBA and MFM Queens 65-58 Primeiro de Agosto'
EN_H1 = 'Al Ahly beat FBA 85-68 as MFM Queens edge Primeiro de Agosto 65-58 in Cairo'
EN_DESC = ('WBLA 2026 results in Cairo: Al Ahly beat FBA 85-68 in Group A on 13 December and MFM Queens beat '
           'Primeiro de Agosto 65-58 in Group C on 14 December. Quarters, top scorers and group standings.')
EN_KW = ('WBLA 2026 results, Women Basketball League Africa 2026, Al Ahly, FBA, Primeiro de Agosto, MFM Queens, '
         'Idubamo Beggi, Denise Pascoal, Cierra Dillard, Elisabeth Dabou, Cairo, Group A, Group C, '
         'women basketball Africa')

# ---------------------------------------------------------------- article body (AR)
AR_BODY = '''<div class="nw">
<p class="dt">الاثنين 14 ديسمبر 2026 — صالة الأمير عبد الله الفيصل – الجزيرة، الجزيرة، القاهرة</p>
<p>كسب الأهلي المصري مباراته الثانية في المجموعة الأولى ببطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) على حساب FBA - Friend’s Basketball Association (إف بي إيه) الإيفواري بنتيجة 85 مقابل 68، يوم الأحد 13 ديسمبر 2026، قبل أن يكسب MFM Queens Basketball (إم إف إم كوينز) النيجيري مباراته أمام Clube Desportivo 1° de Agosto (بريميرو دي أجوستو) الأنجولي 65 مقابل 58، يوم الاثنين 14 ديسمبر، في المجموعة الثالثة.</p>
<h2>الأهلي 85 – 68 إف بي إيه</h2>
<p>انتهت الأرباع لصالح الأهلي كالتالي: 19-14 و27-13 و15-19 و24-22، أي أن الأهلي حسم الشوط الأول 46 مقابل 27، ثم كسب إف بي إيه الربع الثالث 19 مقابل 15 قبل أن يعود الأهلي ويكسب الرابع 24 مقابل 22.</p>
<p>الأهلي سدد 36.1% من الملعب مقابل 37.1% لإف بي إيه، لكنه حسم المباراة من أماكن أخرى: 49 متابعة مقابل 35، و22 تمريرة حاسمة، و28 من 33 من رميات الفاول. قادت Cierra Dillard الأهلي بـ16 نقطة (4 من 7 من الملعب و7 من 7 من الفاول) مع 7 متابعات و5 تمريرات حاسمة، وأضافت Hagar Amer 15 نقطة، وLaeticia Amihere 14 نقطة مع 13 متابعة، وDestiny Littleton 12 نقطة و8 تمريرات حاسمة، وNadine Mohamed 10 نقاط، وNourallah Abdelalim 9 نقاط و12 متابعة.</p>
<p>على الجانب الآخر سجلت Elisabeth Dabou 37 من 68 نقطة لإف بي إيه (13 من 25 من الملعب و10 من 13 من الفاول) مع 8 متابعات، وأضافت Hanna Amani 12 نقطة، وDoumbia 8 نقاط و6 تمريرات حاسمة، وأخذ Mbodj 7 متابعات، وصدّ الفريق الإيفواري 5 كرات.</p>
<h2>بريميرو دي أجوستو 58 – 65 إم إف إم كوينز</h2>
<p>في المجموعة الثالثة، كسب إم إف إم كوينز 65 مقابل 58. الأرباع (بريميرو أولاً): 12-16 و16-10 و14-21 و16-18. بريميرو كان متقدماً 28 مقابل 26 في نهاية الشوط الأول، لكن إم إف إم كوينز كسب الربع الثالث 21 مقابل 14 وقلب النتيجة إلى 47 مقابل 42 قبل الربع الأخير، وحافظ على الفارق في الربع الرابع 18 مقابل 16.</p>
<p>أعلى مسجلة في المباراة كانت Idubamo Beggi لصالح إم إف إم كوينز بـ32 نقطة، وأفضل مسجلة عند بريميرو دي أجوستو Denise Pascoal بـ25 نقطة.</p>
<h2>ترتيب المجموعتين بعد النتيجتين</h2>
<p>في المجموعة الأولى، الأهلي في الصدارة بفوزين من مباراتين (له 178 نقطة وعليه 132)، وإف بي إيه ثانياً بفوز وخسارة، وسي إن إس إس وبريف هارتس بدون فوز. الأهلي يلعب مباراته الثالثة والأخيرة في دور المجموعات أمام بريف هارتس يوم الثلاثاء 15 ديسمبر 2026.</p>
<p>في المجموعة الثالثة، إم إف إم كوينز رفع رصيده إلى فوز وخسارة (103 نقاط له و136 عليه)، وبقي بريميرو دي أجوستو بدون فوز بعد خسارتين (118 له و141 عليه)، مع الجيش الرواندي والقوات المسلحة (FAP) ولكل منهما فوز من مباراة واحدة.</p>
<p>النظام: أول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث بيتأهلوا لربع النهائي. البطولة بتقام في القاهرة من 11 إلى 20 ديسمبر 2026 بمشاركة 12 فريق، والأهلي المصري هو المستضيف وحامل لقب 2025.</p>
<h2>روابط تهمك</h2>
<ul>
<li><a href="wbla-2026.html">صفحة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)</a></li>
<li><a href="wbla-2026-results.html">كل نتائج البطولة</a> · <a href="wbla-2026-standings.html">ترتيب المجموعات</a> · <a href="wbla-2026-schedule.html">جدول المباريات</a></li>
<li><a href="wbla-match-4873.html">صفحة مباراة الأهلي وإف بي إيه</a> · <a href="wbla-match-4874.html">صفحة مباراة بريميرو دي أجوستو وإم إف إم كوينز</a></li>
<li><a href="wbla-club-al-ahly.html">الأهلي (مصر)</a> · <a href="wbla-club-fba.html">إف بي إيه (كوت ديفوار)</a> · <a href="wbla-club-primeiro-de-agosto.html">بريميرو دي أجوستو (أنجولا)</a> · <a href="wbla-club-mfm-queens.html">إم إف إم كوينز (نيجيريا)</a></li>
<li><a href="wbla-2026-ahly-women-basketball-schedule.html">جدول مباريات الأهلي في البطولة</a> · <a href="wbla-2026-leaders.html">أفضل اللاعبات بالأرقام</a></li>
</ul>
<h2 lang="en">English summary</h2>
<div lang="en" dir="ltr">
<p>Al Ahly of Egypt beat FBA of Côte d’Ivoire 85-68 in Group A of the WBLA 2026 in Cairo on 13 December. The quarters went 19-14, 27-13, 15-19 and 24-22. Cierra Dillard led Al Ahly with 16 points; Elisabeth Dabou scored 37 for FBA. On 14 December MFM Queens of Nigeria beat Primeiro de Agosto of Angola 65-58 in Group C, after trailing 26-28 at half-time; Idubamo Beggi scored 32 for MFM and Denise Pascoal 25 for Primeiro de Agosto.</p>
</div>
<p class="src">المصدر: البوكس سكور الرسمي للمباراتين على صفحة البطولة الرسمية، والبيانات المسجلة في قاعدة بيانات الموقع.</p>
</div>'''

# ---------------------------------------------------------------- article body (EN)
EN_BODY = '''<div class="nw">
<p class="dt">Monday 14 December 2026 — Prince Abdallah Al Faisal Sports Hall, Gezira, Cairo</p>
<p>Al Ahly of Egypt won their second Group A game of the Women’s Basketball League Africa 2026 (WBLA 2026), beating FBA of Côte d’Ivoire 85-68 on Sunday 13 December. On Monday 14 December, MFM Queens of Nigeria beat Primeiro de Agosto of Angola 65-58 in Group C.</p>
<h2>Al Ahly 85-68 FBA</h2>
<p>The quarters went 19-14, 27-13, 15-19 and 24-22: Al Ahly led 46-27 at half-time, FBA took the third quarter 19-15, and Al Ahly closed it out 24-22.</p>
<p>Al Ahly shot 36.1% from the field to FBA’s 37.1% and won the game elsewhere: 49 rebounds to 35, 22 assists and 28 of 33 from the free-throw line. Cierra Dillard led them with 16 points (4 of 7 from the field, 7 of 7 from the line) plus 7 rebounds and 5 assists; Hagar Amer added 15, Laeticia Amihere 14 with 13 rebounds, Destiny Littleton 12 with 8 assists, Nadine Mohamed 10 and Nourallah Abdelalim 9 with 12 rebounds.</p>
<p>Elisabeth Dabou scored 37 of FBA’s 68 points (13 of 25 from the field, 10 of 13 from the line) with 8 rebounds. Hanna Amani added 12, Doumbia had 8 with 6 assists, Mbodj took 7 rebounds, and FBA blocked 5 shots.</p>
<h2>Primeiro de Agosto 58-65 MFM Queens</h2>
<p>The quarters (Primeiro de Agosto first): 12-16, 16-10, 14-21, 16-18. Primeiro de Agosto led 28-26 at half-time, MFM Queens took the third quarter 21-14 to lead 47-42, and held the last quarter 18-16.</p>
<p>Idubamo Beggi led all scorers with 32 points for MFM Queens; Denise Pascoal scored 25 for Primeiro de Agosto.</p>
<h2>Where the groups stand</h2>
<p>Group A: Al Ahly lead with two wins from two (178 points scored, 132 conceded), FBA are second at 1-1, and CNSS and Bravehearts are still without a win. Al Ahly play their last group game against Bravehearts on Tuesday 15 December 2026.</p>
<p>Group C: MFM Queens are 1-1 (103 scored, 136 conceded), Primeiro de Agosto are 0-2 (118 scored, 141 conceded), and APR and F.A.P are both 1-0.</p>
<p>The top two of each group and the two best third-placed teams reach the quarter-finals. The tournament runs 11-20 December 2026 in Cairo with 12 clubs; Al Ahly host as reigning champions.</p>
<h2>Links</h2>
<ul>
<li><a href="en-wbla-2026.html">WBLA 2026 tournament hub</a></li>
<li><a href="en-wbla-2026-results.html">All results</a> · <a href="en-wbla-2026-standings.html">Group standings</a> · <a href="en-wbla-2026-schedule.html">Schedule</a></li>
<li><a href="wbla-match-4873.html">Al Ahly v FBA match page</a> · <a href="wbla-match-4874.html">Primeiro de Agosto v MFM Queens match page</a></li>
<li><a href="en-wbla-club-al-ahly.html">Al Ahly (Egypt)</a> · <a href="en-wbla-club-fba.html">FBA (Côte d’Ivoire)</a> · <a href="en-wbla-club-primeiro-de-agosto.html">Primeiro de Agosto (Angola)</a> · <a href="en-wbla-club-mfm-queens.html">MFM Queens (Nigeria)</a></li>
<li><a href="en-wbla-2026-leaders.html">Tournament leaders</a> · <a href="en-wbla-2026-teams.html">Teams</a></li>
</ul>
<p class="src">Source: the official box scores of both games on the tournament’s official game pages, and the figures recorded in the site’s database.</p>
</div>'''

AR_TAGS = ('<p class="tags" style="direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700">'
           '#WBLA2026 #بطولة_إفريقيا_للأندية_سيدات #كرة_السلة #مصر #الأهلي</p>\n'
           '<p class="tags" style="direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700">'
           '#إف_بي_إيه #بريميرو_دي_أجوستو #إم_إف_إم_كوينز #كوت_ديفوار #أنجولا #نيجيريا</p>\n'
           '<p class="tags-en" style="direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700">'
           '#WBLA2026 #Basketball #AfricaBasketball #EgyptBasketball</p>\n'
           '<p class="tags-en" style="direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700">'
           '#AlAhly #FBA #PrimeiroDeAgosto #MFMQueens #CoteDIvoire #Angola #Nigeria</p>')

EN_TAGS = ('<p class="tags-en" style="direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700">'
           '#WBLA2026 #Basketball #AfricaBasketball #EgyptBasketball</p>\n'
           '<p class="tags-en" style="direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700">'
           '#AlAhly #FBA #PrimeiroDeAgosto #MFMQueens #CoteDIvoire #Angola #Nigeria</p>')


def strip_seo(s):
    """Remove every SEO tag the template already carries, so one clean set can be written."""
    s = re.sub(r"<title>.*?</title>", "", s, count=1, flags=re.S)
    s = re.sub(r"<link[^>]*rel=[\"']alternate[\"'][^>]*>", "", s)
    s = re.sub(r"<link[^>]*rel=[\"']canonical[\"'][^>]*>", "", s)
    s = re.sub(r"<script type=[\"']application/ld\+json[\"']>.*?</script>", "", s, flags=re.S)
    s = re.sub(r"<meta[^>]*(?:name|property)=[\"'](?:description|keywords|og:[a-z:_]+|twitter:[a-z:_]+)[\"'][^>]*>", "", s)
    return s


def head_block(title, desc, kw, url, lang, alt_lang, alt_url, ld):
    metas = [
        '<title>%s | Egy Basketball</title>' % title,
        '<meta content="%s" name="description"/>' % desc,
        '<meta content="%s" name="keywords"/>' % kw,
        '<link data-seo="1" rel="canonical" href="%s"/>' % url,
        '<link rel="alternate" hreflang="%s" href="%s"/>' % (lang, url),
        '<link rel="alternate" hreflang="%s" href="%s"/>' % (alt_lang, alt_url),
        '<link rel="alternate" hreflang="x-default" href="%s"/>' % url,
        '<meta content="%s" property="og:title"/>' % title,
        '<meta content="%s" property="og:description"/>' % desc,
        '<meta content="article" property="og:type"/>',
        '<meta content="%s" property="og:url"/>' % url,
        '<meta content="%s" property="og:locale"/>' % ('ar_EG' if lang == 'ar' else 'en_US'),
        '<meta content="Egy Basketball" property="og:site_name"/>',
        '<meta content="%s" property="og:image"/>' % CARD,
        '<meta content="1080" property="og:image:width"/>',
        '<meta content="1080" property="og:image:height"/>',
        '<meta content="%s" property="og:image:alt"/>' % ('الأهلي 85-68 إف بي إيه — WBLA 2026' if lang == 'ar' else 'Al Ahly 85-68 FBA — WBLA 2026'),
        '<meta content="summary_large_image" name="twitter:card"/>',
        '<meta content="%s" name="twitter:title"/>' % title,
        '<meta content="%s" name="twitter:description"/>' % desc,
        '<meta content="%s" name="twitter:image"/>' % CARD,
    ]
    for b in ld:
        metas.append('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False))
    return ''.join(metas)


def share_block(title, url, lang):
    t = quote(title + ' | Egy Basketball\n' + url, safe='')
    u = quote(url, safe='')
    labels = ('📲 واتساب', 'فيسبوك', 'إكس', 'تيليجرام', '🔗 نسخ الرابط', '✓ تم النسخ') if lang == 'ar' else \
             ('📲 WhatsApp', 'Facebook', 'X', 'Telegram', '🔗 Copy link', '✓ Copied')
    return ('<div class="nsh">'
            '<a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=%s&amp;url=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://t.me/share/url?url=%s&amp;text=%s">%s</a>'
            '<button type="button" class="cp" data-u="%s" data-t="%s" data-l="%s" data-ok="%s">%s</button>'
            '</div>') % (t, labels[0], u, labels[1], t, u, labels[2], u, t, labels[3],
                         url, title, labels[4], labels[5], labels[4])


def build(src_path, out_path, title, h1, desc, kw, url, lang, alt_lang, alt_url, body, tags, ld):
    s = open(src_path, encoding='utf8').read()
    # template chrome that lives inside the post body, captured before the body is swapped
    nav = re.search(r'<div data-wbla-nav="1">.*?</div>', s, re.S)
    nav = nav.group(0) if nav else ''
    by = re.search(r'<!--BY-->.*?<!--/BY-->', s, re.S)
    by = by.group(0) if by else ''
    h1m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    h1attrs = re.match(r'<h1[^>]*>', h1m.group(0)).group(0) if h1m else '<h1 class="post-title entry-title">'
    body_start = s.find('post-body entry-content')
    h1_inside_body = bool(h1m) and h1m.start() > body_start
    # the visible title, in place, wherever the template keeps it
    s = re.sub(r'<h1[^>]*>.*?</h1>', lambda m: m.group(0).split('>')[0] + '>' + h1 + '</h1>', s, count=1, flags=re.S)
    # breadcrumb trail ends on this article
    s = re.sub(r'(aria-label="مسار التنقل".*?<span>).*?(</span>)', lambda m: m.group(1) + h1 + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(aria-label="Breadcrumb".*?<span>).*?(</span>)', lambda m: m.group(1) + h1 + m.group(2), s, count=1, flags=re.S)
    s = strip_seo(s)
    s = s.replace('</head>', head_block(title, desc, kw, url, lang, alt_lang, alt_url, ld) + '</head>', 1)
    # body: nav chips, byline, (title when the template kept it inside the body), article
    i = s.find('post-body entry-content')
    k = s.find('>', i) + 1
    j = s.find('<!--SHR-->')
    head_html = nav + by + ((h1attrs + h1 + '</h1>') if h1_inside_body else '')
    s = s[:k] + head_html + body + tags + s[j:]
    # share row
    a = s.find('<div class="nsh">')
    b = s.find('</div>', s.find('</button>', a)) + len('</div>')
    s = s[:a] + share_block(title, url, lang) + s[b:]
    open(out_path, 'w', encoding='utf8').write(s)
    return s


# JSON-LD
ar_ld = [
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/"},
        {"@type": "ListItem", "position": 2, "name": "الأخبار", "item": "https://egybasketball.com/p/news.html"},
        {"@type": "ListItem", "position": 3, "name": AR_TITLE, "item": AR_URL}]},
    {"@context": "https://schema.org", "@type": "NewsArticle", "headline": AR_TITLE, "description": AR_DESC,
     "datePublished": PUB, "dateModified": PUB, "inLanguage": "ar",
     "mainEntityOfPage": {"@type": "WebPage", "@id": AR_URL}, "url": AR_URL,
     "image": {"@type": "ImageObject", "url": CARD, "width": 1080, "height": 1080},
     "keywords": AR_KW,
     "author": {"@type": "Person", "name": "الحسين محمود محمد"},
     "publisher": {"@type": "Organization", "name": "Egy Basketball",
                   "logo": {"@type": "ImageObject", "url": "https://egybasketball.com/img/og-default-ar.jpg"}},
     "mentions": [
         {"@type": "SportsEvent", "name": "Al Ahly 85-68 FBA", "startDate": "2026-12-13T20:00:00+02:00",
          "sport": "Basketball", "location": {"@type": "Place", "name": "صالة الأمير عبد الله الفيصل – الجزيرة، الجزيرة، القاهرة"},
          "competitor": [{"@type": "SportsTeam", "name": "Al Ahly Sporting Club"},
                         {"@type": "SportsTeam", "name": "FBA - Friend’s Basketball Association"}]},
         {"@type": "SportsEvent", "name": "Primeiro de Agosto 58-65 MFM Queens", "startDate": "2026-12-14T15:00:00+02:00",
          "sport": "Basketball", "location": {"@type": "Place", "name": "صالة الأمير عبد الله الفيصل – الجزيرة، الجزيرة، القاهرة"},
          "competitor": [{"@type": "SportsTeam", "name": "Clube Desportivo 1° de Agosto"},
                         {"@type": "SportsTeam", "name": "MFM Queens Basketball"}]}]},
]
en_ld = [
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://egybasketball.com/en/index.html"},
        {"@type": "ListItem", "position": 2, "name": "News", "item": "https://egybasketball.com/en/p/news.html"},
        {"@type": "ListItem", "position": 3, "name": EN_TITLE, "item": EN_URL}]},
    {"@context": "https://schema.org", "@type": "NewsArticle", "headline": EN_TITLE, "description": EN_DESC,
     "datePublished": PUB, "dateModified": PUB, "inLanguage": "en",
     "mainEntityOfPage": {"@type": "WebPage", "@id": EN_URL}, "url": EN_URL,
     "image": {"@type": "ImageObject", "url": CARD, "width": 1080, "height": 1080},
     "keywords": EN_KW,
     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
     "publisher": {"@type": "Organization", "name": "Egy Basketball",
                   "logo": {"@type": "ImageObject", "url": "https://egybasketball.com/img/og-default-ar.jpg"}},
     "mentions": [
         {"@type": "SportsEvent", "name": "Al Ahly 85-68 FBA", "startDate": "2026-12-13T20:00:00+02:00",
          "sport": "Basketball", "location": {"@type": "Place", "name": "Prince Abdallah Al Faisal Sports Hall, Gezira, Cairo"},
          "competitor": [{"@type": "SportsTeam", "name": "Al Ahly Sporting Club"},
                         {"@type": "SportsTeam", "name": "FBA - Friend’s Basketball Association"}]},
         {"@type": "SportsEvent", "name": "Primeiro de Agosto 58-65 MFM Queens", "startDate": "2026-12-14T15:00:00+02:00",
          "sport": "Basketball", "location": {"@type": "Place", "name": "Prince Abdallah Al Faisal Sports Hall, Gezira, Cairo"},
          "competitor": [{"@type": "SportsTeam", "name": "Clube Desportivo 1° de Agosto"},
                         {"@type": "SportsTeam", "name": "MFM Queens Basketball"}]}]},
]

build('p/news-wbla-ahly-fba-result-2026-12-13.html', 'p/%s.html' % AR_SLUG,
      AR_TITLE, AR_H1, AR_DESC, AR_KW, AR_URL, 'ar', 'en', EN_URL, AR_BODY, AR_TAGS, ar_ld)
build('en/p/en-news-wbla-ahly-fba-2026-12-13.html', 'en/p/%s.html' % EN_SLUG,
      EN_TITLE, EN_H1, EN_DESC, EN_KW, EN_URL, 'en', 'ar', AR_URL, EN_BODY, EN_TAGS, en_ld)
print('built', AR_SLUG, EN_SLUG)
