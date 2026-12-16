# -*- coding: utf-8 -*-
"""News page: Ferroviario Maputo 89-86 KPA (WBLA 2026, 13 Dec) with full SEO."""
import json
import re
import sqlite3

ROOT = '/tmp/gm/'
DB = '/tmp/central/multi_v3.db'
SLUG = 'news-wbla-cfm-kpa-2026-12-13'
URL = 'https://egybasketball.com/p/%s.html' % SLUG
CARD = 'https://egybasketball.com/media/women/wbla-cfm-kpa-2026-12-13.png'
OG = 'https://egybasketball.com/media/women/og-wbla-cfm-kpa-2026-12-13.jpg'
TITLE = 'فيروفياريو مابوتو (Ferroviário de Maputo) 89 مقابل 86 KPA Women´s Basketball Team في WBLA 2026 بالقاهرة'
H1 = 'فيروفياريو مابوتو 89 مقابل 86 KPA Women´s Basketball Team: ريمونتادا في الربع الأخير'
DESC = ('Ferroviário de Maputo (فيروفياريو مابوتو) كسب KPA Women´s Basketball Team 89 مقابل 86 في المجموعة الثانية '
        'ببطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) بالقاهرة، بعد تأخر 63 مقابل 72 قبل الربع الأخير.')
KW = ('بطولة إفريقيا للأندية للسيدات, WBLA 2026, بطولة إفريقيا للأندية لكرة السلة سيدات, القاهرة, الأهلي, '
      'فيروفياريو مابوتو, KPA, كرة السلة سيدات, Ferroviário de Maputo, basquete feminino, Moçambique, '
      'Ferroviario Maputo basketball')

BODY = '''<div class="nw">
<p>حسم فيروفياريو مابوتو مباراته في المجموعة الثانية ببطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) بفوز على KPA Women´s Basketball Team بنتيجة 89 مقابل 86، يوم الأحد 13 ديسمبر 2026 على صالة الأمير عبد الله الفيصل – الجزيرة بالجزيرة في القاهرة، في الجولة الثالثة من دور المجموعات.</p>
<h2>الأرباع</h2>
<p>انتهت الأرباع لصالح الفريقين كالتالي (فيروفياريو أولاً): 17–20، 22–28، 24–24، 26–14. أي أن KPA كانت متقدمة 72 مقابل 63 قبل الربع الأخير، وكسب فيروفياريو الربع الرابع 26 مقابل 14 وقلب النتيجة.</p>
<h2>أرقام المباراة</h2>
<p>سجّل فيروفياريو مابوتو 32 من 70 محاولة من الملعب (45.7%)، وKPA سجلت 33 من 73 (45.2%). أعلى مسجلة في المباراة كانت تشيلسي لين ميتشل لصالح KPA بـ33 نقطة في 40 دقيقة كاملة، وأفضل مسجلة عند فيروفياريو إيتالي لوكاس بـ22 نقطة في 34:49 دقيقة، وبعدها ليا سكوت 21 نقطة. وسجلت KPA أيضاً كريستين أكيني 17 نقطة وفيكتوريا رينولدز 15 نقطة.</p>
<h2>ترتيب المجموعة الثانية بعد المباراة</h2>
<p>بهذه النتيجة رفع فيروفياريو مابوتو رصيده إلى فوزين من مباراتين (له 172 نقطة وعليه 122)، وبقي في صدارة المجموعة مع REG Women BBC اللي كسبت مباراتيها كذلك، بينما ظلت KPA بدون فوز بعد خسارتين، ومعها Fireball اللي خسر مباراتيه.</p>
<h2>ماذا يعني الفوز</h2>
<p>الفوز بيقرب فيروفياريو مابوتو من التأهل لربع نهائي البطولة، وبيخليه في موقف قوي قبل الجولة الأخيرة من دور المجموعات. البطولة بتقام في القاهرة من 11 إلى 20 ديسمبر بمشاركة 12 فريق، والأهلي المصري هو المستضيف وحامل لقب 2025.</p>
<h2>روابط تهمك</h2>
<ul>
<li><a href="wbla-2026.html">صفحة بطولة إفريقيا للأندية لكرة السلة سيدات 2026</a></li>
<li><a href="wbla-2026-results.html">كل نتائج البطولة</a> · <a href="wbla-2026-standings.html">ترتيب المجموعات</a></li>
<li><a href="wbla-match-4872.html">صفحة المباراة والإحصاءات الكاملة</a> · <a href="m-4872.html">تفاصيل الماتش</a></li>
</ul>
<h2 lang="pt-MZ">Ferroviário de Maputo vence o KPA por 89-86</h2>
<div lang="pt-MZ" dir="ltr">
<p>O Ferroviário de Maputo venceu o KPA Women´s Basketball Team por 89-86 neste domingo, 13 de dezembro de 2026, no Pavilhão Príncipe Abdallah Al Faisal, no Cairo, pela segunda jornada da fase de grupos da WBLA 2026 (basquete feminino). A equipa moçambicana perdia por 63-72 no fim do terceiro período e ganhou o último quarto por 26-14. Italee Lucas foi a melhor marcadora do Ferroviário, com 22 pontos.</p>
<p>Parciais: 17-20, 22-28, 24-24, 26-14. Com esta vitória, o Ferroviário de Maputo soma duas vitórias em dois jogos no Grupo B.</p>
</div>
<h2 lang="en">English summary</h2>
<div lang="en" dir="ltr">
<p>Ferroviário de Maputo beat KPA Women´s Basketball Team 89-86 on Sunday 13 December 2026 at the Prince Abdallah Al Faisal Sports Hall in Cairo (WBLA 2026, Group B). Maputo trailed 63-72 after three quarters and won the last period 26-14. Italee Lucas led Ferroviário with 22 points; Chelsea Lynn Mitchell scored 33 for KPA.</p>
</div>
<p class="src">المصدر: بوكس سكور المباراة على موقع الاتحاد الدولي لكرة السلة (FIBA) وصفحة المباراة الرسمية للبطولة. / Fonte: FIBA (caixa de resultados oficial).</p>
</div>'''

src = open(ROOT + 'p/news-wbla-cfm-fir-2026-12-11.html', encoding='utf8').read()
OLD_URL = 'https://egybasketball.com/p/news-wbla-cfm-fir-2026-12-11.html'
s = src.replace(OLD_URL, URL)

s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % TITLE, s, count=1, flags=re.S)
for pat in (r'(<meta[^>]*(?:name|property)=["\'](?:description|og:description|twitter:description)["\'][^>]*content=)(["\']).*?\2',):
    s = re.sub(pat, lambda m: m.group(1) + m.group(2) + DESC + m.group(2), s, flags=re.S)
s = re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og:title|twitter:title)["\'][^>]*content=)(["\']).*?\2',
           lambda m: m.group(1) + m.group(2) + TITLE + m.group(2), s, flags=re.S)
s = re.sub(r"(<meta[^>]*(?:property|name)=['\"](?:og:image|twitter:image)['\"][^>]*content=)(['\"]).*?\2",
           lambda m: m.group(1) + m.group(2) + OG + m.group(2), s, flags=re.S)
s = re.sub(r"(<link[^>]*rel=['\"]canonical['\"][^>]*href=)(['\"]).*?\2", lambda m: m.group(1) + m.group(2) + URL + m.group(2), s)
HL = ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (code, URL)
             for code in ('ar', 'en', 'pt-MZ', 'x-default'))
s = s.replace('<link data-seo="1" rel="canonical"', HL + '<link data-seo="1" rel="canonical"', 1)
s = re.sub(r"(<h1 class=['\"]post-title[^>]*>).*?(</h1>)", lambda m: m.group(1) + H1 + m.group(2), s, count=1, flags=re.S)

# JSON-LD: rebuild both blocks
lds = list(re.finditer(r'<script type="application/ld\+json">.*?</script>', s, re.S))
if lds:
    bread = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/"},
        {"@type": "ListItem", "position": 2, "name": "الأخبار", "item": "https://egybasketball.com/p/news.html"},
        {"@type": "ListItem", "position": 3, "name": TITLE, "item": URL}]}
    art = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": TITLE, "description": DESC,
           "datePublished": "2026-12-13T19:30:00+02:00", "dateModified": "2026-12-13T19:30:00+02:00",
           "inLanguage": "ar", "mainEntityOfPage": {"@type": "WebPage", "@id": URL}, "url": URL,
           "image": {"@type": "ImageObject", "url": CARD, "width": 1080, "height": 1080},
           "keywords": KW,
           "publisher": {"@type": "Organization", "name": "Egy Basketball",
                         "logo": {"@type": "ImageObject", "url": "https://egybasketball.com/img/og-default-ar.jpg"}},
           "about": {"@type": "SportsEvent", "name": "Ferroviario Maputo 89-86 KPA Women´s Basketball Team",
                     "startDate": "2026-12-13T17:30:00+02:00", "sport": "Basketball",
                     "location": {"@type": "Place", "name": "صالة الأمير عبد الله الفيصل – الجزيرة، الجزيرة، القاهرة"},
                     "competitor": [{"@type": "SportsTeam", "name": "Ferroviario Maputo"},
                                    {"@type": "SportsTeam", "name": "KPA Women´s Basketball Team"}]}}
    blocks = ('<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script>'
              % (json.dumps(bread, ensure_ascii=False), json.dumps(art, ensure_ascii=False)))
    first = lds[0]
    last = lds[-1]
    s = s[:first.start()] + blocks + s[last.end():]

# body: replace the article body between the h1 block and the share row
i = s.find('post-body entry-content')
j = s.find('<!--SHR-->')
if j < 0:
    j = s.find("<div class='post-bottom'>")
k = s.find('>', i) + 1
s = s[:k] + BODY + s[j:]

# og:image dimensions for the square card
s = re.sub(r"(<meta[^>]*property=['\"]og:image:width['\"][^>]*content=['\"])[^'\"]*", lambda m: m.group(1) + '1080', s)
s = re.sub(r"(<meta[^>]*property=['\"]og:image:height['\"][^>]*content=['\"])[^'\"]*", lambda m: m.group(1) + '1080', s)

open(ROOT + 'p/%s.html' % SLUG, 'w', encoding='utf8').write(s)

# news table row
db = sqlite3.connect(DB)
db.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,label,keywords) "
           "values(?,?,?,?,?,?,?,?,?,?,?,?,?)",
           (SLUG, TITLE, DESC, BODY, CARD, 1080, 1080,
            'كارد نتيجة فيروفياريو مابوتو 89-86 KPA في WBLA 2026', '2026-12-13',
            'بوكس سكور FIBA الرسمي للمباراة 137876-CFM-KPA', 'published', 'WBLA', KW))
db.commit()
print('page + news row done', SLUG)
