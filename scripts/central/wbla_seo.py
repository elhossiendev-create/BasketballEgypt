# -*- coding: utf-8 -*-
"""SEO pass over the WBLA 2026 surfaces (owner via Main, 2026-12-14):
team + city + country names must carry the search work, not just the posts.

 1. club page (AR): title, description, H1, keywords, schema SportsTeam (name, alternateName,
    address, areaServed, memberOf) all name the team in Arabic and English plus city and country.
 2. English team page: H1, schema, hreflang back to the Arabic club page.
 3. tournament page (AR/EN): title and description name the participating countries, plus a
    «الدول المشاركة» section with an anchor per country listing its clubs.
 4. internal links: every team page links to the tournament and to its country anchor; the
    tournament links to all 12 teams; Cairo pages link to the Egyptian entrant.
Idempotent (data-wseo markers). Usage: wbla_seo.py ROOT [--dry] [--report out.txt]
"""
import io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
REPORT = None
if '--report' in sys.argv:
    REPORT = sys.argv[sys.argv.index('--report') + 1]

CLUBS = json.load(open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']
TOUR_AR = 'https://egybasketball.com/p/wbla-2026.html'
TOUR_EN = 'https://egybasketball.com/en/p/en-wbla-2026.html'
TOURNAME_AR = 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)'
TOURNAME_EN = "FIBA Women's Basketball League Africa 2026 (WBLA)"

# country order for the tournament block, with the clubs that play there
COUNTRIES = [
    ('مصر', 'Egypt', 'eg'),
    ('الكونغو الديمقراطية', 'DR Congo', 'cd'),
    ('كوت ديفوار', "Côte d'Ivoire", 'ci'),
    ('مالاوي', 'Malawi', 'mw'),
    ('موزمبيق', 'Mozambique', 'mz'),
    ('غينيا', 'Guinea', 'gn'),
    ('كينيا', 'Kenya', 'ke'),
    ('رواندا', 'Rwanda', 'rw'),
    ('أنجولا', 'Angola', 'ao'),
    ('الكاميرون', 'Cameroon', 'cm'),
    ('نيجيريا', 'Nigeria', 'ng'),
]
CLUBS_BY_COUNTRY = {}
for c in CLUBS:
    CLUBS_BY_COUNTRY.setdefault(c['country_en'], []).append(c)

stats = {'ar_title': [], 'ar_desc': [], 'en_title': [], 'en_desc': [], 'weak': [], 'links': 0, 'schema': 0, 'tour_title': [], 'tour_desc': []}
touched = set()


def rd(p):
    return io.open(p, encoding='utf8').read()


def wr(p, s):
    if not DRY:
        io.open(p, 'w', encoding='utf8').write(s)


def set_title(s, new):
    m = re.search(r'<title>.*?</title>', s, re.S)
    if not m:
        return s, False
    old = m.group(0)
    newtag = '<title>%s</title>' % esc(new)
    return (s[:m.start()] + newtag + s[m.end():], old != newtag)


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def set_meta(s, attr, key, new):
    """Replace every <meta {attr}="{key}" content="..."> (any attribute order)."""
    pat = re.compile(r'<meta[^>]*%s=["\']%s["\'][^>]*>' % (attr, re.escape(key)), re.I)
    changed = False

    def rep(m):
        nonlocal changed
        tag = m.group(0)
        nm = re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % new.replace('"', '&quot;'), tag, count=1)
        if nm == tag:
            nm = tag[:-1].rstrip('/') + ' content="%s">' % new.replace('"', '&quot;')
        changed = True
        return nm
    return pat.sub(rep, s), changed


def set_h1(s, new):
    m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    if not m:
        return s, False
    tag = re.sub(r'>.*?</h1>', '>%s</h1>' % esc(new), m.group(0), flags=re.S)
    return s[:m.start()] + tag + s[m.end():], tag != m.group(0)


def set_hreflang(s, ar_url, en_url):
    changed = False
    for lang, url in (('ar', ar_url), ('en', en_url), ('x-default', ar_url)):
        pat = re.compile(r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % re.escape(lang), re.I)
        m = pat.search(s)
        if not m:
            link = '<link rel="alternate" hreflang="%s" href="%s"/>' % (lang, url)
            i = s.find('</head>')
            s = s[:i] + link + s[i:]
            changed = True
            continue
        tag = m.group(0)
        nt = re.sub(r'href=["\'][^"\']*["\']', 'href="%s"' % url, tag)
        if nt != tag:
            s = s[:m.start()] + nt + s[m.end():]
            changed = True
    return s, changed


def patch_sports_team(s, name, alt_names, city_ar, city_en, country_ar, country_en, url):
    """Rewrite the SportsTeam JSON-LD object with the full place data."""
    m = re.search(r'\{"@context":\s*"https://schema.org",\s*"@type":\s*"SportsTeam".*?\}(?=,\s*\{|\])', s, re.S)
    if not m:
        return s, False
    obj = {
        '@context': 'https://schema.org', '@type': 'SportsTeam',
        'name': name, 'alternateName': alt_names, 'sport': 'Basketball', 'url': url,
        'location': {'@type': 'Place', 'name': '%s (%s)' % (city_ar, city_en),
                     'address': {'@type': 'PostalAddress', 'addressLocality': '%s (%s)' % (city_ar, city_en),
                                 'addressCountry': '%s (%s)' % (country_ar, country_en)}},
        'areaServed': {'@type': 'Country', 'name': '%s (%s)' % (country_ar, country_en)},
        'memberOf': {'@type': 'SportsOrganization', 'name': TOURNAME_EN, 'url': TOUR_EN},
    }
    new = json.dumps(obj, ensure_ascii=False)
    return s[:m.start()] + new + s[m.end():], True


def add_marker_block(s, marker, block, before='</body>'):
    if marker in s:
        return s, False
    if before in s:
        i = s.rfind(before)
        return s[:i] + block + s[i:], True
    return s + block, True


def ar_club(c):
    p = os.path.join(ROOT, 'p', 'wbla-club-%s.html' % c['slug'])
    if not os.path.exists(p):
        return
    s = rd(p)
    old_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    if c['city_ar'] not in old_title or c['country_ar'] not in old_title:
        stats['weak'].append('AR %s: %s' % (c['slug'], old_title[:110]))
    title = '%s — كرة سلة سيدات من %s، %s | WBLA 2026 | Egy Basketball' % (c['ar'], c['city_ar'], c['country_ar'])
    desc = ('%s (%s) فريق كرة سلة سيدات من %s (%s)، %s (%s) في %s بالقاهرة: الاسم الرسمي والكود '
            'والمجموعة والمباريات وكل الأسماء اللي بيتكتب بيها.') % (
        c['ar'], c['en'], c['city_ar'], c['city_en'], c['country_ar'], c['country_en'], TOURNAME_AR)
    h1 = '%s — كرة سلة سيدات من %s، %s' % (c['ar'], c['city_ar'], c['country_ar'])
    s, t1 = set_title(s, title)
    s, t2 = set_meta(s, 'name', 'description', desc)
    s, t3 = set_meta(s, 'property', 'og:title', title)
    s, t4 = set_meta(s, 'property', 'og:description', desc)
    s, t5 = set_meta(s, 'name', 'twitter:title', title)
    s, t6 = set_meta(s, 'name', 'twitter:description', desc)
    s, t7 = set_h1(s, h1)
    s, t8 = set_hreflang(s, 'https://egybasketball.com/p/wbla-club-%s.html' % c['slug'],
                         'https://egybasketball.com/en/p/wbla-team-%s.html' % c['team_id'])
    alts = [c['en']] + c.get('alt_en', []) + c.get('alt_ar', []) + ['%s %s' % (c['en'], c['city_en']), '%s %s' % (c['ar_full'], c['city_ar'])]
    alts = list(dict.fromkeys(alts))
    s, t9 = patch_sports_team(s, c['ar'], alts, c['city_ar'], c['city_en'], c['country_ar'], c['country_en'],
                              'https://egybasketball.com/p/wbla-club-%s.html' % c['slug'])
    block = ('<!--WSEOLINK-->'
             '<p class="wseo" style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;line-height:2">'
             'الموقع: <b>%s</b> (%s)، <b>%s</b> (%s). '
             '<a href="wbla-2026.html#countries">الدول المشاركة في البطولة</a> — '
             '<a href="wbla-2026-teams.html">كل الفرق الـ12</a> — '
             '<a href="../en/p/wbla-team-%s.html" hreflang="en" lang="en">Team page in English</a></p>'
             '<!--/WSEOLINK-->') % (c['city_ar'], c['city_en'], c['country_ar'], c['country_en'], c['team_id'])
    s, t10 = add_marker_block(s, '<!--WSEOLINK-->', block, before='<!--WBLATAGS-->')
    if any([t1, t2, t3, t4, t5, t6, t7, t8, t9, t10]):
        touched.add(p)
        wr(p, s)
    if t1 or t3 or t5:
        stats['ar_title'].append(c['slug'])
    if t2 or t4 or t6:
        stats['ar_desc'].append(c['slug'])
    if t9:
        stats['schema'] += 1
    if t10:
        stats['links'] += 1


def en_team(c):
    p = os.path.join(ROOT, 'en/p', 'wbla-team-%s.html' % c['team_id'])
    if not os.path.exists(p):
        return
    s = rd(p)
    old_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    import unicodedata
    def _n(t):
        return ''.join(ch for ch in unicodedata.normalize('NFD', t) if unicodedata.category(ch) != 'Mn').lower()
    if _n(c['city_en'].split(' (')[0]) not in _n(old_title) or _n(c['country_en']) not in _n(old_title):
        stats['weak'].append('EN %s: %s' % (c['team_id'], old_title[:110]))
    title = "%s — women's basketball in %s, %s | WBLA 2026 | Egy Basketball" % (c['en'], c['city_en'], c['country_en'])
    desc = ('%s (%s) — women\'s basketball club from %s, %s playing the %s in Cairo: roster, group, '
            'fixtures and results.') % (c['en'], c['ar'], c['city_en'], c['country_en'], TOURNAME_EN)
    h1 = "%s — women's basketball in %s, %s" % (c['en'], c['city_en'], c['country_en'])
    s, t1 = set_title(s, title)
    s, t2 = set_meta(s, 'name', 'description', desc)
    s, t3 = set_meta(s, 'property', 'og:title', title)
    s, t4 = set_meta(s, 'property', 'og:description', desc)
    s, t5 = set_h1(s, h1)
    s, t6 = set_hreflang(s, 'https://egybasketball.com/p/wbla-club-%s.html' % c['slug'],
                         'https://egybasketball.com/en/p/wbla-team-%s.html' % c['team_id'])
    s, t7 = patch_sports_team(s, c['en'], [c['ar']] + c.get('alt_en', []), c['city_ar'], c['city_en'],
                              c['country_ar'], c['country_en'],
                              'https://egybasketball.com/en/p/wbla-team-%s.html' % c['team_id'])
    block = ('<!--WSEOLINK--><p class="wseo" style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;line-height:2">'
             'Location: <b>%s</b>, <b>%s</b> (%s / %s). '
             '<a href="en-wbla-2026.html#countries">All participating countries</a> — '
             '<a href="en-wbla-2026-teams.html">All 12 teams</a> — '
             '<a href="../../p/wbla-club-%s.html" hreflang="ar" lang="ar">الصفحة بالعربي</a></p><!--/WSEOLINK-->') % (
        c['city_en'], c['country_en'], c['city_ar'], c['country_ar'], c['slug'])
    s, t8 = add_marker_block(s, '<!--WSEOLINK-->', block, before='<!--WBLATAGS-->')
    if any([t1, t2, t3, t4, t5, t6, t7, t8]):
        touched.add(p)
        wr(p, s)
    if t1 or t3:
        stats['en_title'].append(c['team_id'])
    if t2 or t4:
        stats['en_desc'].append(c['team_id'])
    if t7:
        stats['schema'] += 1
    if t8:
        stats['links'] += 1


def countries_block(lang):
    rows = []
    for ar, en, code in COUNTRIES:
        clubs = CLUBS_BY_COUNTRY.get(en, [])
        if not clubs:
            continue
        if lang == 'ar':
            items = '، '.join('<a href="wbla-club-%s.html">%s</a>' % (c['slug'], c['ar_full']) for c in clubs)
            rows.append('<li id="country-%s"><b>%s</b> (%s): %s</li>' % (code, ar, en, items))
        else:
            items = ', '.join('<a href="wbla-team-%s.html">%s</a>' % (c['team_id'], c['en']) for c in clubs)
            rows.append('<li id="country-%s"><b>%s</b> (%s): %s</li>' % (code, en, ar, items))
    if lang == 'ar':
        head = ('<!--WSCOUNTRIES--><h2 id="countries">الدول المشاركة في بطولة إفريقيا للأندية سيدات 2026</h2>'
                '<p>11 دولة بتشارك في البطولة بالقاهرة (11–20 ديسمبر 2026)، وده كل نادي مع بلده ومدينته:</p>')
        tail = '<p class="src">المصدر: قائمة الفرق الرسمية على موقع فيبا للبطولة (ديسمبر 2026).</p><!--/WSCOUNTRIES-->'
    else:
        head = ('<!--WSCOUNTRIES--><h2 id="countries">Countries taking part in the 2026 WBLA</h2>'
                '<p>Eleven countries play the 2026 edition in Cairo (11-20 December); every club with its city:</p>')
        tail = '<p class="src">Source: FIBA official teams list for the 2026 WBLA (December 2026).</p><!--/WSCOUNTRIES-->'
    return head + '<ul style="line-height:2">' + ''.join(rows) + '</ul>' + tail


def tournament():
    for p, lang in ((os.path.join(ROOT, 'p', 'wbla-2026.html'), 'ar'),
                    (os.path.join(ROOT, 'en/p', 'en-wbla-2026.html'), 'en')):
        if not os.path.exists(p):
            continue
        s = rd(p)
        names_ar = '، '.join(a for a, _, _ in COUNTRIES)
        names_en = ', '.join(e for _, e, _ in COUNTRIES)
        if lang == 'ar':
            title = 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) بالقاهرة — 11 دولة من بينها %s' % 'مصر وموزمبيق وأنجولا'
            desc = ('%s في القاهرة 11–20 ديسمبر 2026: الأهلي حامل اللقب والمستضيف مع أندية %s. '
                    'الجدول والنتائج والترتيب وكل الفرق.') % (TOURNAME_AR, names_ar)
        else:
            title = 'FIBA Women\'s Basketball League Africa 2026 (WBLA) in Cairo — 11 countries from %s' % 'Egypt to Nigeria'
            desc = ('%s, Cairo 11-20 December 2026: hosts Al Ahly defend the title against clubs from %s. '
                    'Schedule, results, standings and every team.') % (TOURNAME_EN, names_en)
        s, t1 = set_title(s, title)
        s, t2 = set_meta(s, 'name', 'description', desc)
        s, t3 = set_meta(s, 'property', 'og:title', title)
        s, t4 = set_meta(s, 'property', 'og:description', desc)
        s, t5 = add_marker_block(s, '<!--WSCOUNTRIES-->', countries_block(lang), before='<!--WBLATAGS-->')
        if any([t1, t2, t3, t4, t5]):
            touched.add(p)
            wr(p, s)
        if t1 or t3:
            stats['tour_title'].append(os.path.basename(p))
        if t2 or t4:
            stats['tour_desc'].append(os.path.basename(p))


def city_pages():
    ahly = [c for c in CLUBS if c['slug'] == 'al-ahly'][0]
    for name in ('cairo.html', 'z-cairo.html'):
        p = os.path.join(ROOT, 'p', name)
        if not os.path.exists(p):
            continue
        s = rd(p)
        if 'wbla-club-al-ahly' in s:
            continue
        block = ('<!--WSEOCITY--><p style="line-height:2">فرق من القاهرة في البطولات القارية: '
                 '<a href="wbla-club-al-ahly.html">%s</a> — سيدات، %s (%s)</p><!--/WSEOCITY-->') % (
            ahly['ar_full'], TOURNAME_AR, '11–20 ديسمبر 2026')
        if '<!--/RH-->' in s:
            s = s.replace('<!--/RH-->', block + '<!--/RH-->', 1)
        else:
            i = s.rfind('</body>')
            s = s[:i] + block + s[i:]
        touched.add(p)
        wr(p, s)
        stats['links'] += 1


for c in CLUBS:
    ar_club(c)
    en_team(c)
tournament()
city_pages()

lines = ['WBLA SEO pass %s' % ('(dry run)' if DRY else ''), '']
lines.append('Tournament page — title/description changed: %d' % len(set(stats['tour_title']) | set(stats['tour_desc'])))
lines.append('AR club pages — title changed: %d/12' % len([x for x in stats['ar_title']]))
lines.append('AR club pages — description changed: %d/12' % len(stats['ar_desc']))
lines.append('EN team pages — title changed: %d/12' % len(stats['en_title']))
lines.append('EN team pages — description changed: %d/12' % len(stats['en_desc']))
lines.append('schema SportsTeam rewritten: %d' % stats['schema'])
lines.append('internal-link blocks added: %d' % stats['links'])
lines.append('files touched: %d' % len(touched))
lines.append('')
lines.append('Pages whose old title lacked the city or the country (%d):' % len(stats['weak']))
lines.extend('  ' + w for w in stats['weak'])
txt = '\n'.join(lines)
print(txt)
if REPORT:
    io.open(REPORT, 'w', encoding='utf8').write(txt + '\n')
