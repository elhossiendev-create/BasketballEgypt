# -*- coding: utf-8 -*-
"""Team and place names in Arabic, English and French across the WBLA surfaces
(owner via Main, 2026-12-14):

  - every team name appears in Arabic and English together in the page title, the H1
    and the team card;
  - schema: name in the page's own language, alternateName in the other two;
  - French names of every country and city in the description, the schema, the body
    and the hashtags of the francophone clubs (French is an official language there);
  - Egyptian club pages carry the English name next to the Arabic one.

French country names checked against the French Wikipedia article titles (Dec 2026).
No hreflang="fr" is added: there is no French page yet.
Idempotent. Usage: wbla_names_seo.py ROOT [--dry] [--report out.txt]
"""
import io, json, os, re, sqlite3, sys, unicodedata

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
REPORT = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None

CLUBS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']

FR_COUNTRY = {'Egypt': 'Égypte', 'DR Congo': 'République démocratique du Congo', "Côte d'Ivoire": "Côte d'Ivoire",
              'Malawi': 'Malawi', 'Mozambique': 'Mozambique', 'Guinea': 'Guinée', 'Kenya': 'Kenya',
              'Rwanda': 'Rwanda', 'Angola': 'Angola', 'Cameroon': 'Cameroun', 'Nigeria': 'Nigéria'}
FR_CITY = {'Cairo': 'Le Caire', 'Kinshasa': 'Kinshasa', 'Abidjan': 'Abidjan', 'Lilongwe': 'Lilongwe',
           'Maputo': 'Maputo', 'Conakry': 'Conakry', 'Mombasa': 'Mombasa', 'Kigali': 'Kigali',
           'Luanda': 'Luanda', 'Yaoundé': 'Yaoundé', 'Lagos': 'Lagos'}
FRANCO = {'DR Congo', "Côte d'Ivoire", 'Guinea', 'Cameroon', 'Rwanda'}
FR_TAG = {'DR Congo': '#Congo', "Côte d'Ivoire": '#CotedIvoire', 'Guinea': '#Guinee',
          'Cameroon': '#Cameroun', 'Rwanda': '#Rwanda'}
COUNTRY_TAG_EN = {'Egypt': '#Egypt', 'DR Congo': '#DRCongo', "Côte d'Ivoire": '#CotedIvoire', 'Malawi': '#Malawi',
                  'Mozambique': '#Mozambique', 'Guinea': '#Guinea', 'Kenya': '#Kenya', 'Rwanda': '#Rwanda',
                  'Angola': '#Angola', 'Cameroon': '#Cameroon', 'Nigeria': '#Nigeria'}

stats = {'ar': 0, 'en': 0, 'tags': 0, 'fr': 0, 'cards': 0, 'clubs_ar': 0, 'clubs_list': []}


def rd(p):
    return io.open(p, encoding='utf8').read()


def wr(p, s):
    if not DRY:
        io.open(p, 'w', encoding='utf8').write(s)


def tag(t):
    t = unicodedata.normalize('NFC', t)
    t = re.sub(r'\([^)]*\)', '', t)
    t = re.sub(r"[^\w\sء-يÀ-ÿ']", ' ', t)
    return '#' + re.sub(r'\s+', '_', t.strip())


def set_tag(s, pattern, new):
    m = re.search(pattern, s, re.S)
    if not m:
        return s, False
    return s[:m.start()] + new + s[m.end():], True


def set_title(s, new):
    return set_tag(s, r'<title>.*?</title>', '<title>%s</title>' % new.replace('&', '&amp;'))


def set_h1(s, new):
    m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    if not m:
        return s, False
    tag_ = re.sub(r'>.*?</h1>', '>%s</h1>' % new.replace('&', '&amp;'), m.group(0), flags=re.S)
    return s[:m.start()] + tag_ + s[m.end():], tag_ != m.group(0)


def set_meta(s, attr, key, new):
    pat = re.compile(r'<meta[^>]*%s=["\']%s["\'][^>]*>' % (attr, re.escape(key)), re.I)
    changed = False

    def rep(m):
        nonlocal changed
        t = m.group(0)
        nt = re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % new.replace('"', '&quot;'), t, count=1)
        changed = True
        return nt
    return pat.sub(rep, s), changed


def patch_schema(s, name, alts, city, country, url):
    m = re.search(r'\{"@context":\s*"https://schema.org",\s*"@type":\s*"SportsTeam".*?\}(?=,\s*\{|\])', s, re.S)
    if not m:
        return s, False
    obj = {'@context': 'https://schema.org', '@type': 'SportsTeam', 'name': name,
           'alternateName': alts, 'sport': 'Basketball', 'url': url,
           'location': {'@type': 'Place', 'name': city,
                        'address': {'@type': 'PostalAddress', 'addressLocality': city, 'addressCountry': country}},
           'areaServed': {'@type': 'Country', 'name': country},
           'memberOf': {'@type': 'SportsOrganization',
                        'name': "FIBA Women's Basketball League Africa 2026 (WBLA)",
                        'url': 'https://egybasketball.com/en/p/en-wbla-2026.html'}}
    return s[:m.start()] + json.dumps(obj, ensure_ascii=False) + s[m.end():], True


def marker_block(s, name, block, before='<!--WBLATAGS-->'):
    pat = re.compile(r'<!--%s-->.*?<!--/%s-->' % (name, name), re.S)
    if pat.search(s):
        return pat.sub(lambda m: block, s, count=1), True
    i = s.find(before)
    if i < 0:
        i = s.rfind('</body>')
    return s[:i] + block + s[i:], True


def club_tags(c):
    ar_line = ' '.join(['#%s' % re.sub(r'\s+', '_', re.sub(r'\([^)]*\)', '', c['ar_full']).strip()),
                        '#WBLA2026', '#كرة_السلة', '#%s' % c['country_ar'].replace(' ', '_')])
    en_line = ' '.join([tag(c['en']), '#WBLA2026', '#Basketball', COUNTRY_TAG_EN[c['country_en']]])
    out = ['<!--WTEAMTAG-->']
    st = 'direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700'
    se = 'direction:ltr;text-align:right;font-size:14px;color:#E8590C;font-weight:700'
    out.append('<p class="tags" style="%s">%s</p>' % (st, ar_line))
    out.append('<p class="tags-en" style="%s">%s</p>' % (se, en_line))
    if c['country_en'] in FRANCO:
        out.append('<p class="tags-fr" style="%s">%s</p>' % (
            se, ' '.join([FR_TAG[c['country_en']], '#BasketballAfricain', '#WBLA2026'])))
    out.append('<!--/WTEAMTAG-->')
    return ''.join(out)


def ar_page(c):
    p = os.path.join(ROOT, 'p', 'wbla-club-%s.html' % c['slug'])
    if not os.path.exists(p):
        return
    s = rd(p)
    fr_c, fr_ci = FR_COUNTRY[c['country_en']], FR_CITY[c['city_en']]
    title = '%s — %s — كرة سلة سيدات من %s، %s | WBLA 2026 | Egy Basketball' % (c['ar_full'], c['en'], c['city_ar'], c['country_ar'])
    desc = ('%s — %s: فريق كرة سلة سيدات من %s (%s، %s)، %s (%s، %s) في بطولة إفريقيا للأندية '
            'لكرة السلة سيدات 2026 (WBLA) بالقاهرة. الاسم الرسمي والكود والمجموعة والمباريات.') % (
        c['ar_full'], c['en'], c['city_ar'], c['city_en'], fr_ci, c['country_ar'], c['country_en'], fr_c)
    h1 = '%s — %s — كرة سلة سيدات من %s، %s' % (c['ar_full'], c['en'], c['city_ar'], c['country_ar'])
    s, a = set_title(s, title)
    s, b = set_meta(s, 'name', 'description', desc)
    s, c2 = set_meta(s, 'property', 'og:title', title)
    s, d = set_meta(s, 'property', 'og:description', desc)
    s, e = set_meta(s, 'name', 'twitter:title', title)
    s, f = set_meta(s, 'name', 'twitter:description', desc)
    s, g = set_h1(s, h1)
    alts = [c['en'], '%s %s' % (c['en'], c['city_en']), c['ar_full'], fr_c, fr_ci]
    s, h = patch_schema(s, c['ar_full'], alts, '%s (%s, %s)' % (c['city_ar'], c['city_en'], fr_ci),
                        '%s (%s, %s)' % (c['country_ar'], c['country_en'], fr_c),
                        'https://egybasketball.com/p/wbla-club-%s.html' % c['slug'])
    block = ('<!--WSEOLINK--><p class="wseo" style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;line-height:2">'
             'الموقع: <b>%s</b> — %s · <b>%s</b> — %s · <span dir="ltr" lang="fr">%s, %s</span>. '
             '<a href="wbla-2026.html#countries">الدول المشاركة في البطولة</a> — '
             '<a href="wbla-2026-teams.html">كل الفرق الـ12</a> — '
             '<a href="../en/p/wbla-team-%s.html" hreflang="en" lang="en">Team page in English</a></p><!--/WSEOLINK-->') % (
        c['city_ar'], c['city_en'], c['country_ar'], c['country_en'], fr_ci, fr_c, c['team_id'])
    s, i = marker_block(s, 'WSEOLINK', block)
    s, j = marker_block(s, 'WTEAMTAG', club_tags(c))
    if any([a, b, c2, d, e, f, g, h, i, j]):
        wr(p, s)
        stats['ar'] += 1
    if j:
        stats['tags'] += 1
    if c['country_en'] in FRANCO:
        stats['fr'] += 1


def en_page(c):
    p = os.path.join(ROOT, 'en/p', 'wbla-team-%s.html' % c['team_id'])
    if not os.path.exists(p):
        return
    s = rd(p)
    fr_c, fr_ci = FR_COUNTRY[c['country_en']], FR_CITY[c['city_en']]
    title = "%s — %s — women's basketball in %s, %s | WBLA 2026 | Egy Basketball" % (c['en'], c['ar_full'], c['city_en'], c['country_en'])
    desc = ("%s — %s: women's basketball club from %s (%s), %s (%s) at the FIBA Women's Basketball "
            "League Africa 2026 (WBLA) in Cairo. Group, fixtures, results and every name the club goes by.") % (
        c['en'], c['ar_full'], c['city_en'], fr_ci, c['country_en'], fr_c)
    h1 = "%s — %s — women's basketball in %s, %s" % (c['en'], c['ar_full'], c['city_en'], c['country_en'])
    s, a = set_title(s, title)
    s, b = set_meta(s, 'name', 'description', desc)
    s, c2 = set_meta(s, 'property', 'og:title', title)
    s, d = set_meta(s, 'property', 'og:description', desc)
    s, g = set_h1(s, h1)
    s, h = patch_schema(s, c['en'], [c['ar_full'], fr_c, '%s %s' % (c['en'], c['city_en'])],
                        '%s (%s, %s)' % (c['city_en'], c['city_ar'], fr_ci),
                        '%s (%s, %s)' % (c['country_en'], c['country_ar'], fr_c),
                        'https://egybasketball.com/en/p/wbla-team-%s.html' % c['team_id'])
    block = ('<!--WSEOLINK--><p class="wseo" style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:10px;padding:8px 12px;line-height:2">'
             'Location: <b>%s</b> — %s · <b>%s</b> — %s · <span lang="fr">%s, %s</span>. '
             '<a href="en-wbla-2026.html#countries">All participating countries</a> — '
             '<a href="en-wbla-2026-teams.html">All 12 teams</a> — '
             '<a href="../../p/wbla-club-%s.html" hreflang="ar" lang="ar">الصفحة بالعربي</a></p><!--/WSEOLINK-->') % (
        c['city_en'], c['city_ar'], c['country_en'], c['country_ar'], fr_ci, fr_c, c['slug'])
    s, i = marker_block(s, 'WSEOLINK', block)
    s, j = marker_block(s, 'WTEAMTAG', club_tags(c))
    if any([a, b, c2, d, g, h, i, j]):
        wr(p, s)
        stats['en'] += 1


def cards():
    """Teams tables: team cell carries both names, country cell adds the French name."""
    for p, lang in ((os.path.join(ROOT, 'p', 'wbla-2026-teams.html'), 'ar'),
                    (os.path.join(ROOT, 'en/p', 'en-wbla-2026-teams.html'), 'en')):
        if not os.path.exists(p):
            continue
        s = rd(p)
        orig = s
        for c in CLUBS:
            fr_c = FR_COUNTRY[c['country_en']]
            fr_ci = FR_CITY[c['city_en']]
            ar_short = re.sub(r'\s*\([^)]*\)\s*$', '', c['ar_full']).strip()
            if lang == 'ar':
                pairs = [(c['ar_full'], '%s — %s' % (c['ar_full'], c['en'])),
                         (c['country_ar'], '%s (%s، %s)' % (c['country_ar'], c['country_en'], fr_c)),
                         (c['city_ar'], '%s (%s، %s)' % (c['city_ar'], c['city_en'], fr_ci))]
            else:
                pairs = [(c['en'], '%s — %s' % (c['en'], c['ar_full'])),
                         (c['country_en'], '%s (%s, %s)' % (c['country_en'], c['country_ar'], fr_c)),
                         (c['city_en'], '%s (%s, %s)' % (c['city_en'], c['city_ar'], fr_ci))]
            for old, new in pairs:
                if old and old != new:
                    s = s.replace('<td>%s</td>' % old, '<td>%s</td>' % new)
        if s != orig:
            wr(p, s)
            stats['cards'] += 1


def egypt_clubs():
    """Egyptian club pages: the English name (from the site's own English page) next to the Arabic one."""
    import glob
    for ar_path in sorted(glob.glob(os.path.join(ROOT, 'p', 'club-*.html'))):
        base = os.path.basename(ar_path)
        en_path = os.path.join(ROOT, 'en/p', base)
        if not os.path.exists(en_path):
            continue
        en_s = rd(en_path)
        h1e = re.search(r'<h1[^>]*>(.*?)</h1>', en_s, re.S)
        if not h1e:
            continue
        en_name = re.sub(r'<[^>]+>', '', h1e.group(1)).strip()
        en_name = re.sub(r'\s*\|.*$', '', en_name).strip()
        if not en_name or len(en_name) > 60:
            continue
        s = rd(ar_path)
        m = re.search(r'<title>(.*?)</title>', s, re.S)
        if not m or en_name.lower() in m.group(1).lower():
            continue
        old = m.group(1)
        if ':' in old:
            head, rest = old.split(':', 1)
            new_t = '%s (%s):%s' % (head.strip(), en_name, rest)
        else:
            new_t = '%s (%s)' % (old.replace(' | Egy Basketball', ''), en_name) + ' | Egy Basketball'
        s = set_title(s, new_t)[0]
        h1m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        if h1m:
            cur = re.sub(r'<[^>]+>', '', h1m.group(1)).strip()
            if en_name.lower() not in cur.lower():
                s = set_h1(s, '%s — %s' % (cur, en_name))[0]
        wr(ar_path, s)
        stats['clubs_ar'] += 1
        stats['clubs_list'].append('%s (%s)' % (cur, en_name))


for c in CLUBS:
    ar_page(c)
    en_page(c)
cards()
egypt_clubs()

lines = ['WBLA names SEO pass %s' % ('(dry run)' if DRY else ''), '',
         'AR club pages updated: %d/12' % stats['ar'],
         'EN team pages updated: %d/12' % stats['en'],
         'team hashtag lines added/refreshed: %d' % stats['tags'],
         'francophone teams with a French hashtag line: %d' % stats['fr'],
         'teams-table pages updated: %d' % stats['cards'],
         'Egyptian club pages given an English name: %d' % stats['clubs_ar'], '',
         'Countries (AR / EN / FR):']
for c in CLUBS:
    lines.append('  %s / %s / %s' % (c['country_ar'], c['country_en'], FR_COUNTRY[c['country_en']]))
lines.append('')
lines.append('Cities (AR / EN / FR):')
seen = set()
for c in CLUBS:
    if c['city_en'] in seen:
        continue
    seen.add(c['city_en'])
    lines.append('  %s / %s / %s' % (c['city_ar'], c['city_en'], FR_CITY[c['city_en']]))
txt = '\n'.join(lines)
print(txt)
if REPORT:
    io.open(REPORT, 'w', encoding='utf8').write(txt + '\n')
