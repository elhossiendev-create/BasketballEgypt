# -*- coding: utf-8 -*-
"""3x3 Alexandria zone finals qualifiers page (AR + EN).
Source: Alexandria zone Facebook posters (14 Dec 2026). Rankings only, no match results.
Usage: threex3_alex_finals_2026.py ROOT [--apply]"""
import os, re, sys, html, json
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
E = html.escape
TODAY_AR = '14 ديسمبر 2026'
SLUG = 'threex3-alex-finals-2026'
EN_SLUG = 'en-' + SLUG
URL = 'https://egybasketball.com/p/%s.html' % SLUG
EN_URL = 'https://egybasketball.com/en/p/%s.html' % EN_SLUG
TITLE = 'بطولة ٣×٣ منطقة إسكندرية للأندية 2026/2027: الفرق المتأهلة للمرحلة النهائية | Egy Basketball'
DESC = 'الفرق المتأهلة للمرحلة النهائية في بطولة ٣×٣ منطقة إسكندرية للأندية 2026/2027: تحت ١٨ وتحت ١٦ ناشئين، تحت ١٦ ناشئات، وتحت ١٤ ناشئين بترتيبها الرسمي.'
CATS = [
    ('تحت ١٨ ناشئين', 'U18 Men', ['سبورتنج','الأوليمبي 3','سان مارك 1','الجيد 1','م ش الحرمين','الجيش','أصحاب الجياد 2','الترام','سان مارك 2','الجياد الرياضي','اليخت 1','الصيد 2','اليخت ب','الأوليمبي 1','المنتصر','أصحاب الجياد 1']),
    ('تحت ١٦ ناشئين', 'U16 Men', ['النوبي العام','أصحاب الجياد أ','المنتصر','الترام','الأوليمبي ب','سموحة','وادي دجلة','أصحاب الجياد ب','المسيحية','سان مارك أ','م ش الحرمين','الجيش','سبورتنج','الجيد 1','نجوم النوبي','المسلمين']),
    ('تحت ١٦ ناشئات', 'U16 Women', ['سموحة','الأوليمبي','الاتحاد السكندري','سبورتنج أ','سبورتنج ب','وادي دجلة','أصحاب الجياد','ريام (ب)','الترام','الجيش 1','الجياد الرياضي','المنتصر','ريام (أ)','م ش سموحة','أصحاب الجياد ب','الشالاتات']),
    ('تحت ١٤ ناشئين', 'U14 Boys', ['سموحة','المنتصر','أصحاب الجياد أ','النوبي العام ب','النوبي العام ج','أصحاب الجياد (ب)','وادي دجلة','سان مارك','الأوليمبي 2','نجوم النصر','الترام']),
]
TD = '<td style="border:1px solid #bbb;padding:6px">%s</td>'
TH = '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">%s</th>'

def table_ar(teams):
    h = ['<table style="border-collapse:collapse;width:100%;max-width:520px;font-size:15px"><thead><tr>'
         + TH % 'الترتيب' + TH % 'الفريق' + '</tr></thead><tbody>']
    for i, t in enumerate(teams, 1):
        h.append('<tr>' + TD % i + TD % E(t) + '</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def body_ar():
    h = ['<h1>بطولة ٣×٣ منطقة إسكندرية للأندية 2026/2027 — الفرق المتأهلة للمرحلة النهائية</h1>',
         '<p>منطقة إسكندرية لكرة السلة أعلنت الفرق المتأهلة للمرحلة النهائية في بطولة ٣×٣ للأندية موسم ٢٠٢٦/٢٠٢٧، في أربع فئات: تحت ١٨ ناشئين، تحت ١٦ ناشئين، تحت ١٦ ناشئات، وتحت ١٤ ناشئين. الجداول دي بترتيب التأهل الرسمي زي ما نزل في بوسترات المنطقة.</p>',
         '<p style="font-size:15px"><a href="z-alexandria.html">منطقة إسكندرية: كل البطولات</a> · <a href="3x3.html">كرة السلة ٣×٣</a> · <a href="tournaments.html">كل البطولات</a></p>']
    for ar, en, teams in CATS:
        h.append('<h2>%s — %d فريق متأهل</h2>' % (E(ar), len(teams)))
        h.append(table_ar(teams))
    h.append('<p style="font-size:14px;color:#444">الترتيب هنا هو ترتيب التأهل للمرحلة النهائية زي ما أعلنته المنطقة، مش نتايج مباريات ولا جدول ترتيب مجموعة.</p>')
    h.append('<p style="font-size:14px;color:#444">المصدر: بوسترات منطقة إسكندرية لكرة السلة على فيسبوك (Federation Al Alexandria Zone)، برعاية LORD وQueen — ١٤ ديسمبر ٢٠٢٦.</p>')
    h.append('<p class="dt">آخر تحديث: %s</p>' % TODAY_AR)
    return ''.join(h)

def body_en():
    h = ['<h1>Alexandria Zone 3x3 Club Championship 2026/2027 — Final Stage Qualifiers</h1>',
         '<p>The Alexandria Zone of the Egyptian Basketball Federation announced the teams that qualified for the final stage of the 2026/2027 3x3 club championship in four categories: U18 men, U16 men, U16 women and U14 boys. The tables below keep the official qualifying order published by the zone.</p>',
         '<p style="font-size:15px"><a href="en-z-alexandria.html">Alexandria Zone: all competitions</a> · <a href="en-tournaments.html">All competitions</a></p>']
    for ar, en, teams in CATS:
        h.append('<h2>%s — %d qualified teams</h2>' % (E(en), len(teams)))
        h.append(table_ar(teams))
    h.append('<p style="font-size:14px;color:#444">The order is the qualifying order announced by the zone, not match results or a group standings table.</p>')
    h.append('<p style="font-size:14px;color:#444">Source: Alexandria Zone (Federation Al Alexandria Zone) Facebook posters, sponsored by LORD and Queen — 14 December 2026.</p>')
    h.append('<p class="dt">Last updated: 14 December 2026</p>')
    return ''.join(h)

def write(shell_path, out_path, slug, body, title, desc, url, alt_ar, alt_en):
    s = open(shell_path, encoding='utf8').read()
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    for pat in [r'(property="og:title" content=")[^"]*(")', r'(name="twitter:title" content=")[^"]*(")']:
        s = re.sub(pat, lambda m: m.group(1) + E(title) + m.group(2), s, count=1)
    for pat in [r'(property="og:description" content=")[^"]*(")', r'(name="twitter:description" content=")[^"]*(")']:
        s = re.sub(pat, lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % url, s, count=1)
    style = re.search(r"<style data-acc='1'>.*?</style>", s, re.S)
    style = style.group(0) if style else ''
    s = re.sub(r"<script type='application/ld\+json'>.*?</script>", '', s, flags=re.S)
    i = s.find("<h1 class='post-title")
    if i < 0:
        i = s.find("post-body")
    j = s.find('<!--SHR-->', i)
    if j < 0:
        j = s.find("<div class='post-bottom'", i)
    assert i > 0 and j > i, (shell_path, i, j)
    s = s[:i] + style + body + s[j:]
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/"},
            {"@type": "ListItem", "position": 2, "name": "البطولات", "item": "https://egybasketball.com/p/tournaments.html"},
            {"@type": "ListItem", "position": 3, "name": "منطقة إسكندرية", "item": "https://egybasketball.com/p/z-alexandria.html"},
            {"@type": "ListItem", "position": 4, "name": "بطولة ٣×٣ منطقة إسكندرية 2026/2027", "item": url}]},
        {"@context": "https://schema.org", "@type": "SportsEvent", "name": "بطولة ٣×٣ منطقة إسكندرية للأندية 2026/2027 — المرحلة النهائية",
         "sport": "Basketball", "url": url, "startDate": "2026-12-14",
         "location": {"@type": "Place", "name": "الإسكندرية", "address": {"@type": "PostalAddress", "addressRegion": "الإسكندرية", "addressCountry": "EG"}},
         "organizer": {"@type": "SportsOrganization", "name": "منطقة إسكندرية لكرة السلة"}},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "فئات بطولة ٣×٣ إسكندرية 2026/2027",
         "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": c[0]} for n, c in enumerate(CATS)]}]
    ld_html = ''.join("<script type='application/ld+json'>%s</script>" % json.dumps(o, ensure_ascii=False) for o in ld)
    s = s.replace('</head>', ld_html + '</head>', 1)
    out = os.path.join(ROOT, out_path)
    if APPLY:
        open(out, 'w', encoding='utf8').write(s)
    return out, len(s)

ar_out, n1 = write(os.path.join(ROOT, 'p', 'z-gz-u14-boys.html'), 'p/%s.html' % SLUG, SLUG, body_ar(), TITLE, DESC, URL, None, None)
en_out, n2 = write(os.path.join(ROOT, 'en', 'p', 'en-standings-alexandria-u16-girls.html'), 'en/p/%s.html' % EN_SLUG, EN_SLUG, body_en(),
                   'Alexandria Zone 3x3 Club Championship 2026/2027: Final Stage Qualifiers | Egy Basketball',
                   'Teams that qualified for the final stage of the Alexandria Zone 3x3 club championship 2026/2027 in four categories.', EN_URL, None, None)
print('AR', ar_out, n1)
print('EN', en_out, n2)
