# -*- coding: utf-8 -*-
"""كأس السوبر المصري لكرة السلة — صفحة بطولة مستقلة (AR+EN).
طلب الحسين عبر Main 14 ديسمبر 2026: كل صف بمصدر منشور، وأي سنة مش متأكد منها تفضل بره.
المصادر (كلها منشورة ومؤرخة): btolat 171238 (2019) · ويكيبيديا ar/en (2020، مصدرها صفحة مباراة goalzz)
· masrawy 2452761 + btolat 261326 (2021) · filgoal 454072 + 365scores (2022 تنازل الأهلي)
· elbalad 5967654 + alaraby (2023) · yallakora 490891 + alahlyegypt (2024)
· el-ahly.com aid=211813 + newsroom 245230 (2025) · egyptke 127006 (سيدات 2025) · alahlyegypt (سيدات 2024)
· almasryalyoum 4408803 + cairo24 2545269 (نسخة 2026)."""
import html, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'; EN = ROOT + '/en/p/'

shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body"); j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]

def A(u, t):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t)

AR_ROWS = [
 ('2019', 'الجزيرة', 'الزمالك', '93–83', 'صالات استاد القاهرة', 'سبتمبر ٢٠١٩', 'https://www.btolat.com/news/171238', 'بطولات'),
 ('2020', 'الاتحاد السكندري', 'الأهلي', '101–94 (وقت إضافي)', '—', '٢٠٢٠', 'https://ar.wikipedia.org/wiki/%D9%83%D8%A3%D8%B3_%D8%A7%D9%84%D8%B3%D9%88%D8%A8%D8%B1_%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A_%D9%84%D9%83%D8%B1%D8%A9_%D8%A7%D9%84%D8%B3%D9%84%D8%A9', 'ويكيبيديا'),
 ('2021', 'الاتحاد السكندري', 'الزمالك', '95–46', 'صالة حسن مصطفى، ٦ أكتوبر', '١ نوفمبر ٢٠٢١', 'https://www.masrawy.com/news/details/2452761', 'مصراوي'),
 ('2022', 'الاتحاد السكندري', 'الأهلي', 'لم تُستكمل', 'صالة حسن مصطفى، ٦ أكتوبر', 'اتُحتسبت ١٢ يناير ٢٠٢٣', 'https://www.filgoal.com/articles/454072', 'FilGoal'),
 ('2023', 'الأهلي', 'الزمالك', '64–60', 'البحرين', '٢٠ أكتوبر ٢٠٢٣', 'https://www.elbalad.news/5967654', 'البلد'),
 ('2024', 'الاتحاد السكندري', 'الأهلي', '87–84 (وقت إضافي ثاني)', 'البحرين', '٢٨ نوفمبر ٢٠٢٤', 'https://www.yallakora.com/egypt-bahrain-basketball-super-cup/2949/news/490891/', 'يلاكورة'),
 ('2025', 'الأهلي', 'الاتحاد السكندري', '89–85', 'الغردقة', '٢٨ ديسمبر ٢٠٢٥', 'https://www.el-ahly.com/Pages/News?aid=211813', 'الأهلي الرسمي'),
]
EN_ROWS = [
 ('2019', 'Gezira', 'Zamalek', '93-83', 'Cairo Stadium Indoor Halls', 'Sep 2019', 'https://www.btolat.com/news/171238', 'btolat'),
 ('2020', 'Al Ittihad', 'Al Ahly', '101-94 (OT)', '-', '2020', 'https://en.wikipedia.org/wiki/Egypt_Basketball_Super_Cup', 'Wikipedia'),
 ('2021', 'Al Ittihad', 'Zamalek', '95-46', 'Hassan Moustafa Hall, 6 October', '1 Nov 2021', 'https://www.masrawy.com/news/details/2452761', 'Masrawy'),
 ('2022', 'Al Ittihad', 'Al Ahly', 'not completed', 'Hassan Moustafa Hall, 6 October', 'awarded 12 Jan 2023', 'https://www.filgoal.com/articles/454072', 'FilGoal'),
 ('2023', 'Al Ahly', 'Zamalek', '64-60', 'Bahrain', '20 Oct 2023', 'https://www.elbalad.news/5967654', 'El Balad'),
 ('2024', 'Al Ittihad', 'Al Ahly', '87-84 (2OT)', 'Bahrain', '28 Nov 2024', 'https://www.yallakora.com/egypt-bahrain-basketball-super-cup/2949/news/490891/', 'Yallakora'),
 ('2025', 'Al Ahly', 'Al Ittihad', '89-85', 'Hurghada', '28 Dec 2025', 'https://www.el-ahly.com/Pages/News?aid=211813', 'Al Ahly official'),
]
TD = '<td style="border:1px solid #ddd;padding:6px">%s</td>'
TDC = '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'

def _td(v, center=False, bold=False):
    st = 'border:1px solid #ddd;padding:6px' + (';text-align:center' if center else '')
    return '<td style="%s">%s</td>' % (st, ('<b>%s</b>' % v) if bold else v)

def _row(cells):
    return '<tr>' + ''.join(cells) + '</tr>'

ar_rows = ''.join(_row([_td(y, center=True, bold=True), _td(w, bold=True), _td(l), _td(sc, center=True),
                        _td(v), _td(d), _td(A(u, src))])
                  for y, w, l, sc, v, d, u, src in AR_ROWS)

en_rows = ''.join(_row([_td(y, center=True, bold=True), _td(w, bold=True), _td(l), _td(sc, center=True),
                        _td(v), _td(d), _td(A(u, src))])
                  for y, w, l, sc, v, d, u, src in EN_ROWS)

AR_W = [('2024', 'الأهلي', 'سبورتنج', '—', '١٠ نوفمبر ٢٠٢٤',
         'https://www.alahlyegypt.com/ar/news/article/%D8%B3%D9%8A%D8%AF%D8%A7%D8%AA-%D8%B3%D9%84%D8%A9-%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A-%D9%8A%D8%AA%D9%88%D8%AC-%D8%A8%D9%83%D8%A3%D8%B3-%D8%A7%D9%84%D8%B3%D9%88%D8%A8%D8%B1-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A', 'الأهلي الرسمي'),
        ('2025', 'سبورتنج', 'الأهلي', '68–63', '٢١ ديسمبر ٢٠٢٥', 'https://www.egyptke.com/127006', 'EgyptKE')]
EN_W = [('2024', 'Al Ahly', 'Sporting', '-', '10 Nov 2024',
         'https://www.alahlyegypt.com/ar/news/article/%D8%B3%D9%8A%D8%AF%D8%A7%D8%AA-%D8%B3%D9%84%D8%A9-%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A-%D9%8A%D8%AA%D9%88%D8%AC-%D8%A8%D9%83%D8%A3%D8%B3-%D8%A7%D9%84%D8%B3%D9%88%D8%A8%D8%B1-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A', 'Al Ahly official'),
        ('2025', 'Sporting', 'Al Ahly', '68-63', '21 Dec 2025', 'https://www.egyptke.com/127006', 'EgyptKE')]

def wrows(rows):
    return ''.join(_row([_td(y, center=True, bold=True), _td(w, bold=True), _td(l), _td(sc, center=True),
                         _td(d), _td(A(u, src))]) for y, w, l, sc, d, u, src in rows)

AR_URL = 'https://egybasketball.com/p/super-cup.html'
EN_URL = 'https://egybasketball.com/en/p/en-super-cup.html'

ld_ev = {"@context": "https://schema.org", "@type": "SportsEvent",
  "name": "كأس السوبر المصري لكرة السلة ٢٠٢٦ — الأهلي × الزمالك",
  "startDate": "2026-12-14T20:00:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
  "location": {"@type": "Place", "name": "الصالة الرئيسية — مجمع صالات د. حسن مصطفى",
               "address": {"@type": "PostalAddress", "addressLocality": "مدينة السادس من أكتوبر", "addressCountry": "EG"}},
  "competitor": [{"@type": "SportsTeam", "name": "الأهلي"}, {"@type": "SportsTeam", "name": "الزمالك"}],
  "organizer": {"@type": "Organization", "name": "الاتحاد المصري لكرة السلة"}}
ld_list = {"@context": "https://schema.org", "@type": "ItemList",
  "name": "كأس السوبر المصري لكرة السلة — الفايزون سنة بسنة",
  "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": "%s: %s" % (y, w)}
                      for k, (y, w, l, s, v, d, u, src) in enumerate(AR_ROWS)]}

ar_body = (
 '<div class="nw">'
 '<h2>كأس السوبر المصري لكرة السلة — إيه هي؟</h2>'
 '<p>كأس السوبر المصري لكرة السلة بطولة بتقام <b>على مباراة واحدة</b> بين <b>بطل الدوري</b> و<b>بطل كأس مصر</b>، '
 'والجهة المنظمة ليها هي <b>الاتحاد المصري لكرة السلة</b>. البطولة أُنشئت سنة <b>٢٠٠٢</b>، واتلعبت نسخ ٢٠٠٢ و٢٠٠٤، '
 'وبعدها انتظمت سنوياً من <b>٢٠١٩</b> — والنسخ اللي ليها تقارير منشورة مدرجة في الجدول تحت.</p>'
 '<h2>نظام البطولة وحاجات فارقة في تاريخها</h2>'
 '<ul>'
 '<li><b>مباراة واحدة</b> بتحسم اللقب، مش سلسلة.</li>'
 '<li>في <b>٢٠٢١</b> لعب الزمالك بفريق تحت ٢١ سنة، بسبب الإصابات وقيود القيد — والاتحاد كسب <b>95–46</b>.</li>'
 '<li>في <b>٢٤ ديسمبر ٢٠٢٢</b> انهار جزء من مدرج صالة حسن مصطفى أثناء مباراة الأهلي والاتحاد، واتأجلت المباراة '
 'لـ١٢ يناير ٢٠٢٣، وبعدها <b>تنازل الأهلي</b> فاتُحتسب اللقب للاتحاد السكندري.</li>'
 '<li>في <b>٢٠٢٣</b> أقيمت البطولة في <b>البحرين</b> — أول مرة بره مصر — واتعادت التجربة في <b>٢٠٢٤</b> كمان.</li>'
 '<li><b>الاتحاد السكندري</b> هو الأكثر فوزاً باللقب (<b>٤ مرات</b>: ٢٠٢٠، ٢٠٢١، ٢٠٢٢، ٢٠٢٤)، بعده الجزيرة (٣)، '
 'والأهلي (٢)، والزمالك وصل النهائي ٤ مرات من غير ما يكسب.</li>'
 '</ul>'
 '<h2>الفايزون سنة بسنة — رجال</h2>'
 '<div style="overflow-x:auto"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">السنة</th><th style="padding:6px">الفايز</th>'
 '<th style="padding:6px">الوصيف</th><th style="padding:6px">النتيجة</th><th style="padding:6px">المكان</th>'
 '<th style="padding:6px">التاريخ</th><th style="padding:6px">المصدر</th></tr></thead><tbody>' + ar_rows + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">كل صف بمصدره المنشور. نسخ ٢٠٠٢ و٢٠٠٤ (الجزيرة) مذكورة في المصادر '
 'من غير تقرير مباراة منشور، فمش مدرجة في الجدول.</p>'
 '<h2>الفايزات سنة بسنة — سيدات</h2>'
 '<div style="overflow-x:auto"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">السنة</th><th style="padding:6px">الفايز</th>'
 '<th style="padding:6px">الوصيف</th><th style="padding:6px">النتيجة</th><th style="padding:6px">التاريخ</th>'
 '<th style="padding:6px">المصدر</th></tr></thead><tbody>' + wrows(AR_W) + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">نسخ السيدات الموثقة بمصدر منشور: ٢٠٢٤ و٢٠٢٥ بس.</p>'
 '<h2>نسخة ٢٠٢٦ — الأهلي × الزمالك</h2>'
 '<p>نهائي كأس السوبر المصري (بطلي موسم ٢٠٢٥/٢٠٢٦): <b>الأهلي</b> ضد <b>الزمالك</b>، '
 '<b>الاثنين ١٤ ديسمبر ٢٠٢٦</b>، الساعة <b>٨:٠٠ مساءً</b>، على الصالة الرئيسية بمجمع صالات الدكتور حسن مصطفى '
 'بمدينة السادس من أكتوبر. الأهلي بيلعب كبطل الدوري، والزمالك كبطل كأس مصر.</p>'
 '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:10px 12px">'
 '<b>الماتش:</b> <a href="super-men.html">صفحة مباراة الأهلي والزمالك في السوبر</a> — والموعد والتغييرات بتتحدث عليها. '
 'مصادر الموعد: ' + A('https://www.almasryalyoum.com/news/details/4408803', 'المصري اليوم (١٢ نوفمبر ٢٠٢٦)') + ' · '
 + A('https://www.cairo24.com/2545269', 'Cairo24 (١٢ ديسمبر ٢٠٢٦)') + '.</p>'
 '<p style="font-size:14px"><a href="super-men.html">مباراة السوبر</a> · <a href="standings.html">جداول الترتيب</a> · '
 '<a href="matches.html">كل المباريات</a> · <a href="super-cup-ahly-zamalek.html">ملف الأهلي × الزمالك</a></p>'
 '<script type="application/ld+json">' + json.dumps(ld_ev, ensure_ascii=False) + '</script>'
 '<script type="application/ld+json">' + json.dumps(ld_list, ensure_ascii=False) + '</script></div>')

en_body = (
 '<div class="nw">'
 '<h2>What the Egyptian Basketball Super Cup is</h2>'
 '<p>The Egyptian Basketball Super Cup is a one-game trophy between the <b>Super League champions</b> and the '
 '<b>Egypt Cup winners</b>, organised by the <b>Egyptian Basketball Federation</b>. It was established in <b>2002</b>, '
 'editions were played in 2002 and 2004, and it has been played every year since <b>2019</b>.</p>'
 '<h2>Format and notable editions</h2>'
 '<ul>'
 '<li>A single game decides the title, not a series.</li>'
 '<li><b>2021</b>: Zamalek fielded their Under-21 side because of injuries and registration rules; Ittihad won <b>95-46</b>.</li>'
 '<li><b>24 December 2022</b>: part of a stand at Hassan Moustafa Hall collapsed during the Ahly-Ittihad game; '
 'the match was rescheduled to 12 January 2023 and Al Ahly then <b>conceded</b>, so the title went to Ittihad.</li>'
 '<li><b>2023</b>: played in <b>Bahrain</b>, the first time outside Egypt; repeated there in <b>2024</b>.</li>'
 '<li><b>Al Ittihad Alexandria</b> have won the most titles (<b>4</b>: 2020, 2021, 2022, 2024), then Gezira (3) and Al Ahly (2). '
 'Zamalek have reached four finals without winning one.</li>'
 '</ul>'
 '<h2>Winners by year - men</h2>'
 '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">Year</th><th style="padding:6px">Winner</th>'
 '<th style="padding:6px">Runner-up</th><th style="padding:6px">Score</th><th style="padding:6px">Venue</th>'
 '<th style="padding:6px">Date</th><th style="padding:6px">Source</th></tr></thead><tbody>' + en_rows + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">Every row carries its published source. The 2002 and 2004 editions (Gezira) '
 'appear in reference lists without a published match report, so they are not listed.</p>'
 '<h2>Winners by year - women</h2>'
 '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">Year</th><th style="padding:6px">Winner</th>'
 '<th style="padding:6px">Runner-up</th><th style="padding:6px">Score</th><th style="padding:6px">Date</th>'
 '<th style="padding:6px">Source</th></tr></thead><tbody>' + wrows(EN_W) + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">Only 2024 and 2025 women\'s editions have a published source.</p>'
 '<h2>The 2026 final - Al Ahly vs Zamalek</h2>'
 '<p><b>Al Ahly</b> face <b>Zamalek</b> in the Super Cup final on <b>Monday 14 December 2026, 8:00 pm</b>, at the main hall of '
 'the Dr Hassan Moustafa Sports Complex in 6th of October City. Al Ahly play as league champions and Zamalek as Egypt Cup winners.</p>'
 '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:10px 12px"><b>Match page:</b> '
 '<a href="../../p/super-men.html">Al Ahly vs Zamalek - Super Cup final</a>. Sources for the date and time: '
 + A('https://www.almasryalyoum.com/news/details/4408803', 'Al-Masry Al-Youm (12 Nov 2026)') + ' · '
 + A('https://www.cairo24.com/2545269', 'Cairo24 (12 Dec 2026)') + '.</p>'
 '<p style="font-size:14px"><a href="../../p/super-men.html">Super Cup match</a> · <a href="../../p/standings.html">Standings</a> · '
 '<a href="../../p/matches.html">All matches</a></p>'
 '<script type="application/ld+json">' + json.dumps(ld_ev, ensure_ascii=False) + '</script>'
 '<script type="application/ld+json">' + json.dumps(ld_list, ensure_ascii=False) + '</script></div>')

def build(title, desc, body, canonical, lang, h1):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title, quote=False), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc, quote=True), h, count=1)
    if lang == 'en':
        h = h.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'").replace('lang="ar"', 'lang="en"')
    h = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>', '', h)
    h = re.sub(r'<link rel=["\']alternate["\'] hreflang=["\'][^"\']*["\'] href=["\'][^"\']*["\']\s*/?>', '', h)
    h = h.replace('</head>',
        '<link rel="canonical" href="%s"/>'
        '<link rel="alternate" hreflang="ar" href="%s"/>'
        '<link rel="alternate" hreflang="en" href="%s"/>'
        '<link rel="alternate" hreflang="x-default" href="%s"/></head>' % (canonical, AR_URL, EN_URL, AR_URL), 1)
    h = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + h1 + m.group(2), h, count=1, flags=re.S)
    return h + "<div class='post-body entry-content float-container'>" + body + "</div>" + tail

ar_title = 'كأس السوبر المصري لكرة السلة ٢٠٢٦: الفايزين سنة بسنة | Egy Basketball'
ar_desc = ('كأس السوبر المصري لكرة السلة: الفايزون سنة بسنة بمصادر منشورة (الاتحاد ٤ ألقاب، الجزيرة ٣، الأهلي ٢)، '
           'ونظام البطولة، ونسخة ٢٠٢٦ الأهلي × الزمالك ١٤ ديسمبر على صالة حسن مصطفى.')
en_title = 'Egyptian Basketball Super Cup 2026: winners by year | Egy Basketball'
en_desc = ('Egyptian Basketball Super Cup winners year by year with published sources (Ittihad 4 titles, Gezira 3, '
           'Al Ahly 2), the format, and the 2026 Al Ahly vs Zamalek final on 14 December.')

ar_page = build(ar_title, ar_desc, ar_body, AR_URL, 'ar', 'كأس السوبر المصري لكرة السلة')
en_page = build(en_title, en_desc, en_body, EN_URL, 'en', 'Egyptian Basketball Super Cup')
if APPLY:
    open(P + 'super-cup.html', 'w', encoding='utf8').write(ar_page)
    os.makedirs(EN, exist_ok=True)
    open(EN + 'en-super-cup.html', 'w', encoding='utf8').write(en_page)
print(('wrote' if APPLY else 'would write'), 'super-cup pages,', len(AR_ROWS), 'men rows +', len(AR_W), 'women rows')
