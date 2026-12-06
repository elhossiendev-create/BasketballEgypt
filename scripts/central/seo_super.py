# -*- coding: utf-8 -*-
"""SEO pass for the Cairo U14 boys Super stage pages (AR+EN).

- title / H1 / meta description / og / twitter with the searched phrase
- JSON-LD: ItemList of the two group standings + ItemList of 12 SportsEvent
- internal links from stage match articles and club pages
Idempotent: markers <!--SEOSUPER--> ... <!--/SEOSUPER-->
"""
import json, os, re, sqlite3, sys

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

EN_AR = {}
for r in c.execute("""SELECT t.name_ar, COALESCE(NULLIF(t.name_en,''), ne.name_en) en
        FROM teams t LEFT JOIN clubs cl ON cl.id=t.club_id
        LEFT JOIN names_en ne ON ne.kind='club' AND ne.name_ar=cl.name_ar"""):
    if r['en']:
        EN_AR[r['name_ar']] = r['en']

rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

rows = c.execute("""SELECT m.id,m.match_date,m.match_time,m.score_a,m.score_b,m.status,m.notes,
       ta.name_ar a, tb.name_ar b, v.name_ar vn
       FROM matches m JOIN stages s ON s.id=m.stage_id
       JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
       LEFT JOIN venues v ON v.id=m.venue_id
       WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id=1
       ORDER BY m.match_date,m.id""").fetchall()


def bracket(n):
    n = n or ''
    if 'الأول' in n and 'الرابع' in n:
        return '1-4'
    if 'الخامس' in n:
        return '5-8'
    return None


def table(bp):
    st = {}
    for r in rows:
        if bracket(r['notes']) != bp:
            continue
        for name in (r['a'], r['b']):
            st.setdefault(name, {'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
        if r['score_a'] is None:
            continue
        sa, sb = st[r['a']], st[r['b']]
        sa['p'] += 1; sb['p'] += 1
        sa['pf'] += r['score_a']; sa['pa'] += r['score_b']
        sb['pf'] += r['score_b']; sb['pa'] += r['score_a']
        if r['score_a'] > r['score_b']:
            sa['w'] += 1; sb['l'] += 1
        else:
            sb['w'] += 1; sa['l'] += 1
    lst = [(v['w'] * WIN + v['l'] * LOSS, v['pf'] - v['pa'], v['pf'], v) for v in st.values()]
    lst.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    return lst


def standings_ld(lang):
    ar = lang == 'ar'
    groups = []
    for bp, gname in (('1-4', 'تحديد المراكز من 1 إلى 4' if ar else 'Places 1 to 4'),
                      ('5-8', 'تحديد المراكز من 5 إلى 8' if ar else 'Places 5 to 8')):
        items = []
        for i, (pts, diff, pf, v) in enumerate(table(bp), 1):
            name = v['name'] if ar else EN_AR.get(v['name'], v['name'])
            props = [
                {'@type': 'PropertyValue', 'name': 'لعب' if ar else 'Played', 'value': v['p']},
                {'@type': 'PropertyValue', 'name': 'فاز' if ar else 'Won', 'value': v['w']},
                {'@type': 'PropertyValue', 'name': 'خسر' if ar else 'Lost', 'value': v['l']},
                {'@type': 'PropertyValue', 'name': 'له' if ar else 'Points for', 'value': v['pf']},
                {'@type': 'PropertyValue', 'name': 'عليه' if ar else 'Points against', 'value': v['pa']},
                {'@type': 'PropertyValue', 'name': 'الفارق' if ar else 'Difference', 'value': diff},
                {'@type': 'PropertyValue', 'name': 'النقاط' if ar else 'Points', 'value': pts},
            ]
            items.append({'@type': 'ListItem', 'position': i,
                          'item': {'@type': 'SportsTeam', 'name': name, 'additionalProperty': props}})
        groups.append({'@type': 'ItemList',
                       'name': ('جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026 — ' if ar
                                else 'Cairo Region U14 Boys Basketball 2026 finals standings — ') + gname,
                       'itemListOrder': 'https://schema.org/ItemListOrderDescending',
                       'numberOfItems': len(items), 'itemListElement': items})
    return groups


def events_ld(lang):
    ar = lang == 'ar'
    items = []
    for i, r in enumerate(rows, 1):
        a = r['a'] if ar else EN_AR.get(r['a'], r['a'])
        b = r['b'] if ar else EN_AR.get(r['b'], r['b'])
        score = ''
        if r['score_a'] is not None:
            score = ('انتهت: %s \u200e%d - %d\u200e %s' % (a, r['score_a'], r['score_b'], b)) if ar \
                else ('Final: %s %d-%d %s' % (a, r['score_a'], r['score_b'], b))
        ev = {
            '@type': 'SportsEvent',
            'name': ('%s × %s — نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026' % (a, b)) if ar
                    else ('%s v %s — Cairo Region U14 Boys Basketball 2026 finals' % (a, b)),
            'startDate': '%sT%s:00+02:00' % (r['match_date'], r['match_time'] or '12:00'),
            'eventStatus': 'https://schema.org/EventScheduled',
            'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
            'sport': 'Basketball',
            'location': {'@type': 'Place', 'name': r['vn'] or ('القاهرة' if ar else 'Cairo'),
                         'address': {'@type': 'PostalAddress',
                                     'addressLocality': 'القاهرة' if ar else 'Cairo',
                                     'addressCountry': 'EG'}},
            'competitor': [{'@type': 'SportsTeam', 'name': a}, {'@type': 'SportsTeam', 'name': b}],
            'organizer': {'@type': 'SportsOrganization',
                          'name': 'منطقة القاهرة لكرة السلة' if ar else 'Cairo Region Basketball Association'},
        }
        if score:
            ev['description'] = score
        items.append({'@type': 'ListItem', 'position': i, 'item': ev})
    return {'@type': 'ItemList',
            'name': ('مباريات نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026' if ar
                     else 'Cairo Region U14 Boys Basketball 2026 finals matches'),
            'numberOfItems': len(items), 'itemListElement': items}


def ld_block(lang):
    graph = standings_ld(lang) + [events_ld(lang)]
    return ("<!--SEOSUPER--><script type='application/ld+json'>%s</script><!--/SEOSUPER-->"
            % json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False))


PAGES = [
    dict(path='p/c-u14-boys.html', lang='ar',
         title='جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026 والنتائج الكاملة | Egy Basketball',
         h1='جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026 والنتائج الكاملة',
         desc='جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026 (مرحلة السوبر) والنتائج كاملة: '
              'الأهلي أول مجموعة 1-4 ب\u200e6\u200e نقاط، والجزيرة أول مجموعة 5-8 ب\u200e6\u200e نقاط. '
              '12 ماتش بتاريخها ونتيجتها، محسوبة من قاعدة بيانات الموقع.'),
    dict(path='p/s-cairo-u14.html', lang='ar',
         title='جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026: نتائج كل يوم والمجموعتين | Egy Basketball',
         h1='جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026: نتائج كل يوم والمجموعتين',
         desc='نتائج نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة 2026 يومًا بيوم مع جدول الترتيب: '
              'الأهلي \u200e227-102\u200e (+125) والشمس \u200e196-185\u200e (+11) والمصرية الاتصالات \u200e155-186\u200e '
              'وبتروجيت \u200e102-207\u200e، والجزيرة \u200e212-156\u200e (+56) والزهور \u200e225-196\u200e (+29) '
              'ودجلة المعادي \u200e163-195\u200e (-32) وهليوبوليس \u200e168-221\u200e (-53).'),
    dict(path='en/p/en-c-u14-boys.html', lang='en',
         title='Cairo Region U14 Boys Basketball 2026 Finals: Standings and Full Results | Egy Basketball',
         h1='Cairo Region U14 Boys Basketball 2026 Finals: Standings and Full Results',
         desc='Cairo Region U14 Boys Basketball 2026 finals (Super placement stage): full standings and all 12 results. '
              'Al Ahly top places 1-4 with 6 points, Gezira top places 5-8 with 6 points. Computed from the site database.'),
    dict(path='en/p/en-s-cairo-u14.html', lang='en',
         title='Cairo Region U14 Boys Basketball 2026 Finals: Day-by-Day Results and Group Tables | Egy Basketball',
         h1='Cairo Region U14 Boys Basketball 2026 Finals: Day-by-Day Results and Group Tables',
         desc='Every result from the Cairo Region U14 Boys Basketball 2026 finals, day by day, with the group tables: '
              'Al Ahly 227-102 (+125), El Shams 196-185 (+11), Telecom Egypt 155-186, Petrojet 102-207, '
              'and Gezira 212-156 (+56), Zohour 225-196 (+29), Degla Maadi 163-195 (-32), Heliopolis 168-221 (-53).'),
]


def set_tag(s, pattern, text):
    return re.sub(pattern, lambda m: m.group(1) + text + m.group(2), s, count=1)


for p in PAGES:
    f = os.path.join(ROOT, p['path'])
    s = open(f, encoding='utf8').read()
    orig = s
    # strip previous seo block
    s = re.sub(r'<!--SEOSUPER-->.*?<!--/SEOSUPER-->', '', s, flags=re.S)
    # title
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % p['title'], s, count=1, flags=re.S)
    # h1
    s = re.sub(r'(<h1[^>]*>)(.*?)(</h1>)', lambda m: m.group(1) + p['h1'] + m.group(3), s, count=1, flags=re.S)
    # meta description
    s = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])(.*?)(["\'])',
               lambda m: m.group(1) + p['desc'] + m.group(3), s, count=1)
    # og / twitter title + description
    s = re.sub(r'(<meta[^>]*property=["\']og:title["\'][^>]*content=["\'])(.*?)(["\'])',
               lambda m: m.group(1) + p['title'] + m.group(3), s, count=1)
    s = re.sub(r'(<meta[^>]*name=["\']twitter:title["\'][^>]*content=["\'])(.*?)(["\'])',
               lambda m: m.group(1) + p['title'] + m.group(3), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:description["\'][^>]*content=["\'])(.*?)(["\'])',
               lambda m: m.group(1) + p['desc'] + m.group(3), s, count=1)
    s = re.sub(r'(<meta[^>]*name=["\']twitter:description["\'][^>]*content=["\'])(.*?)(["\'])',
               lambda m: m.group(1) + p['desc'] + m.group(3), s, count=1)
    # json-ld headline / description of the page object
    s = re.sub(r'("headline":\s*")([^"]*)(")', lambda m: m.group(1) + p['title'].replace(' | Egy Basketball', '') + m.group(3), s, count=1)
    s = s.replace('</head>', ld_block(p['lang']) + '</head>', 1)
    open(f, 'w', encoding='utf8').write(s)
    print('seo:', p['path'], 'changed' if s != orig else 'UNCHANGED')

# ---------- internal links ----------
AR_ANCHOR = 'جدول ترتيب نهائيات منطقة القاهرة لكرة السلة تحت 14 سنة'
LINK_P = ('<p class="stlink">الترتيب والنتائج كاملة: '
          '<a href="c-u14-boys.html#standings">%s</a> | '
          '<a href="s-cairo-u14.html">صفحة منطقة القاهرة تحت 14 سنة</a>.</p>' % AR_ANCHOR)

ARTICLES = [
    'p/news-cairo-u14-finals-ahly-shams-2026-12-06.html',
    'p/news-cairo-u14-finals-degla-heliopolis-2026-12-06.html',
    'p/news-cairo-u14-finals-gezira-zohour-2026-12-06.html',
    'p/news-cairo-u14-finals-petrojet-telecom-2026-12-06.html',
    'p/news-cairo-u14-ahly-telecom-66-27-2026-12-04.html',
    'p/news-cairo-u14b-shams-petrojet-65-38-2026-12-04.html',
    'p/news-cairo-u14-super-final-gezira-heliopolis-2026-12-04.html',
    'p/news-cairo-u14-boys-2026-12-04.html',
]
for rel in ARTICLES:
    f = os.path.join(ROOT, rel)
    if not os.path.exists(f):
        print('missing article', rel)
        continue
    s = open(f, encoding='utf8').read()
    if 'c-u14-boys.html#standings' in s:
        print('link already', rel)
        continue
    m = re.search(r'<p>إعداد:', s)
    if not m:
        print('no byline anchor', rel)
        continue
    s = s[:m.start()] + LINK_P + s[m.start():]
    open(f, 'w', encoding='utf8').write(s)
    print('linked article', rel)

CLUBS = ['club-c1.html', 'club-c6.html', 'club-c31.html', 'club-c32.html',
         'club-c107.html', 'club-c124.html', 'club-c105.html', 'club-c122.html', 'club-c22.html']
CLUB_LINK = ('<p class="stlink">جدول ترتيب نهائيات منطقة القاهرة تحت 14 سنة 2026: '
             '<a href="c-u14-boys.html#standings">%s</a>.</p>' % AR_ANCHOR)
for rel in CLUBS:
    f = os.path.join(ROOT, 'p', rel)
    if not os.path.exists(f):
        print('missing club page', rel)
        continue
    s = open(f, encoding='utf8').read()
    if 'c-u14-boys.html#standings' in s:
        print('club already linked', rel)
        continue
    m = re.search(r"<div class=['\"]nw['\"]>", s) or re.search(r"<div class=['\"]post-body[^>]*>", s)
    if not m:
        print('no body anchor', rel)
        continue
    s = s[:m.end()] + CLUB_LINK + s[m.end():]
    open(f, 'w', encoding='utf8').write(s)
    print('linked club', rel)
