# -*- coding: utf-8 -*-
"""SEO لصفحات المصريين المحترفين (١ يناير ٢٠٢٧) — طلب المالك عبر Main.

لكل صفحة لاعب موجودة: عنوان ووصف عربي طبيعي فيه اسم اللاعب + الفريق + البطولة +
«نتائج وأرقام 2026/2027»، وبيانات منظمة Person + SportsEvent لكل ماتش مسجّل في جدول الصفحة،
و<meta robots> فيه index,follow. **مفيش أي صفحة جديدة** — بس الصفحات الست الموجودة.
idempotent: بيعيد بناء بلوك <!--PLSEO--> من جدول الصفحة نفسه كل مرة.
Usage: pro_players_seo_2027_01_01.py [ROOT] [--apply]
"""
import io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
BASE = 'https://egybasketball.com/'

P = {
 'assem-marei': dict(
   name='عاصم مرعي', en='Assem Marei', team='تشانجوون LG سيكرز', team_en='Changwon LG Sakers',
   league='الدوري الكوري الجنوبي (KBL)',
   title='عاصم مرعي مع تشانجوون LG في الدوري الكوري — نتائج وأرقام 2026/2027',
   desc='عاصم مرعي، سنتر مصري مع تشانجوون LG في الدوري الكوري: نتائجه وأرقامه مباراة بمباراة في موسم 2026/2027، بمصادرها وتاريخ كل مباراة.'),
 'omar-el-sheikh': dict(
   name='عمر الشيخ', en='Omar El Sheikh', team='تارتو', team_en='Tartu Ülikool',
   league='الدوري الإستوني-اللاتفي',
   title='عمر الشيخ مع تارتو في الدوري الإستوني-اللاتفي — نتائج وأرقام 2026/2027',
   desc='عمر الشيخ، باور فورورد مصري مع تارتو في الدوري الإستوني-اللاتفي: نتائجه وأرقامه في موسم 2026/2027 بمصادرها وتاريخ كل مباراة.'),
 'patrick-gardner': dict(
   name='باتريك جاردنر', en='Patrick Gardner', team='فوكوشيما فايربوندز', team_en='Fukushima Firebonds',
   league='B.League الياباني',
   title='باتريك جاردنر مع فوكوشيما في B.League الياباني — نتائج وأرقام 2026/2027',
   desc='باتريك جاردنر، سنتر مصري مع فوكوشيما فايربوندز في B.League الياباني: نتائجه وأرقامه في موسم 2026/2027 بمصادرها وتاريخ كل مباراة.'),
 'awak-kuier': dict(
   name='أواك كوير', en='Awak Kuier', team='جالاتاسراي', team_en='Galatasaray',
   league='الدوري التركي سيدات ويوروليج السيدات',
   title='أواك كوير مع جالاتاسراي في الدوري التركي — نتائج وأرقام 2026/2027',
   desc='أواك كوير، باور فورورد مصرية مع جالاتاسراي في الدوري التركي ويوروليج السيدات: نتائجها وأرقامها في موسم 2026/2027 بمصادرها.'),
 'seifeldin-hendawy': dict(
   name='سيف الدين هنداوي', en='Seifeldin Hendawy', team='Winthrop', team_en='Winthrop',
   league='NCAA — Big South',
   title='سيف الدين هنداوي مع Winthrop في NCAA — نتائج وأرقام 2026/2027',
   desc='سيف الدين هنداوي، جارد مصري مع Winthrop في NCAA: نتائجه وأرقامه في موسم 2026/2027 بمصادرها وتاريخ كل مباراة.'),
 'abdullah-ahmed': dict(
   name='عبد الله أحمد', en='Abdullah Ahmed', team='UMass', team_en='Massachusetts',
   league='NCAA — Atlantic 10',
   title='عبد الله أحمد مع UMass في NCAA — نتائج وأرقام 2026/2027',
   desc='عبد الله أحمد «بيدو»، فورورد/سنتر مصري مع UMass في NCAA: نتائجه وأرقامه في موسم 2026/2027 بمصادرها وتاريخ كل مباراة.'),
}
MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6,
          'يوليو': 7, 'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10,
          'نوفمبر': 11, 'ديسمبر': 12}
D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def iso_date(txt):
    t = txt.translate(D)
    m = re.match(r'\s*(\d{1,2})\s+(\S+)\s+(\d{4})', t)
    if not m:
        return None
    mo = MONTHS.get(m.group(2))
    if not mo:
        return None
    return '%s-%02d-%02d' % (m.group(3), mo, int(m.group(1)))


def rows_of(s):
    i = s.find('<table class="plm">')
    if i < 0:
        return []
    j = s.find('</table>', i)
    out = []
    for tr in re.findall(r'<tr>(.*?)</tr>', s[i:j], flags=re.S):
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, flags=re.S)]
        if len(cells) >= 4:
            out.append(cells)
    return out


def ld_block(info, url, rows):
    graph = [{
        '@type': 'Person', '@id': url + '#person', 'name': info['name'], 'alternateName': info['en'],
        'jobTitle': 'لاعب كرة سلة', 'nationality': {'@type': 'Country', 'name': 'مصر'},
        'memberOf': {'@type': 'SportsTeam', 'name': info['team_en'], 'sport': 'Basketball'},
        'url': url, 'mainEntityOfPage': url,
    }]
    for row in rows[:8]:
        d, m, r, st = row[0], row[1], row[2], row[3]
        iso = iso_date(d)
        ev = {'@type': 'SportsEvent', 'name': m, 'description': 'النتيجة: %s — أرقامه: %s' % (r, st)}
        if iso:
            ev['startDate'] = iso
        parts = [x.strip() for x in m.split('×')]
        if len(parts) == 2:
            ev['competitor'] = [{'@type': 'SportsTeam', 'name': parts[0]}, {'@type': 'SportsTeam', 'name': parts[1]}]
        ev['superEvent'] = {'@type': 'SportsEvent', 'name': info['league']}
        graph.append(ev)
    return ('<!--PLSEO--><script type="application/ld+json">%s</script><!--/PLSEO-->'
            % json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')))


def set_meta(s, attr_re, value):
    return re.sub(attr_re, lambda m: m.group(1) + value + m.group(2), s, count=1)


SM = os.path.join(ROOT, 'sitemap-players.xml')
IDX = os.path.join(ROOT, 'sitemap.xml')
TODAY = '2027-01-01'


def touch_sitemap(slugs):
    """lastmod = اليوم لصفحات اللاعبين المعدّلة (عربي وإنجليزي) + خريطة اللاعبين في الفهرس."""
    if not os.path.exists(SM):
        return 0
    x = io.open(SM, encoding='utf8').read()
    n = 0
    for slug in slugs:
        for pre in ('p/players/', 'en/p/players/'):
            pat = re.compile(r'(<loc>https://egybasketball\.com/' + pre + re.escape(slug) + r'\.html</loc>.*?<lastmod>)[^<]*(</lastmod>)', re.S)
            x2 = pat.sub(lambda m: m.group(1) + TODAY + m.group(2), x, count=1)
            if x2 != x:
                n += 1; x = x2
    io.open(SM, 'w', encoding='utf8').write(x)
    if os.path.exists(IDX):
        y = io.open(IDX, encoding='utf8').read()
        y2 = re.sub(r'(<loc>https://egybasketball\.com/sitemap-players\.xml</loc><lastmod>)[^<]*(</lastmod>)',
                    lambda m: m.group(1) + TODAY + m.group(2), y, count=1)
        if y2 != y:
            io.open(IDX, 'w', encoding='utf8').write(y2)
    return n


for slug, info in P.items():
    fp = os.path.join(ROOT, 'p', 'players', slug + '.html')
    if not os.path.exists(fp):
        print('NO PAGE:', slug); continue
    s = io.open(fp, encoding='utf8').read()
    url = BASE + 'p/players/' + slug + '.html'
    old_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | Egy Basketball</title>' % info['title'], s, count=1, flags=re.S)
    ttl = '%s | Egy Basketball' % info['title']
    for rx in (r'(<meta (?:data-seo="1" )?name="description" content=")[^"]*(")',
               r'(<meta property="og:description" content=")[^"]*(")',
               r'(<meta name="twitter:description" content=")[^"]*(")'):
        s = set_meta(s, rx, info['desc'])
    for rx in (r'(<meta property="og:title" content=")[^"]*(")',
               r'(<meta name="twitter:title" content=")[^"]*(")'):
        s = set_meta(s, rx, ttl)
    # robots: indexable بشكل صريح
    s = re.sub(r'<meta name="robots" content="[^"]*"',
               '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"', s, count=1)
    rows = rows_of(s)
    blk = ld_block(info, url, rows)
    if '<!--PLSEO-->' in s:
        s = re.sub(r'<!--PLSEO-->.*?<!--/PLSEO-->', lambda m: blk, s, flags=re.S)
    else:
        s = s.replace('</head>', blk + '</head>', 1)
    # hreflang: كل صفحة عربي وإنجليزي بتعلن التلاتة (ar/en/x-default) — normalize_hreflang بيتحقق منها
    hb = ('<link rel="alternate" hreflang="ar" href="%sp/players/%s.html"/>'
          '<link rel="alternate" hreflang="en" href="%sen/p/players/%s.html"/>'
          '<link rel="alternate" hreflang="x-default" href="%sp/players/%s.html"/>' % (BASE, slug, BASE, slug, BASE, slug))
    for path in ('p/players/%s.html' % slug, 'en/p/players/%s.html' % slug):
        fp2 = os.path.join(ROOT, path)
        if not os.path.exists(fp2):
            continue
        t = s if path.startswith('p/') else io.open(fp2, encoding='utf8').read()
        t = re.sub(r'\s*<link[^>]*rel=["\']alternate["\'][^>]*hreflang=["\'][^"\']+["\'][^>]*/?>\s*', '', t, flags=re.I)
        t = t.replace('</head>', hb + '</head>', 1)
        if APPLY and path != 'p/players/%s.html' % slug:
            io.open(fp2, 'w', encoding='utf8').write(t)
        elif APPLY:
            s = t
    print('%-20s rows=%d title_changed=%s' % (slug, len(rows), old_title.strip() != info['title']))
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s)
# ── صفحة «المصريون خارج مصر»: عنوان ووصف طبيعي فيه نتائج وأرقام 2026/2027 + روابط اللاعبين ──
HUB = os.path.join(ROOT, 'p', 'egyptians-abroad.html')
if os.path.exists(HUB):
    h = io.open(HUB, encoding='utf8').read()
    htitle = 'المصريون المحترفون في الخارج — نتائج وأرقام 2026/2027 | Egy Basketball'
    hdesc = ('عاصم مرعي في كوريا الجنوبية وأواك كوير في تركيا وسيف الدين هنداوي وعبد الله أحمد في NCAA: '
             'نتائج وأرقام المصريين المحترفين في الخارج موسم 2026/2027، مع مصدر لكل رقم وتاريخ آخر تحديث.')
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % htitle, h, count=1, flags=re.S)
    for rx in (r'(<meta (?:data-seo="1" )?name="description" content=")[^"]*(")',
               r'(<meta property="og:description" content=")[^"]*(")',
               r'(<meta name="twitter:description" content=")[^"]*(")'):
        h = set_meta(h, rx, hdesc)
    for rx in (r'(<meta property="og:title" content=")[^"]*(")',
               r'(<meta name="twitter:title" content=")[^"]*(")'):
        h = set_meta(h, rx, htitle)
    h = re.sub(r'<meta name="robots" content="[^"]*"',
               '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"', h, count=1)
    print('hub updated')
    SPG = os.path.join(ROOT, 'sitemap-pages.xml')
    if APPLY and os.path.exists(SPG):
        g = io.open(SPG, encoding='utf8').read()
        g2 = re.sub(r'(<loc>https://egybasketball\.com/p/egyptians-abroad\.html</loc>.*?<lastmod>)[^<]*(</lastmod>)',
                    lambda m: m.group(1) + TODAY + m.group(2), g, count=1, flags=re.S)
        if g2 != g:
            io.open(SPG, 'w', encoding='utf8').write(g2)
            print('hub sitemap lastmod updated')
    if APPLY:
        io.open(HUB, 'w', encoding='utf8').write(h)

if APPLY:
    print('sitemap lastmod updated:', touch_sitemap(list(P.keys())))
