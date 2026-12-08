# -*- coding: utf-8 -*-
"""SEO pass: fill missing/incorrect head tags on every page (AR + EN), fix redirect stubs,
add hreflang pairs where a real counterpart exists, and register indexable pages in the 5 sitemaps.
Idempotent: only adds what is missing, never rewrites an existing good value, never touches
robots.txt, never builds a single sitemap.xml.
Usage: seo_pass.py ROOT [--dry] [--no-sitemap]
"""
import re, os, sys, glob, html, json, sqlite3

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0]
DRY = '--dry' in sys.argv
NO_SITEMAP = '--no-sitemap' in sys.argv
B = 'https://egybasketball.com/'
DEFAULT_OG = 'img/og-default.jpg'
DB = '/tmp/central/multi_v3.db'

E = html.escape


def esc(s):
    return E(s, True)


def side_of(rel):
    if rel.startswith('en/'):
        return 'en'
    return 'ar'


def url_of(rel):
    return B + rel.replace(' ', '%20')


def counterpart(rel):
    """ar <-> en counterpart path that exists on disk, else None"""
    cands = []
    d, fn = os.path.split(rel)
    if rel.startswith('p/'):
        cands = ['en/p/en-' + fn]
    elif rel.startswith('en/p/en-'):
        cands = ['p/' + fn[3:]]
    elif rel.startswith('en/p/'):
        cands = ['p/' + fn]
    elif rel == 'index.html':
        cands = ['en/index.html']
    elif rel == 'en/index.html':
        cands = ['index.html']
    for c in cands:
        if os.path.exists(os.path.join(ROOT, c)):
            return c
    return None


def first_para(s):
    body = s[s.find('<body'):] if '<body' in s else s
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body, flags=re.S)
    for m in re.finditer(r'<p[^>]*>(.*?)</p>', body, re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        t = re.sub(r'\s+', ' ', t)
        if len(t) >= 60:
            return t
    return ''


def clip(t, n=155):
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n:
        return t
    cut = t[:n]
    sp = cut.rfind(' ')
    return (cut[:sp] if sp > 80 else cut).rstrip('،,.;') + '…'


def has(s, pattern):
    return re.search(pattern, s, re.I) is not None


def run():
    conn = sqlite3.connect(DB)
    en_names = {}
    for kind, i, na, ne in conn.execute('select kind,id,name_ar,name_en from names_en'):
        if na and ne:
            en_names.setdefault(na.strip(), ne.strip())
    files = sorted(glob.glob(os.path.join(ROOT, 'p', '*.html'))) + \
            sorted(glob.glob(os.path.join(ROOT, 'en', 'p', '*.html'))) + \
            sorted(glob.glob(os.path.join(ROOT, '*.html')))
    stats = dict(pages=0, changed=0, site_name=0, locale=0, otype=0, ogtitle=0, ogdesc=0, ogurl=0,
                 ogimage=0, twitter=0, canonical=0, desc=0, hreflang=0, noindex_stub=0, entitle=0)
    for f in files:
        rel = os.path.relpath(f, ROOT)
        if rel.startswith('en/p/en-c-') or rel in ('404.html',):
            pass
        s = open(f, encoding='utf8', errors='replace').read()
        if '<head' not in s:
            continue
        stats['pages'] += 1
        side = side_of(rel)
        orig = s
        add = []
        title_m = re.search(r'<title>(.*?)</title>', s, re.S)
        title = html.unescape(title_m.group(1)).strip() if title_m else ''
        bare = re.sub(r'\s*\|\s*Egy Basketball\s*$', '', title).strip()
        # --- English venue pages carry an Arabic title: rebuild in English
        if side == 'en' and re.search(r'[\u0600-\u06FF]', title) and re.match(r'^en/p/en-v-', rel):
            arname = bare.split(':')[0].strip()
            en = en_names.get(arname)
            if en:
                newt = '%s: basketball venue in Egypt — matches and location' % en
                s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % esc(newt), s, count=1, flags=re.S)
                for prop in ('og:title', 'twitter:title'):
                    s = re.sub(r'(<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*' % re.escape(prop),
                               lambda m: m.group(1) + esc(newt), s, count=1)
                title = newt + ' | Egy Basketball'; bare = newt
                stats['entitle'] += 1
        # --- canonical
        if not has(s, r'rel=["\']canonical["\']'):
            add.append('<link rel="canonical" href="%s">' % url_of(rel))
            stats['canonical'] += 1
        # --- description
        if not has(s, r'name=["\']description["\']'):
            d = clip(first_para(s) or bare)
            if d:
                add.append('<meta name="description" content="%s">' % esc(d))
                stats['desc'] += 1
        can = re.search(r'rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', s)
        canon = can.group(1) if can else url_of(rel)
        dm = re.search(r'name=["\']description["\'][^>]*content=["\']([^"\']*)', s)
        desc = html.unescape(dm.group(1)) if dm else clip(first_para(s) or bare)
        # --- Open Graph
        if not has(s, r'og:site_name'):
            add.append('<meta property="og:site_name" content="Egy Basketball">'); stats['site_name'] += 1
        if not has(s, r'og:locale'):
            add.append('<meta property="og:locale" content="%s">' % ('en_US' if side == 'en' else 'ar_EG')); stats['locale'] += 1
        if not has(s, r'og:type'):
            otype = 'article' if re.search(r'/(news-|m-\d+)', rel) else 'website'
            add.append('<meta property="og:type" content="%s">' % otype); stats['otype'] += 1
        if not has(s, r'og:title'):
            add.append('<meta property="og:title" content="%s">' % esc(bare)); stats['ogtitle'] += 1
        if not has(s, r'og:description'):
            add.append('<meta property="og:description" content="%s">' % esc(desc)); stats['ogdesc'] += 1
        if not has(s, r'og:url'):
            add.append('<meta property="og:url" content="%s">' % esc(canon)); stats['ogurl'] += 1
        if not has(s, r'og:image'):
            add.append('<meta property="og:image" content="%s%s">' % (B, DEFAULT_OG))
            add.append('<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
            add.append('<meta property="og:image:alt" content="%s">' % esc(bare))
            stats['ogimage'] += 1
        else:
            om = re.search(r'og:image["\'][^>]*content=["\']([^"\']+)', s)
            oimg = om.group(1) if om else ''
            if oimg and not oimg.startswith('http'):
                s = s.replace(oimg, B + oimg.lstrip('./'), 1)
        # --- Twitter
        tw = []
        if not has(s, r'name=["\']twitter:card["\']'):
            tw.append('<meta name="twitter:card" content="summary_large_image">')
        if not has(s, r'name=["\']twitter:title["\']'):
            tw.append('<meta name="twitter:title" content="%s">' % esc(bare))
        if not has(s, r'name=["\']twitter:description["\']'):
            tw.append('<meta name="twitter:description" content="%s">' % esc(desc))
        if not has(s, r'name=["\']twitter:image["\']'):
            om = re.search(r'og:image["\'][^>]*content=["\']([^"\']+)', s)
            tw.append('<meta name="twitter:image" content="%s">' % esc(om.group(1) if om else B + DEFAULT_OG))
        if tw:
            add += tw
            stats['twitter'] += 1
        # --- hreflang pair
        if not has(s, r'hreflang='):
            cp = counterpart(rel)
            if cp:
                a, e = (rel, cp) if side == 'ar' else (cp, rel)
                add.append('<link rel="alternate" hreflang="ar-EG" href="%s">' % url_of(a))
                add.append('<link rel="alternate" hreflang="en" href="%s">' % url_of(e))
                add.append('<link rel="alternate" hreflang="x-default" href="%s">' % url_of(a))
                stats['hreflang'] += 1
        # --- redirect stub -> noindex
        if 'location.replace(' in s and len(s) < 6000 and not has(s, r'noindex'):
            add.append('<meta name="robots" content="noindex,follow">')
            stats['noindex_stub'] += 1
        if add:
            block = '<!--seo-pass-->' + ''.join(add) + '\n'
            s = s.replace('</head>', block + '</head>', 1)
        if s != orig:
            stats['changed'] += 1
            if not DRY:
                open(f, 'w', encoding='utf8').write(s)
    print(json.dumps(stats, ensure_ascii=False))
    if NO_SITEMAP or DRY:
        return
    # ---- sitemaps: register indexable pages that are missing, into the existing 5 files
    maps = {k: os.path.join(ROOT, 'sitemap-%s.xml' % k) for k in ('pages', 'matches', 'teams', 'players', 'news')}
    have = {}
    for k, p in maps.items():
        have[k] = set(re.findall(r'<loc>https://egybasketball\.com/([^<]+)</loc>', open(p, encoding='utf8').read()))
    allhave = set().union(*have.values())
    add = {k: [] for k in maps}
    for f in files:
        rel = os.path.relpath(f, ROOT)
        if rel in allhave:
            continue
        s = open(f, encoding='utf8', errors='replace').read()
        if has(s, r'name=["\']robots["\'][^>]*noindex'):
            continue
        if 'location.replace(' in s and len(s) < 6000:
            continue
        fn = os.path.basename(rel)
        if fn.startswith('m-'):
            k = 'matches'
        elif fn.startswith('t-'):
            k = 'teams'
        elif fn.startswith('gb-'):
            k = 'players'
        elif fn.startswith('news-'):
            k = 'news'
        else:
            k = 'pages'
        add[k].append(rel)
    for k, rels in add.items():
        if not rels:
            continue
        p = maps[k]
        s = open(p, encoding='utf8').read()
        ins = ''.join('<url><loc>%s</loc><lastmod>2026-12-08</lastmod></url>\n' % url_of(r) for r in rels)
        s = s.replace('</urlset>', ins + '</urlset>', 1)
        open(p, 'w', encoding='utf8').write(s)
        print('sitemap-%s.xml += %d' % (k, len(rels)))


run()
