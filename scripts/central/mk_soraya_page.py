# -*- coding: utf-8 -*-
"""Player page for ثريا محمد (owner via Main, 14 Dec 2026). Every fact carries its source on the page.
Arabic page p/legend-soraya-mohamed.html + English twin en/p/en-legend-soraya-mohamed.html.
No photograph: news-site images are not licensed for us, so the page uses a designed header only."""
import html
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'
shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body")
j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]

WIKI = 'https://ar.wikipedia.org/wiki/%D8%AB%D8%B1%D9%8A%D8%A7_%D9%85%D8%AD%D9%85%D8%AF'
BALAD = 'https://www.elbalad.news/6006963'
FILGOAL = 'https://www.filgoal.com/articles/506972'
AHLY = ('https://www.alahlyegypt.com/ar/news/article/%D8%B3%D9%8A%D8%AF%D8%A7%D8%AA-%D8%B3%D9%84%D8%A9-'
        '%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A-%D8%A5%D8%B5%D8%A7%D8%A8%D8%A9-%D8%AB%D8%B1%D9%8A%D8%A7-'
        '%D9%85%D8%AD%D9%85%D8%AF-%D8%A8%D8%A7%D9%84%D8%B1%D8%A8%D8%A7%D8%B7-%D8%A7%D9%84%D8%B5%D9%84%D9%8A%D8%A8%D9%8A')
FILGOAL_RENEW = 'https://www.filgoal.com/articles/433347'

SOURCES = [
    ('ويكيبيديا العربية — ثريا محمد (آخر تحديث ٣ نوفمبر ٢٠٢٦)', WIKI),
    ('البلد — بروفايل «كليوباترا السلة المصرية»، ٢٠ نوفمبر ٢٠٢٣', BALAD),
    ('في الجول — ثريا محمد تكشف حقيقة اعتزالها، ١٠ يونيو ٢٠٢٥', FILGOAL),
    ('الموقع الرسمي للنادي الأهلي — إصابة ثريا محمد بالرباط الصليبي، ١٣ أكتوبر ٢٠٢١', AHLY),
    ('في الجول — الأهلي يجدد لثريا محمد ٤ مواسم، ٢٦ أبريل ٢٠٢٢', FILGOAL_RENEW),
]

TABLE = [
    ('أفروباسكت ٢٠١٥', '8', '9.4', '1.1', '2.5', '5.6'),
    ('أفروباسكت ٢٠١٧', '12', '15.3', '4.2', '4.3', '13.5'),
    ('تصفيات أفروباسكت ٢٠١٩', '5', '12.2', '1.6', '3.0', '9.0'),
    ('أفروباسكت ٢٠١٩', '6', '14.2', '3.3', '1.7', '11.5'),
    ('تصفيات أفروباسكت ٢٠٢١ — المنطقة الخامسة', '5', '12.8', '0.8', '3.6', '11.0'),
    ('أفروباسكت ٢٠٢١', '6', '15.2', '3.2', '2.7', '13.8'),
    ('تصفيات أفروباسكت ٢٠٢٣', '5', '13.6', '2.2', '3.6', '11.8'),
    ('أفروباسكت ٢٠٢٣', '3', '7.0', '2.0', '2.7', '3.3'),
]

def sources_ol():
    return ('<h2>المصادر</h2><ol class="lx" style="font-size:14px">'
            + ''.join('<li>%s — <a href="%s" target="_blank" rel="noopener">%s</a></li>' % (html.escape(t), u, html.escape(u))
                      for t, u in SOURCES)
            + '</ol>')

ar_body = (
    '<div class="nw">'
    '<div style="background:linear-gradient(135deg,#1B2A41,#2b4064);color:#FFF4E8;border-radius:14px;padding:16px 18px;margin:6px 0 14px">'
    '<p style="margin:0;font-size:13px;letter-spacing:1px;color:#FFC79E">أرشيف كرة السلة المصرية · EBA-088</p>'
    '<p style="margin:6px 0 0;font-size:30px;font-weight:900;line-height:1.2">ثريا محمد</p>'
    '<p style="margin:4px 0 0;font-size:15px">«كليوباترا السلة المصرية» — صانعة لعب ومدافع مسدد · النادي الأهلي · منتخب مصر</p>'
    '<p style="margin:6px 0 0;font-size:13px;color:#FFE3CC">كل معلومة في الصفحة دي لها مصدر منشور في آخرها.</p></div>'
    '<h2>بطاقة اللاعبة</h2>'
    '<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:15px">'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الاسم بالكامل</td><td style="border:1px solid #ddd;padding:6px">ثريا محمد يحيى الدغيدي</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الاسم بالإنجليزي</td><td style="border:1px solid #ddd;padding:6px">Soraya Mohamed (Threya Mohamed)</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الميلاد</td><td style="border:1px solid #ddd;padding:6px">١٦ يوليو ١٩٩٥ — القاهرة، مصر</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">المركز</td><td style="border:1px solid #ddd;padding:6px">صانعة لعب / مدافع مسدد</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الطول</td><td style="border:1px solid #ddd;padding:6px">١٫٧٣ م</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الرقم</td><td style="border:1px solid #ddd;padding:6px">٨</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">الأندية</td><td style="border:1px solid #ddd;padding:6px">نادي الصيد حتى ٢٠١٨ — النادي الأهلي من موسم ٢٠١٨/٢٠١٩</td></tr>'
    '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">التعليم</td><td style="border:1px solid #ddd;padding:6px">جامعة أكتوبر للعلوم الحديثة والآداب</td></tr>'
    '</table>'
    '<p style="font-size:13px;color:#6b7280">المصدر: ويكيبيديا العربية.</p>'

    '<h2>السيرة</h2>'
    '<p>بدأت مع نادي الصيد، ولعبت معه في البطولات المحلية والعربية. في البطولة العربية للأندية ٢٠١٥ حصلت على جائزة أفضل لاعبة وأفضل جناح، وفي نسخة ٢٠١٧ — وهي تلعب مع سبورتنج — نالت جائزتي أفضل صانعة لعب وأفضل رامية ثلاثيات.</p>'
    '<p>انتقلت إلى النادي الأهلي بداية موسم ٢٠١٨/٢٠١٩، وفي أول مواسمها معه حصل الفريق على برونزية بطولة أفريقيا للأندية ٢٠١٩، ونالت هي لقب هدافة البطولة العربية.</p>'
    '<p>في أكتوبر ٢٠٢١ تعرضت لقطع في الرباط الصليبي أبعدها عن الملاعب، وأعلن النادي الأهلي الإصابة في ١٣ أكتوبر ٢٠٢١، ورغم ذلك جدّد لها النادي في أبريل ٢٠٢٢ لمدة أربعة مواسم.</p>'
    '<p>غابت بعد ذلك أكثر من عام وثلاثة أشهر لظروف أسرية ولإنجابها مولودها الأول، وفي يونيو ٢٠٢٥ نفت في تصريحات لفي الجول تفكيرها في الاعتزال، وقالت إنها في مرحلة التأهيل استعدادًا للعودة، وإن هدفها حصد البطولة الأفريقية مع الأهلي والعودة لمنتخب مصر.</p>'
    '<p>تعد من أوائل اللاعبات اللاتي ارتدين الحجاب في منافسات الاتحاد الدولي لكرة السلة، وتقول إن ذلك جزء من هويتها وتمثيلها لبلدها.</p>'

    '<h2>الألقاب مع النادي الأهلي</h2>'
    '<ul class="lx"><li>دوري السوبر المصري: ٣ مرات</li><li>كأس مصر: مرتين</li><li>دوري المرتبط: ٥ مرات</li>'
    '<li>كأس السوبر المصري: ٤ مرات — آخرها ٢٠٢٣ على حساب الجزيرة، وكانت البطولة رقم ١٤ في مسيرتها</li>'
    '<li>برونزية بطولة أفريقيا للأندية ٢٠١٩</li></ul>'
    '<p style="font-size:13px;color:#6b7280">المصدر: البلد (٢٠ نوفمبر ٢٠٢٣) لأرقام الأهلي واللقب الرابع عشر، وويكيبيديا للبرونزية.</p>'

    '<h2>مع منتخب مصر</h2>'
    '<ul class="lx">'
    '<li>انضمت لمنتخبات مصر في سن الخامسة عشرة: فضية أفريقيا تحت ١٦ سنة ٢٠١١ وجائزة أفضل لاعبة في البطولة.</li>'
    '<li>برونزية أفريقيا تحت ١٨ سنة ٢٠١٢ وجائزة أفضل لاعبة للمرة الثانية.</li>'
    '<li>أول مشاركة مع المنتخب الأول في سن السادسة عشرة، وأصغر لاعبة مصرية تشارك مع المنتخب الأول وفق الاتحاد الدولي.</li>'
    '<li>هدافة أفروباسكت ٢٠١٩ في السنغال برصيد ٨٥ نقطة — أول لقب فردي لمصرية في البطولة.</li>'
    '<li>٣١ مباراة في بطولات أفروباسكت حتى ٢٠٢٥.</li>'
    '<li>مع منتخب ٣×٣: لقب أفريقيا ٣×٣ ٢٠١٩ في أوغندا بالفوز على مالي ١٨–١٥ في النهائي — أول لقب قاري في تاريخ كرة السلة النسائية المصرية — وأفضل لاعبة وهدافة البطولة بـ٤٨ نقطة.</li>'
    '<li>ضمن أفضل ١٠ لاعبات في العالم في ٣×٣ عام ٢٠١٩، وضمن قائمة الاتحاد الدولي لأفضل لاعبات أفريقيا في العقد ٢٠٢٠.</li>'
    '</ul>'
    '<p style="font-size:13px;color:#6b7280">المصدر: ويكيبيديا العربية.</p>'

    '<h2>متوسطاتها في بطولات فيبا مع المنتخب الأول</h2>'
    '<div style="overflow-x:auto"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
    '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">البطولة</th><th style="padding:6px">مباريات</th>'
    '<th style="padding:6px">نقطة/مباراة</th><th style="padding:6px">متابعات</th><th style="padding:6px">تمريرات حاسمة</th><th style="padding:6px">كفاءة</th></tr></thead><tbody>'
    + ''.join('<tr><td style="border:1px solid #ddd;padding:6px">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
              '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
              '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td></tr>' % r
              for r in TABLE)
    + '</tbody></table></div><p style="font-size:13px;color:#6b7280">المصدر: ويكيبيديا العربية (متوسطات موثقة بمراجعها).</p>'

    '<h2>ألقاب فردية</h2>'
    '<ul class="lx"><li>أفضل لاعبة في بطولة أفريقيا تحت ١٦ سنة (٢٠١١) وتحت ١٨ سنة (٢٠١٢).</li>'
    '<li>أفضل لاعبة في تصفيات أفريقيا ٢٠١٣.</li>'
    '<li>أفضل لاعبة وأفضل جناح في البطولة العربية للأندية مع الصيد (٢٠١٥).</li>'
    '<li>أفضل صانعة لعب وأفضل رامية ثلاثيات في البطولة العربية (٢٠١٧).</li>'
    '<li>هدافة البطولة العربية مع الأهلي، وهدافة أفروباسكت ٢٠١٩، وأفضل لاعبة وهدافة أفريقيا ٣×٣ ٢٠١٩.</li></ul>'
    '<p style="font-size:13px;color:#6b7280">المصدر: ويكيبيديا العربية.</p>'

    '<h2>ملاحظة تحريرية</h2>'
    '<p style="font-size:14px">مفيش صور في الصفحة: صور مواقع الأخبار مش مرخّصة للنشر عندنا، وصورة ويكيبيديا مش موثّق عندنا ترخيص استخدامها التجاري، فآثرنا نسيبها من غير صورة لحد ما نوثّق صورة مسموح بها.</p>'
    + sources_ol()
    + '<p style="font-size:14px"><a href="legends.html">كل أساطير كرة السلة المصرية</a> · <a href="ahly-women-players.html">لاعبات النادي الأهلي</a> · <a href="s-women-premier.html">سيدات الدوري الممتاز</a></p>'
    '</div>'
)

ar_title = 'ثريا محمد — كليوباترا السلة المصرية | لاعبة الأهلي ومنتخب مصر | Egy Basketball'
ar_desc = ('ملف ثريا محمد (Soraya Mohamed) لاعبة كرة السلة المصرية: صانعة لعب الأهلي ومنتخب مصر، مواليد ١٩٩٥، '
           'ألقابها مع الأهلي والمنتخب ومتوسطاتها في بطولات فيبا — كل معلومة بمصدرها.')

head_ar = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(ar_title, quote=False), head, count=1, flags=re.S)
head_ar = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(ar_desc, quote=True), head_ar, count=1)
head_ar = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>https://egybasketball.com/p/legend-soraya-mohamed.html\g<2>', head_ar, count=1)
head_ar = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', head_ar)
head_ar = head_ar.replace('</head>', '<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/legend-soraya-mohamed.html"/>'
                                       '<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-legend-soraya-mohamed.html"/>'
                                       '<link rel="alternate" hreflang="x-default" href="https://egybasketball.com/p/legend-soraya-mohamed.html"/></head>', 1)
ar_page = head_ar + "<div class='post-body entry-content float-container'>" + ar_body + "</div>" + tail

if APPLY:
    open(P + 'legend-soraya-mohamed.html', 'w', encoding='utf8').write(ar_page)
print('wrote p/legend-soraya-mohamed.html' if APPLY else 'would write p/legend-soraya-mohamed.html')
