# -*- coding: utf-8 -*-
"""Link the three language versions of the WBLA pages: ar/en/fr hreflang plus a
AR | EN | FR switcher under the H1 (owner via Main, 2026-12-14). Idempotent.
Usage: fr_wbla_links.py ROOT [--dry]
"""
import io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
B = 'https://egybasketball.com'
CLUBS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']

PAIRS = [('p/wbla-2026.html', 'en/p/en-wbla-2026.html', 'fr/p/wbla-2026.html', 'البطولة'),
         ('p/wbla-2026-results.html', 'en/p/en-wbla-2026-results.html', 'fr/p/wbla-2026-resultats.html', 'النتايج')]
for c in CLUBS:
    PAIRS.append(('p/wbla-club-%s.html' % c['slug'], 'en/p/wbla-team-%s.html' % c['team_id'],
                  'fr/p/equipe-%s.html' % c['slug'], c['ar']))

changed = 0
for ar, en, fr, label in PAIRS:
    urls = {'ar': B + '/' + ar, 'en': B + '/' + en, 'fr': B + '/' + fr}
    for lang, rel in (('ar', ar), ('en', en), ('fr', fr)):
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf8').read()
        o = s
        # hreflang trio
        for l, u in urls.items():
            pat = re.compile(r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % l, re.I)
            link = '<link rel="alternate" hreflang="%s" href="%s"/>' % (l, u)
            if pat.search(s):
                s = pat.sub(link, s, count=1)
            else:
                s = s.replace('</head>', link + '</head>', 1)
        # switcher under the H1
        if '<!--LANGSW-->' in s:
            s = re.sub(r'<!--LANGSW-->.*?<!--/LANGSW-->', '', s, flags=re.S)
        if lang == 'ar':
            sw = ('<!--LANGSW--><p class="langsw" style="font-size:14px;line-height:2;margin:6px 0 12px">'
                  '<b>العربية</b> · <a href="../en/p/%s" hreflang="en" lang="en">English</a> · '
                  '<a href="../fr/p/%s" hreflang="fr" lang="fr">Français</a></p><!--/LANGSW-->') % (
                en.split('/')[-1], fr.split('/')[-1])
        elif lang == 'en':
            sw = ('<!--LANGSW--><p class="langsw" style="font-size:14px;line-height:2;margin:6px 0 12px">'
                  '<a href="../../%s" hreflang="ar" lang="ar">العربية</a> · <b>English</b> · '
                  '<a href="../../%s" hreflang="fr" lang="fr">Français</a></p><!--/LANGSW-->') % (ar, fr)
        else:
            sw = ('<!--LANGSW--><p class="langsw" style="font-size:14px;line-height:2;margin:6px 0 12px">'
                  '<a href="../../%s" hreflang="ar" lang="ar">العربية</a> · '
                  '<a href="../../%s" hreflang="en" lang="en">English</a> · <b>Français</b></p><!--/LANGSW-->') % (ar, en)
        m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
        if m:
            s = s[:m.end()] + sw + s[m.end():]
        if s != o:
            changed += 1
            if not DRY:
                io.open(p, 'w', encoding='utf8').write(s)
print('pages linked:', changed, 'of', len(PAIRS) * 3)

# sitemap
sp = os.path.join(ROOT, 'sitemap-pages.xml')
if os.path.exists(sp):
    s = io.open(sp, encoding='utf8').read()
    add = []
    for rel in ['fr/p/wbla-2026.html', 'fr/p/wbla-2026-resultats.html'] + ['fr/p/equipe-%s.html' % c['slug'] for c in CLUBS]:
        u = B + '/' + rel
        if u not in s:
            add.append('<url><loc>%s</loc><lastmod>2026-12-14</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>' % u)
    if add:
        s = s.replace('</urlset>', ''.join(add) + '</urlset>')
        if not DRY:
            io.open(sp, 'w', encoding='utf8').write(s)
    print('sitemap entries added:', len(add))
