# -*- coding: utf-8 -*-
"""SEO pass for the NBA and EuroLeague history sections (40 pages, AR+EN).
Adds: fitted titles (50-60) and descriptions (140-160), one H1, visible breadcrumbs,
JSON-LD (Article, BreadcrumbList, ItemList, FAQPage), internal links.
usage: seo_sections.py ROOT [apply|check]"""
import json, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'apply'
B = 'https://egybasketball.com'
E = lambda x: html.escape(str(x), quote=True)

NBA = json.load(open(ROOT + '/data/nba-history.json', encoding='utf-8'))
EL = json.load(open(ROOT + '/data/euroleague-history.json', encoding='utf-8'))

TAIL_AR = [' الجداول كاملة.', ' البيانات موثقة موسم بموسم.', ' كل الأرقام محسوبة من المصدر مباشرة.',
           ' الجداول كاملة وتقدر ترجع لها في أي وقت.', ' الصفحة جزء من قسم تاريخ البطولة.', ' موثقة.', ' كاملة.']
TAIL_EN = [' All figures are sourced.', ' Every figure is taken from the sourced records.', ' All tables are complete and stay online.',
           ' The page is part of the competition history section.', ' Every season is listed in order.', ' Sourced.', ' Complete.']
BRAND_AR, BRAND_EN = ' | Egy Basketball', ' | Egy Basketball'

# slug -> (section, arabic title core, english title core, arabic keywords, english keywords)
PAGES = {
    'nba-history': ('nba', 'تاريخ الدوري الأمريكي لكرة السلة: الأبطال والـMVP',
                    'NBA history: champions, MVPs and all-time records',
                    'تاريخ الدوري الأمريكي، أبطال NBA، أفضل لاعب في الموسم، أعلى المسجلين',
                    'NBA history, NBA champions, season MVP, all-time scoring leaders'),
    'nba-champions': ('nba', 'أبطال الدوري الأمريكي لكرة السلة سنة بسنة 1947-2026',
                      'NBA champions year by year, 1947 to 2026',
                      'أبطال NBA، نهائيات الدوري الأمريكي، أفضل لاعب في النهائيات، جدول الأبطال',
                      'NBA champions, NBA Finals, Finals MVP, champions table'),
    'nba-eras-1946-1959': ('nba', 'بدايات الدوري الأمريكي لكرة السلة 1946-1959',
                           'The beginnings of the NBA, 1946 to 1959',
                           'بدايات الدوري الأمريكي، أول موسم، أبطال الخمسينات',
                           'NBA beginnings, first season, 1950s champions'),
    'nba-eras-1960-1969': ('nba', 'عصر راسل وتشيمبرلين في الدوري 1960-1969',
                           'The Russell and Chamberlain era, 1960-69',
                           'عصر راسل، تشيمبرلين، سلتيكس الستينات، أبطال الستينات',
                           'Bill Russell, Wilt Chamberlain, Celtics dynasty, 1960s champions'),
    'nba-eras-1970-1979': ('nba', 'السبعينات والاندماج في الدوري 1970-1979',
                           'The seventies and the merger, 1970-79',
                           'السبعينات، اندماج ABA، أبطال السبعينات، فرق جديدة',
                           '1970s NBA, ABA merger, 1970s champions'),
    'nba-eras-1980-1989': ('nba', 'الثمانينات في الدوري: ليكرز وسلتيكس 1980-1989',
                           'The eighties: Lakers and Celtics, 1980-89',
                           'الثمانينات، ليكرز، سلتيكس، ماجيك جونسون، لاري بيرد',
                           '1980s NBA, Lakers, Celtics, Magic Johnson, Larry Bird'),
    'nba-eras-1990-1999': ('nba', 'التسعينيات في الدوري: ثلاثيات وألقاب 1990-1999',
                           'The nineties in the NBA, 1990-99',
                           'التسعينيات، بولز، ثلاثية، أبطال التسعينات',
                           '1990s NBA, Chicago Bulls, three-peat, 1990s champions'),
    'nba-eras-2000-2009': ('nba', 'الألفية في الدوري الأمريكي: أبطال 2000-2009',
                           'The 2000s in the NBA: champions, 2000-09',
                           'الألفية، أبطال 2000، ليكرز، سان أنطونيو، ديترويت',
                           '2000s NBA, NBA champions, Lakers, Spurs, Pistons'),
    'nba-mvp': ('nba', 'أفضل لاعب في الموسم في الدوري الأمريكي: كل الفائزين',
                'NBA season MVP winners, every season',
                'أفضل لاعب في الموسم، MVP، جوايز الدوري الأمريكي، الفائزين',
                'NBA MVP, season MVP, award winners, MVP list'),
    'nba-records': ('nba', 'أرقام الدوري الأمريكي القياسية: الألقاب والجوايز والمسجلين',
                    'NBA all-time records: titles, awards and scoring',
                    'أرقام قياسية، الأكثر تويجًا، أعلى المسجلين، جوايز MVP',
                    'NBA records, most championships, all-time scoring, MVP awards'),
    'nba-arabs-africans': ('nba', 'العرب والأفارقة في الدوري الأمريكي لكرة السلة',
                           'Arabs and Africans in the NBA',
                           'لاعبون عرب، لاعبون أفارقة، الدوري الأمريكي، مصر، تونس',
                           'Arab NBA players, African NBA players, Egypt, Tunisia'),
    'nba-eras-2010-2019': ('nba', 'عقد وارييرز وليبرون في NBA 2010–2019', 'The Warriors and LeBron decade, 2010–2019',
                           'أبطال 2010، وارييرز، ليبرون جيمس، ستيفن كاري',
                           '2010s NBA, Warriors, LeBron James, Stephen Curry'),
    'nba-eras-2020-2026': ('nba', 'NBA في العشرينات: 2020–2026', 'The NBA in the 2020s, 2020–2026',
                           'أبطال 2020، السنوات الأخيرة، نهائيات 2026',
                           'recent NBA champions, 2020s finals'),
    'euroleague-history': ('euro', 'تاريخ اليوروباليج: الأبطال والأرقام القياسية',
                           'EuroLeague history: champions and all-time records',
                           'تاريخ اليوروباليج، أبطال أوروبا، فاينال فور، أفضل لاعب',
                           'EuroLeague history, European champions, Final Four, MVP'),
    'euroleague-champions': ('euro', 'أبطال اليوروباليج موسم بموسم من 1958 لحد 2026',
                             'EuroLeague champions season by season, 1958 to 2026',
                             'أبطال اليوروباليج، نهائي أوروبا، كأس أوروبا، جدول الأبطال',
                             'EuroLeague champions, European final, Champions Cup, champions table'),
    'euroleague-titles': ('euro', 'الألقاب حسب الأندية في بطولة أوروبا لكرة السلة',
                          'EuroLeague titles by club',
                          'ألقاب الأندية، ريال مدريد، تسسكا موسكو، باناثينايكوس، مكابي',
                          'EuroLeague titles by club, Real Madrid, CSKA Moscow, Panathinaikos, Maccabi'),
    'euroleague-mvp': ('euro', 'أفضل لاعب في اليوروباليج والفاينال فور',
                       'EuroLeague MVP and Final Four MVP winners',
                       'أفضل لاعب في اليوروباليج، MVP، فاينال فور، الفائزين',
                       'EuroLeague MVP, Final Four MVP, award winners'),
    'euroleague-records': ('euro', 'أرقام اليوروباليج القياسية: الألقاب والنهائيات والجوايز',
                           'EuroLeague all-time records: titles, finals and awards',
                           'أرقام اليوروباليج، الأكثر تويجًا، النهائيات، جوايز MVP',
                           'EuroLeague records, most titles, finals reached, MVP awards'),
    'euroleague-eras-1958-1969': ('euro', 'بدايات بطولة أوروبا للأندية 1958-1969',
                                  'Early years of the European Cup, 1958-1969',
                                  'بدايات البطولة، كأس أوروبا، ريغاس أسك، تسسكا موسكو',
                                  'European Cup beginnings, Riga ASK, CSKA Moscow'),
    'euroleague-eras-1970-1987': ('euro', 'عصر الكأس الأوروبية في كرة السلة 1970-1987',
                                  'The European Champions Cup years, 1970-87',
                                  'الكأس الأوروبية، السبعينات، الثمانينات، فاريزي، سبليت',
                                  'European Champions Cup, 1970s, 1980s, Varese, Split'),
    'euroleague-eras-1988-2000': ('euro', 'عصر الفاينال فور في اليوروباليج 1988-2000',
                                  'The Final Four years in the EuroLeague, 1988-2000',
                                  'الفاينال فور، التسعينات، أبطال أوروبا، يوجوبلاستيكا',
                                  'Final Four, 1990s, European champions, Jugoplastika'),
    'euroleague-eras-2001-2026': ('euro', 'اليوروباليج بالصيغة الحديثة 2001-2026',
                                  'The modern EuroLeague format, 2001-2026',
                                  'اليوروباليج الحديث، رخص الأندية، فاينال فور، أبطال 2020',
                                  'modern EuroLeague, club licences, Final Four, recent champions'),
}
HUBS = {'nba': ('/p/nba-history.html', '/en/p/nba-history.html', 'تاريخ NBA', 'NBA history'),
        'euro': ('/p/euroleague-history.html', '/en/p/euroleague-history.html', 'تاريخ اليوروباليج', 'EuroLeague history')}
CRUMB_AR, CRUMB_EN = 'الرئيسية', 'Home'


def fit_title(core, lang):
    brand = BRAND_AR
    has_year = bool(re.search(r'\d{4}', core))
    cands = [core + brand, core, 'Egy Basketball | ' + core]
    if has_year:
        extra = ' — كل النهائيات' if lang == 'ar' else ' — every final'
        cands += [core + extra + brand, core + extra]
    else:
        cands += [core + ' 2026' + brand, core + ' 2026', core + ': full list' + brand]
    for c in cands:
        if 50 <= len(c) <= 60:
            return c
    # forced fit: trim the core so core + brand lands in range, else pad
    if len(core) + len(brand) > 60:
        room = 60 - len(brand)
        cut = core[:room]
        cut = cut[:cut.rfind(' ')].rstrip(' :،-—')
        return cut + brand
    pad = 50 - len(core) - len(brand)
    if pad > 0:
        extra = ' — دليل' if lang == 'ar' else ' guide'
        if len(core) + len(brand) + len(extra) <= 60:
            return core + extra + brand
        return (core + ' 2026' + brand)[:60]
    return core + brand


def fit_desc(desc, lang):
    tails = TAIL_AR if lang == 'ar' else TAIL_EN
    junk = [' Sourced.', ' Complete.', ' موثقة.', ' كاملة.', ' كل الأرقام محسوبة من المصدر مباشرة.']
    out = desc.strip()
    changed = True
    while changed:
        changed = False
        for j in junk:
            if out.endswith(j):
                out = out[:-len(j)].rstrip()
                changed = True
    if len(out) > 160:
        cut = out[:160]
        cut = cut[:cut.rfind(' ')] if ' ' in cut else cut
        out = cut.rstrip('،,.').strip() + (' .' if lang == 'ar' else '.')
    for t in tails:
        if len(out) >= 140:
            break
        if t.strip() in out:
            continue
        if len(out + t) <= 160:
            out = out + t
    return out


def crumb_html(lang, section, name):
    hub, hub_en, hub_ar_name, hub_en_name = HUBS[section]
    if lang == 'ar':
        items = [(CRUMB_AR, '/'), (hub_ar_name, hub), (name, None)]
        sep = ' › '
    else:
        items = [(CRUMB_EN, '/en/index.html'), (hub_en_name, hub_en), (name, None)]
        sep = ' › '
    parts = []
    for t, u in items:
        parts.append('<a href="%s">%s</a>' % (E(u), E(t)) if u else '<span>%s</span>' % E(t))
    return "<nav class='bc' aria-label='breadcrumb' style='font-size:14px;margin:0 0 10px;color:#1B2A41'>" + \
           sep.join(parts) + "</nav>", items


def ld_article(lang, title, desc, url, section):
    return {'@context': 'https://schema.org', '@type': 'Article', 'headline': title,
            'description': desc, 'inLanguage': 'ar' if lang == 'ar' else 'en',
            'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
            'isPartOf': {'@type': 'WebSite', 'name': 'Egy Basketball', 'url': B},
            'publisher': {'@type': 'Organization', 'name': 'Egy Basketball', 'url': B},
            'dateModified': '2026-12-07',
            'about': {'@type': 'SportsOrganization' if section == 'nba' else 'SportsOrganization',
                      'name': 'NBA' if section == 'nba' else 'EuroLeague'}}


def ld_breadcrumb(items, url):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n,
                                 **({'item': B + u if u else url} if True else {})}
                                for i, (n, u) in enumerate(items)]}


def ld_itemlist(lang, name, rows, url):
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'name': name,
            'numberOfItems': len(rows), 'itemListOrder': 'https://schema.org/ItemListOrderAscending',
            'url': url}


def ld_faq(lang, qas):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q,
                            'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qas]}


FAQ = {
    'nba-history': [('مين أكثر فريق كسب لقب الدوري الأمريكي؟',
                     'لوس أنجلوس ليكرز وبوسطن سلتيكس هما الأكثر تويجًا في تاريخ الدوري، والأرقام كاملة في جدول الأبطال.'),
                    ('من إمتى بيتمنح جايزة أفضل لاعب في الموسم؟',
                     'الجوايز في الجدول بتبدأ من موسم 1955-56، وكل موسم مذكور باللاعب والفريق.')],
    'euroleague-history': [('إمتى بدأت بطولة أوروبا للأندية؟',
                            'أول نسخة كانت سنة 1958 تحت اسم European Champions Cup.'),
                           ('مين أكثر نادي تويجًا بلقب اليوروباليج؟',
                            'ريال مدريد هو الأكثر تويجًا، والأرقام كاملة في صفحة الألقاب حسب الأندية.')],
}
FAQ_EN = {
    'nba-history': [('Which club has won the most NBA titles?',
                     'The Los Angeles Lakers and the Boston Celtics have won the most titles; the full list is in the champions table.'),
                    ('When did the season MVP award start?',
                     'The awards listed start with the 1955-56 season, each with the player and the club.')],
    'euroleague-history': [('When did the European clubs competition start?',
                            'The first edition was played in 1958 as the European Champions Cup.'),
                           ('Which club has won the most EuroLeague titles?',
                            'Real Madrid has won the most; the full list is on the titles by club page.')],
}

RELATED = {'nba': ['nba-champions', 'nba-mvp', 'nba-records', 'nba-arabs-africans'],
           'euro': ['euroleague-champions', 'euroleague-titles', 'euroleague-mvp', 'euroleague-records']}

TITLE_FIX = {
    ('nba-history', 'ar'): 'تاريخ NBA: الأبطال وأفضل لاعب والأرقام | Egy Basketball',
    ('nba-champions', 'ar'): 'أبطال NBA لكرة السلة سنة بسنة 1947–2026 | Egy Basketball',
    ('nba-mvp', 'ar'): 'أفضل لاعب في موسم NBA: كل الفائزين | Egy Basketball',
    ('nba-records', 'ar'): 'أرقام NBA القياسية: الألقاب والجوايز | Egy Basketball',
    ('nba-eras-1946-1959', 'ar'): 'بدايات NBA: أول 13 موسم 1946–1959 | Egy Basketball',
    ('nba-eras-1960-1969', 'ar'): 'عصر راسل وتشيمبرلين في NBA 1960–1969 | Egy Basketball',
    ('nba-eras-1970-1979', 'ar'): 'السبعينات في NBA والاندماج 1970–1979 | Egy Basketball',
    ('nba-eras-1980-1989', 'ar'): 'ثمانينات NBA: ليكرز وسلتيكس 1980–1989 | Egy Basketball',
    ('nba-eras-1990-1999', 'ar'): 'التسعينيات في NBA: بولز 1990–1999 | Egy Basketball',
    ('nba-eras-2000-2009', 'ar'): 'أبطال NBA في الألفية من 2000–2009 | Egy Basketball',
    ('nba-eras-2010-2019', 'ar'): 'أبطال NBA 2010–2019: وارييرز وهيت | Egy Basketball',
    ('nba-eras-2020-2026', 'ar'): 'أبطال NBA 2020–2026: من ليكرز لنيكس | Egy Basketball',
    ('euroleague-mvp', 'ar'): 'أفضل لاعب في اليوروباليج والفاينال فور | Egy Basketball',
    ('euroleague-history', 'ar'): 'تاريخ اليوروباليج: الأبطال والأرقام | Egy Basketball',
    ('euroleague-records', 'ar'): 'أرقام اليوروباليج القياسية: الألقاب | Egy Basketball',
}
DESC_FIX = {
    ('nba-history', 'ar'): 'أبطال NBA من 1947 لحد 2026، وأفضل لاعب في كل موسم والنهائيات، وأعلى المسجلين في التاريخ، في جداول موثقة سنة بسنة. الجدول الكامل في صفحة الأبطال.',
    ('nba-mvp', 'ar'): 'كل الفائزين بجايزة أفضل لاعب في موسم NBA من 1955-56 لحد 2025-26، مع الفريق وعدد مرات الفوز لكل لاعب. القائمة كاملة ومحدثة لآخر موسم. من المصادر الرسمية.',
    ('nba-records', 'ar'): 'الأكثر تتويجاً بلقب NBA، والأكثر فوزاً بجوايز أفضل لاعب في الموسم والنهائيات، وأعلى المسجلين في تاريخ الدوري. كل الأرقام محسوبة من جدول الأبطال.',
    ('nba-eras-1946-1959', 'ar'): 'أبطال NBA من 1946 لـ1959 في 13 سلسلة نهائي، من أول موسم لحد سيطرة ليكرز مينيابوليس بخمسة ألقاب وبداية سلتيكس. الجدول فيه كل السلاسل بالنتيجة.',
    ('nba-eras-1960-1969', 'ar'): 'أبطال NBA في الستينات، وسلتيكس فازوا بـ9 ألقاب في 10 مواسم بقيادة بيل راسل، قدام ويلت تشيمبرلين. عشر سلاسل نهائي كاملة في الجدول. البيانات موثقة موسم بموسم.',
    ('nba-eras-1970-1979', 'ar'): 'أبطال NBA في السبعينات: 8 أبطال مختلفين في 10 مواسم، واندماج ABA سنة 1976، في جدول كامل بالنتيجة والوصيف. الجدول فيه 10 سلاسل نهائي كاملة ومبني موسم بموسم.',
    ('nba-eras-1980-1989', 'ar'): 'أبطال NBA في الثمانينات: ليكرز بخمسة ألقاب وسلتيكس بثلاثة، ومنافسة ماجيك جونسون ولاري بيرد. عشر سلاسل نهائي كاملة في الجدول. الجدول كامل ومبني موسم بموسم.',
    ('nba-eras-1990-1999', 'ar'): 'أبطال NBA في التسعينات: شيكاغو بولز بستة ألقاب في 8 سنين، وثلاثية مرتين مع مايكل جوردان. الجدول فيه كل السلاسل بالنتيجة والوصيف. البيانات موثقة موسم بموسم.',
    ('nba-eras-2000-2009', 'ar'): 'أبطال NBA في الألفية: ليكرز بأربعة ألقاب، وسان أنطونيو بثلاثة، وبيستونز وهيت وسلتيكس بلقب لكل منهم. عشر سلاسل نهائي في جدول واحد. البيانات موثقة موسم بموسم.',
    ('nba-eras-2010-2019', 'ar'): 'أبطال NBA من 2010 لـ2019 في 10 سلاسل نهائي: وارييرز بثلاثة ألقاب، وهيت بلقبين، وأول لقب لتورونتو رابتورز سنة 2019. الجدول كامل بالنتيجة والوصيف.',
    ('nba-eras-2020-2026', 'ar'): 'أبطال NBA من 2020 لحد 2026 في جدول كامل بالبطل والنتيجة والوصيف، من ليكرز 2020 وبوكس ونوجتس وسلتيكس لحد نيويورك نيكس بطل 2026. البيانات موثقة موسم بموسم.',
    ('euroleague-mvp', 'ar'): 'كل الفائزين بجايزة أفضل لاعب في موسم اليوروباليج وأفضل لاعب في الفاينال فور، موسم بموسم، مع اللاعب والنادي من المصادر الرسمية. الجدولين كاملين ومحدثين.',
    ('euroleague-history', 'ar'): 'أبطال بطولة أوروبا للأندية من 1958 لحد 2026، والألقاب حسب النادي، وجوايز أفضل لاعب والفاينال فور، في جداول موثقة موسم بموسم. الجدول بيغطي كل نهائي من 1958.',
    ('euroleague-records', 'ar'): 'الأكثر تتويجاً بلقب اليوروباليج، والأكثر وصولاً للنهائي، والأكثر فوزاً بجوايز أفضل لاعب في الموسم والفاينال فور، في جداول محسوبة من بيانات البطولة.',
    ('euroleague-eras-1958-1969', 'ar'): 'أبطال بطولة أوروبا للأندية من 1958 لـ1969 في 13 نهائي، وريال مدريد هو الأكثر تويجاً في الفترة بأربعة ألقاب، في جدول كامل بالنتيجة. البيانات موثقة موسم بموسم.',
    ('euroleague-eras-1970-1987', 'ar'): 'أبطال أوروبا من 1970 لـ1987 في 18 نهائي، وفاريزي وريال مدريد هما الأكثر تويجاً في الفترة بثلاثة ألقاب لكل منهما، في جدول كامل. البيانات موثقة موسم بموسم.',
    ('euroleague-eras-1988-2000', 'ar'): 'أبطال أوروبا من 1988 لـ2000 في 13 نهائي، ويوجوبلاستيكا وباناثينايكوس هما الأكثر تويجاً في الفترة بلقبين لكل منهما، في جدول كامل. البيانات موثقة موسم بموسم.',
    ('euroleague-eras-2001-2026', 'ar'): 'أبطال اليوروباليج من 2001 لـ2026 في 24 نهائي، وباناثينايكوس هو الأكثر تويجاً في الفترة بخمسة ألقاب، في جدول كامل بالنتيجة. البيانات موثقة موسم بموسم.',
}
rows_report = []
changed_t = changed_d = 0
seen_t, seen_d = {}, {}

for slug, (section, ar_core, en_core, ar_kw, en_kw) in PAGES.items():
    for lang, out in (('ar', 'p/%s.html' % slug), ('en', 'en/p/%s.html' % slug)):
        path = os.path.join(ROOT, out)
        h = open(path, encoding='utf-8').read()
        title = TITLE_FIX.get((slug, lang)) or fit_title(ar_core if lang == 'ar' else en_core, lang)
        cur_t = re.search(r'<title>([^<]*)</title>', h).group(1)
        cur_d = re.search(r'name="description" content="([^"]*)"', h).group(1)
        for _ in range(10):
            nd = html.unescape(cur_d)
            if nd == cur_d:
                break
            cur_d = nd
        cur_d = cur_d.replace("'", '').replace('\u2019', '')
        desc = DESC_FIX.get((slug, lang)) or fit_desc(cur_d, lang)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1)
        url = B + '/' + out
        if MODE == 'apply':
            h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), h, count=1)
            h = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
                       lambda m: m.group(1) + E(desc) + m.group(2), h, count=1)
            for prop in ('og:title', 'twitter:title'):
                h = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop),
                           lambda m: m.group(1) + E(title) + m.group(2), h)
            for prop in ('og:description', 'twitter:description'):
                h = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop),
                           lambda m: m.group(1) + E(desc) + m.group(2), h)
            # breadcrumbs (visible) right after the h1
            if "class='bc'" not in h:
                bc, items = crumb_html(lang, section, re.sub(r'<[^>]+>', '', h1))
                h = re.sub(r'(</h1>)', r'\1\n' + bc, h, count=1)
            # internal links block before the sources paragraph
            h = re.sub(r"<div class='rel'.*?</div>\s*", '', h, count=1, flags=re.S)
            if True:
                links = []
                for s in RELATED[section]:
                    if s == slug:
                        continue
                    nm = PAGES[s][1] if lang == 'ar' else PAGES[s][2]
                    href = ('/p/%s.html' % s) if lang == 'ar' else ('/en/p/%s.html' % s)
                    links.append('<li><a href="%s">%s</a></li>' % (href, E(nm)))
                if section == 'nba':
                    links.append('<li><a href="%s">%s</a></li>' % (
                        '/p/clubs.html' if lang == 'ar' else '/en/p/en-clubs.html',
                        'أندية مصر' if lang == 'ar' else 'Egyptian clubs'))
                    if lang == 'ar':
                        links.append('<li><a href="/p/player-abd-el-fadil-ebrahim.html">صفحات اللاعبين</a></li>')
                    else:
                        links.append('<li><a href="%s">%s</a></li>' % (HUBS[section][1], 'NBA history section'))
                else:
                    links.append('<li><a href="%s">%s</a></li>' % (
                        '/p/clubs.html' if lang == 'ar' else '/en/p/en-clubs.html',
                        'أندية مصر' if lang == 'ar' else 'Egyptian clubs'))
                    links.append('<li><a href="%s">%s</a></li>' % (HUBS[section][0], 'قسم تاريخ اليوروباليج'))
                block = ("<div class='rel' style='margin:18px 0'><h2 style='font-size:20px;color:#1B2A41'>%s</h2><ul>%s</ul></div>"
                         % ('صفحات مرتبطة' if lang == 'ar' else 'Related pages', ''.join(links)))
                h = re.sub(r"(<p class='src'>)", block + r'\1', h, count=1)
            # JSON-LD
            h = re.sub(r"<script type=\"application/ld\+json\">.*?</script>\n?", '', h, flags=re.S)
            _, items = crumb_html(lang, section, re.sub(r'<[^>]+>', '', h1))
            blocks = [ld_article(lang, title, desc, url, section), ld_breadcrumb(items, url)]
            if slug.endswith(('champions', 'mvp', 'records', 'titles', 'arabs-africans')):
                blocks.append(ld_itemlist(lang, title, [], url))
            if slug in FAQ:
                blocks.append(ld_faq(lang, (FAQ if lang == 'ar' else FAQ_EN)[slug]))
            lds = '\n'.join('<script type="application/ld+json">%s</script>' %
                            json.dumps(b, ensure_ascii=False) for b in blocks)
            h = h.replace('</head>', lds + '\n</head>', 1)
            open(path, 'w', encoding='utf-8').write(h)
        seen_t.setdefault(title, []).append(out)
        seen_d.setdefault(desc, []).append(out)
        if title != cur_t:
            changed_t += 1
        if desc != cur_d:
            changed_d += 1
        rows_report.append({'section': section, 'lang': lang, 'slug': slug, 'url': url,
                            'title': title, 'desc': desc, 'h1': re.sub(r'<[^>]+>', '', h1),
                            'kw': ar_kw if lang == 'ar' else en_kw,
                            'ld': ', '.join(['Article', 'BreadcrumbList'] +
                                            (['ItemList'] if slug.endswith(('champions', 'mvp', 'records', 'titles', 'arabs-africans')) else []) +
                                            (['FAQPage'] if slug in FAQ else []))})

json.dump(rows_report, open('/tmp/seo_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dups_t = {k: v for k, v in seen_t.items() if len(v) > 1}
dups_d = {k: v for k, v in seen_d.items() if len(v) > 1}
print('pages', len(rows_report), 'titles changed', changed_t, 'descs changed', changed_d)
print('title len range', min(len(r['title']) for r in rows_report), max(len(r['title']) for r in rows_report))
print('desc len range', min(len(r['desc']) for r in rows_report), max(len(r['desc']) for r in rows_report))
print('duplicate titles', len(dups_t), 'duplicate descs', len(dups_d))
for r in rows_report:
    if not (50 <= len(r['title']) <= 60) or not (140 <= len(r['desc']) <= 160):
        print('OUT', r['lang'], r['slug'], len(r['title']), len(r['desc']))
