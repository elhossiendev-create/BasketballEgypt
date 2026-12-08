# -*- coding: utf-8 -*-
"""English versions of the Egyptian basketball legends pages.
Content is a hand-written English rendering of the Arabic profile (not machine output);
source links are carried over from the Arabic page unchanged.
Usage: legends_en_pages.py ROOT slug [slug ...]
"""
import os, re, sys, html, json

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SLUGS = sys.argv[2:]
B = 'https://egybasketball.com'
SHELL = ROOT + '/en/p/en-premier-men.html'
E = html.escape

# slug -> dict(name_en, name_ar, cat_en, facts[list], extra[list of (label,value)])
TR = {
 'sami-mansour': dict(
   name_en='Sami Mansour', name_ar='سامي إبراهيم منصور',
   cat_en='Senior (men) — 1952 Olympics and EuroBasket 1953 (FIBA)',
   facts=['Averaged 9.1 points at EuroBasket 1953.', 'Born in 1926.'],
   extra=[]),
 'george-chalhoub': dict(
   name_en='George Chalhoub', name_ar='جورج جان شلهوب',
   cat_en='Senior (men) — 1952 Olympics, 1959 World Championship and EuroBasket 1953 (FIBA)',
   facts=['Averaged 12.2 points at the 1959 World Championship, his best recorded statistical line.',
          'Lived 1931-2014.'],
   extra=[]),
 'ashraf-rabie': dict(
   name_en='Ashraf Rabie', name_ar='أشرف ربيع',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['A Smouha player and Egypt international at the 2014 World Championship. Born in 1983.',
          'Born on 16 January 1983 in Aswan, a small forward, and represented Egypt at the 2014 World Championship.'],
   extra=[]),
 'ashraf-sedky': dict(
   name_en='Ashraf Sedky', name_ar='أشرف صدقي',
   cat_en='Senior (men) — 1988 Olympics and 1990 World Championship (FIBA)',
   facts=['Played in 1988, 1990 and 1993. Born in 1968.',
          'Born on 10 March 1968 in Alexandria, 196 cm tall, and represented Egypt at the 1988 Seoul Olympics.'],
   extra=[]),
 'fahti-mohamed-kamel': dict(
   name_en='Fahti Mohamed Kamel', name_ar='فتحي محمد كامل',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 5.2 points at the 1972 Olympics. Born in 1952.',
          'Born on 24 October 1952, 194 cm tall, played for Zamalek and represented Egypt at the 1972 and 1976 Olympics.'],
   extra=[]),
 'hussain-montassir': dict(
   name_en='Hussain Montassir', name_ar='حسين منتصر',
   cat_en='Senior (men) — 1948 and 1952 Olympics (Wikipedia + FIBA archive)',
   facts=["Part of the generation that won Egypt's first continental medal. Lived 1923-1992.",
          'Played for Zamalek, represented Egypt at the 1948 and 1952 Olympics, and was a member of the Egypt squad that won EuroBasket 1949.'],
   extra=[]),
 'sherif-genedy': dict(
   name_en='Sherif Genedy', name_ar='شريف جندي',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['A Gezira player and Egypt international at the 2014 World Championship. Born in 1979.',
          'Born on 3 April 1979, 1.88 m tall, a guard.',
          'Played for Gezira from 2004 to 2014 and represented Egypt at the 2014 World Championship.'],
   extra=[]),
 'zaki-harari': dict(
   name_en='Zaki Harari (Zouzi)', name_ar='زكي حريري (زوزي)',
   cat_en='Senior (men) — 1948 and 1952 Olympics and EuroBasket 1947 (Wikipedia + FIBA)',
   facts=["Captain and playmaker of the Egypt side that won bronze at EuroBasket 1947; L'Équipe named him among the ten best players of the tournament. FIBA records him for the 1952 Olympics only. Lived 1926-1979."],
   extra=[]),
 'kamal-kamel-mohammed': dict(
   name_en='Kamal Kamel Mohammed', name_ar='كمال كامل محمد',
   cat_en='Senior (men) — 1972 Olympics (FIBA)',
   facts=['Averaged 3.1 points at the 1972 Olympics. Born in 1945.',
          'Born on 8 June 1945, 196 cm tall, played for Sporting and carried the Egyptian flag at the opening ceremony of the 1972 Munich Olympics.'],
   extra=[]),
 'robert-makzoumi': dict(
   name_en='Robert Makzoumi', name_ar='روبرت مخزومي',
   cat_en='Senior (men) — 1948 Olympics (Wikipedia + FIBA archive)',
   facts=['Played in 1948. Lived 1918-2006.',
          'Represented Egypt at the 1948 London Olympics; his name appears in the records as Makzoumi, Makzoumé and Magzoumieh, and in Arabic as «روبير مخزومة».',
          'Died on 19 May 2006 in Latakia, Syria.'],
   extra=[]),
 'abdel-meguid-amir': dict(
   name_en='Abdel Meguid Amir', name_ar='عبد المجيد أمير',
   cat_en='Senior (men) — 1984 Olympics (FIBA)',
   facts=["Averaged 7.3 points at the 1984 Olympics, the team's third-highest scorer at the tournament. Born in 1961.",
          'Scored 97 points in 13 games across the 1984 and 1988 Olympics, and played at the 1990 World Championship.'],
   extra=[]),
 'mohamed-hamdi-osman': dict(
   name_en='Mohamed Hamdi Osman', name_ar='محمد حمدي عثمان',
   cat_en='Senior (men) — 1976 Olympics (FIBA)',
   facts=['An Egypt international at the 1976 Montreal Olympics. Born in 1954.',
          'Born on 17 June 1954 in Faqous, Sharqia, 190 cm tall, played for Zamalek and represented Egypt at the 1976 Montreal Olympics.'],
   extra=[]),
 'sayed-tewfik-el-sayed': dict(
   name_en='Sayed Tewfik El-Sayed', name_ar='سيد توفيق السيد',
   cat_en='Senior (men) — 1972 Olympics (FIBA archive + Wikipedia)',
   facts=['An Egypt international at the 1972 Munich Olympics. Born in 1942.',
          'Born on 30 August 1942, 180 cm tall, played for Gezira and represented Egypt at the 1972 Munich Olympics.'],
   extra=[]),
 'mohamed-essam-khaled': dict(
   name_en='Mohamed Essam Khaled', name_ar='محمد عصام خالد',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 6.9 points at the 1972 Olympics and scored 16 points in a 1976 game. Born in 1951.',
          'Born on 11 January 1951, 190 cm tall, played for Sporting and represented Egypt at the 1972 Munich Olympics.'],
   extra=[]),
 'rami-ibrahim': dict(
   name_en='Rami Ibrahim', name_ar='رامي إبراهيم',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['An El Ittihad of Alexandria player and Egypt international at the 2014 World Championship. Born in 1988.',
          'Born on 6 February 1988 in Alexandria, 6 ft 9, a power forward.',
          'Played for Al Ahly, represented Egypt at the 2014 World Championship, and Al Ahly announced his departure.'],
   extra=[]),
 'essameldin-abou-el-nein': dict(
   name_en='Essameldin Abou El-Nein', name_ar='عصام أبو العينين',
   cat_en='Senior (men) — 1984 Olympics (FIBA)',
   facts=['An Egypt international at the 1984 Los Angeles Olympics.',
          'Born on 27 August 1954 in Port Said, 205 cm and 102 kg, played for El Ittihad of Alexandria and represented Egypt at the 1984 Los Angeles Olympics.',
          "The Arabic profile's summary line gives 1958; the documented birth date on the same page is 27 August 1954."],
   extra=[]),
 'awad-abdel-nabi': dict(
   name_en='Awad Abdel Nabi', name_ar='عوض عبد النبي عوض',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 8.1 points at the 1972 Olympics and scored 22 points in a 1976 game. Born in 1953.',
          'Born on 9 May 1953, 198 cm tall, played for Sporting and represented Egypt at the 1972 Munich and 1976 Montreal Olympics.'],
   extra=[]),
 'hany-moussa': dict(
   name_en='Hany Moussa', name_ar='هاني موسى',
   cat_en='Senior (men) — 1988 Olympics and 1994 World Championship (FIBA)',
   facts=['Averaged 9.3 points at the 1988 Olympics and 6.3 at the 1994 World Championship. Born in 1966.',
          'Born on 19 June 1966 in Cairo, 195 cm and 98 kg, a strong forward, played for Al Ahly and represented Egypt at the 1988 Seoul Olympics.'],
   extra=[]),
 'raymond-sabounghi': dict(
   name_en='Raymond Sabounghi', name_ar='ريمون صابونجي',
   cat_en='Senior (men) — 1952 Olympics and EuroBasket 1953 (FIBA)',
   facts=['Averaged 9.6 points at EuroBasket 1953. Lived 1931-2002.',
          '182 cm tall, represented Egypt at the 1952 Helsinki Olympics and won gold at the 1951 Mediterranean Games in Alexandria.',
          'Died on 20 December 2002 in Queens, New York, having emigrated from Egypt.'],
   extra=[]),
 'ahmed-khalaf': dict(
   name_en='Ahmed Khalaf (Bibo)', name_ar='أحمد خلف «بيبو»',
   cat_en='U16, U17 and U19, then senior — 2015 FIBA U16 AfroBasket, 2016 U17 World Cup (17.0 points) and 2017 U19 World Cup (FIBA)',
   facts=['Averaged 17.0 points and 14.0 rebounds at the 2016 U17 World Cup, and played four AfroBasket editions with the senior national team. Born in 1999.'],
   extra=[]),
}

LEDE = {'abdel-meguid-amir': 'Abdel Meguid Amir was one of the leading scorers for Egypt at the 1984 and 1988 Olympics.', 'mohamed-hamdi-osman': 'Mohamed Hamdi Osman played for Zamalek and for Egypt at the 1976 Montreal Olympics.', 'sayed-tewfik-el-sayed': 'Sayed Tewfik El-Sayed played for Gezira and for Egypt at the 1972 Munich Olympics.', 'mohamed-essam-khaled': 'Mohamed Essam Khaled played for Sporting and for Egypt at the 1972 Munich Olympics.', 'rami-ibrahim': 'Rami Ibrahim was an El Ittihad of Alexandria forward who played for Egypt at the 2014 World Championship.', 'essameldin-abou-el-nein': 'Essameldin Abou El-Nein played for El Ittihad of Alexandria and for Egypt at the 1984 Los Angeles Olympics.', 'awad-abdel-nabi': 'Awad Abdel Nabi played for Sporting and for Egypt at the 1972 and 1976 Olympics.', 'hany-moussa': 'Hany Moussa was an Al Ahly forward who played for Egypt at the 1988 Olympics and the 1994 World Championship.', 'raymond-sabounghi': 'Raymond Sabounghi played for Egypt at the 1952 Olympics and averaged 9.6 points at EuroBasket 1953.', 'ahmed-khalaf': 'Ahmed Khalaf, known as Bibo, averaged 17.0 points and 14.0 rebounds at the 2016 U17 World Cup.'}
LEDE_OLD = {'sami-mansour': 'Sami Mansour played for Egypt at the 1952 Helsinki Olympics and at EuroBasket 1953.', 'george-chalhoub': 'George Chalhoub represented Egypt at the 1952 Olympics, the 1959 World Championship and EuroBasket 1953.', 'ashraf-rabie': 'Ashraf Rabie was a Smouha forward who played for Egypt at the 2014 World Championship.', 'ashraf-sedky': 'Ashraf Sedky played for Egypt at the 1988 Seoul Olympics and the 1990 World Championship.', 'fahti-mohamed-kamel': 'Fahti Mohamed Kamel played for Zamalek and for Egypt at the 1972 and 1976 Olympics.', 'hussain-montassir': "Hussain Montassir was part of the Egypt generation that won the country's first continental title, at EuroBasket 1949.", 'sherif-genedy': 'Sherif Genedy was a Gezira guard who played for Egypt at the 2014 World Championship.', 'zaki-harari': 'Zaki Harari, known as Zouzi, captained Egypt to bronze at EuroBasket 1947.', 'kamal-kamel-mohammed': "Kamal Kamel Mohammed played for Sporting and carried Egypt's flag at the 1972 Munich Olympics.", 'robert-makzoumi': 'Robert Makzoumi played for Egypt at the 1948 London Olympics.'}

sh = open(SHELL, encoding='utf-8').read()
head = sh[:sh.find('<main')]
tail = sh[sh.find('</main>') + len('</main>'):]

def sources_of(ar_path):
    s = open(ar_path, encoding='utf-8').read()
    body = re.search(r"<main.*?</main>", s, re.S)
    body = body.group(0) if body else s
    m = re.search(r'<h2[^>]*>\s*المصادر\s*</h2>(.*)$', body, re.S)
    seg = m.group(1) if m else body
    out = []
    for u, t in re.findall(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', seg, re.S):
        if 'egybasketball.com' in u:
            continue
        t = html.unescape(re.sub(r'<[^>]+>', '', t)).strip() or u.split('/')[2]
        LBL = {'ويكيبيديا': 'Wikipedia', 'أولمبيديا': 'Olympedia', 'فيبا': 'FIBA', 'FIBA': 'FIBA',
               'أرشيف فيبا': 'FIBA archive', 'الاتحاد الدولي': 'FIBA', 'الأهرام': 'Al-Ahram',
               'اليوم السابع': 'Youm7', 'مصراوي': 'Masrawy', 'الوطن': 'El Watan', 'كورة بلس': 'Kora Plus',
               'يلاكورة': 'Yallakora', 'المصري اليوم': 'Al-Masry Al-Youm', 'الشروق': 'Al-Shorouk'}
        t = LBL.get(t, t)
        if [u, t] not in out:
            out.append([u, t])
    return out[:8]

def page(slug, d):
    ar_url = '%s/p/legend-%s.html' % (B, slug)
    en_slug = 'en-legend-%s.html' % slug
    url = '%s/en/p/%s' % (B, en_slug)
    name = d['name_en']
    title = '%s — Egypt basketball legend | Egy Basketball' % name
    if len(title) > 60:
        title = '%s — basketball legend | Egy Basketball' % name
    desc = '%s (%s): Egyptian basketball legend — career facts and the sources behind every line.' % (name, d['name_ar'])
    desc = desc[:155]
    hd = head
    hd = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), hd, count=1)
    hd = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + E(desc) + m.group(2), hd, count=1)
    hd = re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])', lambda m: m.group(1) + url + m.group(2), hd, count=1)
    for code, u in (('ar-EG', ar_url), ('en', url), ('x-default', ar_url)):
        tag = '<link rel="alternate" hreflang="%s" href="%s">' % (code, u)
        pat = r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % re.escape(code)
        hd = re.sub(pat, tag, hd, count=1) if re.search(pat, hd) else hd.replace('</head>', tag + '\n</head>', 1)
    for prop in ('og:title', 'twitter:title'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop), lambda m: m.group(1) + E(title) + m.group(2), hd)
    for prop in ('og:description', 'twitter:description'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop), lambda m: m.group(1) + E(desc) + m.group(2), hd)
    hd = re.sub(r'(<meta[^>]*property=["\']og:url["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + url + m.group(2), hd)
    hd = re.sub(r'(<meta[^>]*property=["\']og:locale["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + 'en_US' + m.group(2), hd)
    hd = re.sub(r"<style>\.post-title\{[^}]*\}</style>\n?", "", hd)
    hd = hd.replace('</head>', "<style>.post-title{display:block!important;float:none!important;clear:both!important;width:100%!important;font-size:1.45em;margin:0 0 14px;font-weight:700;line-height:1.5}</style>\n</head>", 1)

    rows = [('Name (English)', name), ('Name (Arabic)', d['name_ar']), ('Category and evidence', d['cat_en'])]
    tbl = "<table class='sup'><thead><tr><th>Item</th><th>Detail</th></tr></thead><tbody>" + ''.join(
        "<tr><td>%s</td><td>%s</td></tr>" % (E(k), E(v)) for k, v in rows) + "</tbody></table>"
    facts = ''.join('<li>%s</li>' % E(f) for f in d['facts'])
    srcs = sources_of(os.path.join(ROOT, 'p', 'legend-%s.html' % slug))
    src_html = ''.join("<li><a href='%s' rel='noopener nofollow'>%s</a></li>" % (E(u), E(t)) for u, t in srcs) or '<li>No external sources recorded on the Arabic page.</li>'
    body = ("<main class='centered-bottom' id='main' role='main' tabindex='-1'>"
            "<h1 class='post-title entry-title'>%s</h1>"
            "<div class='post-body entry-content float-container'><div class='nw'>" % E(name)
            + "<p>%s</p>" % E((LEDE_OLD | LEDE).get(slug, '%s is recorded in the Egy Basketball archive of Egyptian basketball legends.' % name))
            + "<h2>Player card</h2>" + tbl
            + "<h2>Key facts</h2><ul>%s</ul>" % facts
            + "<h2>Sources</h2><ul>%s</ul>" % src_html
            + "<p class='src'><a href='%s'>النسخة العربية</a> · Arabic version of this page · <a href='https://egybasketball.com/p/legends.html'>All Egyptian basketball legends</a></p>" % ar_url
            + "</div></div></main>")
    open(os.path.join(ROOT, 'en/p', en_slug), 'w', encoding='utf-8').write(hd + body + tail)
    return en_slug

made = []
for slug in (SLUGS or list(TR)):
    if slug not in TR:
        print('NO TRANSLATION', slug); continue
    if not os.path.exists(os.path.join(ROOT, 'p', 'legend-%s.html' % slug)):
        print('NO AR PAGE', slug); continue
    made.append(page(slug, TR[slug]))
print('written', len(made))
for m in made: print(m)
