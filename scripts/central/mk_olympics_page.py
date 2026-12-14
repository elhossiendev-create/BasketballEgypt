# -*- coding: utf-8 -*-
"""فايزو كرة السلة في الأولمبياد (AR+EN) — كل صف من قائمة ويكيميديا لميداليات كرة السلة الأولمبية.
المصدر: https://en.wikipedia.org/wiki/List_of_Olympic_medalists_in_basketball (wikitext: Men/Women/3x3)"""
import html, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'; EN = ROOT + '/en/p/'
D = json.load(open(ROOT + '/data/olympic_basketball.json', encoding='utf8'))
SRC = 'https://en.wikipedia.org/wiki/List_of_Olympic_medalists_in_basketball'
AR = {'USA': 'الولايات المتحدة', 'CAN': 'كندا', 'MEX': 'المكسيك', 'FRA': 'فرنسا', 'BRA': 'البرازيل',
      'URS': 'الاتحاد السوفيتي', 'URU': 'أوروغواي', 'ITA': 'إيطاليا', 'ESP': 'إسبانيا', 'YUG': 'يوغوسلافيا',
      'AUS': 'أستراليا', 'CRO': 'كرواتيا', 'ARG': 'الأرجنتين', 'LTU': 'ليتوانيا', 'CHN': 'الصين',
      'BUL': 'بلغاريا', 'KOR': 'كوريا الجنوبية', 'EUN': 'الفريق الموحد', 'RUS': 'روسيا', 'JPN': 'اليابان',
      'SRB': 'صربيا', 'LAT': 'لاتفيا', 'NED': 'هولندا', 'CUB': 'كوبا', 'GER': 'ألمانيا', 'ROC': 'اللجنة الأولمبية الروسية'}
ENN = {'USA': 'United States', 'CAN': 'Canada', 'MEX': 'Mexico', 'FRA': 'France', 'BRA': 'Brazil',
      'URS': 'Soviet Union', 'URU': 'Uruguay', 'ITA': 'Italy', 'ESP': 'Spain', 'YUG': 'Yugoslavia',
      'AUS': 'Australia', 'CRO': 'Croatia', 'ARG': 'Argentina', 'LTU': 'Lithuania', 'CHN': 'China',
      'BUL': 'Bulgaria', 'KOR': 'South Korea', 'EUN': 'Unified Team', 'RUS': 'Russia', 'JPN': 'Japan',
      'SRB': 'Serbia', 'LAT': 'Latvia', 'NED': 'Netherlands', 'CUB': 'Cuba', 'GER': 'Germany', 'ROC': 'ROC'}
TD = '<td style="border:1px solid #ddd;padding:6px">%s</td>'


def table(rows, ar):
    hd = ['الدورة', 'الذهبية', 'الفضية', 'البرونزية'] if ar else ['Games', 'Gold', 'Silver', 'Bronze']
    name = AR if ar else ENN
    body = ''.join(
        '<tr>' + TD % html.escape(c) + TD % ('<b>%s</b>' % name.get(g, g)) + TD % name.get(s, s) + TD % name.get(b, b) + '</tr>'
        for y, (c, g, s, b) in sorted(rows.items()))
    return ('<div style="overflow-x:auto"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px">' % ('rtl' if ar else 'ltr') +
            '<thead><tr style="background:#1B2A41;color:#fff">' + ''.join('<th style="padding:6px">%s</th>' % h for h in hd) +
            '</tr></thead><tbody>' + body + '</tbody></table></div>')


shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body"); j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]
AR_URL = 'https://egybasketball.com/p/olympic-basketball-winners.html'
EN_URL = 'https://egybasketball.com/en/p/en-olympic-basketball-winners.html'
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Olympic basketball champions by Games",
      "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": "%s: %s" % (y, ENN.get(g, g))}
                          for k, (y, (c, g, s, b)) in enumerate(sorted(D['men5'].items()))]}

ar_body = ('<div class="nw"><h2>كرة السلة في الأولمبياد</h2>'
           '<p>كرة السلة دخلت الأولمبياد من <b>دورة برلين ١٩٣٦</b> للرجال، ومنافسة السيدات بدأت من <b>مونتريال ١٩٧٦</b>، '
           'والـ3×3 دخلت من <b>طوكيو ٢٠٢٠</b>. تحت كل الجداول: الفايزين بالميداليات الذهبية والفضية والبرونزية دورة بدورة.</p>'
           '<h2>رجال — الفايزون بالميداليات</h2>' + table(D['men5'], True) +
           '<h2>سيدات — الفايزات بالميداليات</h2>' + table(D['women'], True) +
           '<h2>3×3 رجال</h2>' + table(D['men3'], True) +
           '<h2>3×3 سيدات</h2>' + table(D['women3'], True) +
           '<p style="font-size:13px;color:#6b7280">المصدر: قائمة ويكيميديا لميداليات كرة السلة في الأولمبياد — '
           '<a href="%s" target="_blank" rel="noopener">%s</a>. كل صف منقول زي ما هو في المصدر.</p>' % (SRC, SRC) +
           '<p style="font-size:14px"><a href="basketball-olympic-champions.html">ملف كرة السلة الأولمبية</a> · '
           '<a href="basketball-champions.html">أبطال البطولات</a> · <a href="matches.html">مباريات مصر</a></p>'
           '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></div>')

en_body = ('<div class="nw"><h2>Basketball at the Olympic Games</h2>'
           '<p>Basketball has been an Olympic sport since <b>Berlin 1936</b> for men; the women\'s tournament began at '
           '<b>Montreal 1976</b>, and 3x3 joined at <b>Tokyo 2020</b>. Every Games with its gold, silver and bronze medallists is listed below.</p>'
           '<h2>Men - medallists by Games</h2>' + table(D['men5'], False) +
           '<h2>Women - medallists by Games</h2>' + table(D['women'], False) +
           '<h2>3x3 men</h2>' + table(D['men3'], False) +
           '<h2>3x3 women</h2>' + table(D['women3'], False) +
           '<p style="font-size:13px;color:#6b7280">Source: the Wikipedia list of Olympic basketball medallists - '
           '<a href="%s" target="_blank" rel="noopener">%s</a>. Every row is taken as published.</p>' % (SRC, SRC) +
           '<p style="font-size:14px"><a href="../../p/basketball-olympic-champions.html">Egyptian basketball history</a> · '
           '<a href="../../p/matches.html">Egyptian matches</a></p>'
           '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></div>')


def build(title, desc, body, canon, lang, h1):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title, quote=False), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc, quote=True), h, count=1)
    h = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>', '', h)
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', h)
    if lang == 'en':
        h = h.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'")
    h = h.replace('</head>', '<link rel="canonical" href="%s"/><link rel="alternate" hreflang="ar" href="%s"/>'
                             '<link rel="alternate" hreflang="en" href="%s"/><link rel="alternate" hreflang="x-default" href="%s"/></head>'
                  % (canon, AR_URL, EN_URL, AR_URL), 1)
    h = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + h1 + m.group(2), h, count=1, flags=re.S)
    return h + "<div class='post-body entry-content float-container'>" + body + "</div>" + tail


ar = build('فايزو كرة السلة في الأولمبياد — كل الدورات بالميداليات | Egy Basketball',
           'كل فايزي كرة السلة في الأولمبياد من ١٩٣٦ لحد ٢٠٢٤: الذهب والفضة والبرونز للرجال والسيدات و3×3، من قائمة موثقة.',
           ar_body, AR_URL, 'ar', 'كرة السلة في الأولمبياد — الفايزون بالميداليات')
en = build('Basketball Olympics winners: every Games medal table | Egy Basketball',
           'Every Olympic basketball medallist from 1936 to 2024: gold, silver and bronze for men, women and 3x3, from a published list.',
           en_body, EN_URL, 'en', 'Basketball Olympics winners by Games')
if APPLY:
    open(P + 'olympic-basketball-winners.html', 'w', encoding='utf8').write(ar)
    os.makedirs(EN, exist_ok=True)
    open(EN + 'en-olympic-basketball-winners.html', 'w', encoding='utf8').write(en)
print(('wrote' if APPLY else 'would write'), 'olympics pages: men', len(D['men5']), 'women', len(D['women']),
      '3x3', len(D['men3']), len(D['women3']))
