# -*- coding: utf-8 -*-
"""Publish the Gezira 111-108 Ahly (double OT) story in Arabic, English and French.

The Arabic body is the owner's own text plus the 5th-8th section he asked for; English and French
are full translations of the same text. Pages are cloned from an existing news shell so the site
chrome, share row and analytics stay identical.
Usage: gezira_ahly_news_2026_12_19.py [ROOT]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'news-gezira-ahly-111-108-2026-12-19'
IMG = 'gezira-ahly-111-108-2026-12-19'

CFG = {
 'ar': dict(shell='p/news-wbla-sf-ferroviario-final-2026-12-19.html', out='p/%s.html' % SLUG, body='/tmp/news2/ar.html',
   title='الجزيرة يقتنص قمة الإثارة من الأهلي.. ١١١–١٠٨ بعد وقتين إضافيين',
   desc='الجزيرة يهزم الأهلي ١١١–١٠٨ بعد وقتين إضافيين ويتصدر الدورة المجمعة الأولى لمنطقة القاهرة تحت ٢٠ سنة أولاد، وبتروجيت يتصدر مجموعة المراكز ٥–٨.',
   alt='كارت مباراة الجزيرة × الأهلي ١١١–١٠٨ — الدورة المجمعة الأولى منطقة القاهرة تحت ٢٠ سنة أولاد',
   canon='https://egybasketball.com/p/%s.html' % SLUG),
 'en': dict(shell='en/p/en-news-wbla-sf-ferroviario-final-2026-12-19.html', out='en/p/en-%s.html' % SLUG, body='/tmp/news2/en.html',
   title='Gezira snatch the thriller from Ahly 111-108 after double overtime',
   desc='Gezira beat Ahly 111-108 after two overtimes to top the first round-robin of the Cairo U20 boys championship; Petrojet lead the 5th-8th group.',
   alt='Gezira v Ahly 111-108 card - Cairo U20 boys first round-robin',
   canon='https://egybasketball.com/en/p/en-%s.html' % SLUG),
 'fr': dict(shell='en/p/en-news-wbla-sf-ferroviario-final-2026-12-19.html', out='fr/p/fr-%s.html' % SLUG, body='/tmp/news2/fr.html',
   title='Gezira arrache le thriller à Ahly 111-108 après deux prolongations',
   desc="Gezira a battu Ahly 111-108 après deux prolongations et termine en tête du premier tournoi du championnat du Caire des moins de 20 ans ; Petrojet mène le groupe des 5e-8e places.",
   alt='Affiche Gezira - Ahly 111-108 - premier tournoi, moins de 20 ans, région du Caire',
   canon='https://egybasketball.com/fr/p/fr-%s.html' % SLUG),
}

CANON = {l: c['canon'] for l, c in CFG.items()}
HERO = 'https://egybasketball.com/img/%s-hero.png' % IMG
OLD_IMG = ('https://egybasketball.com/img/wbla-sf-ferroviario-og.png',
           'https://egybasketball.com/img/wbla-sf-ferroviario-og.jpg')
OLD_PAGE = ('https://egybasketball.com/p/news-wbla-sf-ferroviario-final-2026-12-19.html',
            'https://egybasketball.com/en/p/en-news-wbla-sf-ferroviario-final-2026-12-19.html')

def finalize(s, lang, cfg):
    """Strip every shell leftover that still points at the WBLA story: og/twitter image,
    page URLs in hreflang and JSON-LD, plus JSON-LD headline/description/language."""
    import json
    for u in OLD_IMG:
        s = s.replace(u, HERO)
    s = s.replace(OLD_PAGE[0], CANON['ar']).replace(OLD_PAGE[1], CANON['en'])
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (k, v) for k, v in
                  (('ar', CANON['ar']), ('en', CANON['en']), ('fr', CANON['fr']), ('x-default', CANON['ar'])))
    s = re.sub(r'(?:<link rel="alternate" hreflang="[a-z-]+" href="[^"]*">\s*)+', alt, s)
    s = re.sub(r"content='[0-9]+' property='og:image:(width|height)'",
               lambda m: "content='%d' property='og:image:%s'" % (1200 if m.group(1) == 'width' else 630, m.group(1)), s)
    s = re.sub(r'property="og:image:(width|height)" content="[0-9]+"',
               lambda m: 'property="og:image:%s" content="%d"' % (m.group(1), 1200 if m.group(1) == 'width' else 630), s)
    def fix_ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if d.get('@type') == 'BreadcrumbList':
            for it in d.get('itemListElement', []):
                if it.get('item') in (CANON['ar'], CANON['en']):
                    it['name'] = cfg['title']
                    it['item'] = cfg['canon']
        elif d.get('@type') == 'NewsArticle':
            d['mainEntityOfPage'] = {'@type': 'WebPage', '@id': cfg['canon']}
            d['headline'] = cfg['title']
            d['description'] = cfg['desc']
            d['inLanguage'] = lang
        return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, flags=re.S)
    # share-row attributes still carry the shell story's title/description
    s = re.sub(r"data-title='[^']*'", "data-title='%s'" % cfg['title'].replace("'", '&#39;'), s)
    s = re.sub(r"data-desc='[^']*'", "data-desc='%s'" % cfg['desc'].replace("'", '&#39;'), s)
    return s

for lang, cfg in CFG.items():
    src = io.open(os.path.join(ROOT, cfg['shell']), encoding='utf8').read()
    body = io.open(cfg['body'], encoding='utf8').read()
    up = '../../' if lang != 'ar' else '../'
    img = ('<img src="%simg/%s.png" width="1080" height="1350" alt="%s" '
           'style="max-height:520px;width:100%%;object-fit:cover;object-position:top">' % (up, IMG, cfg['alt']))
    s = src
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % cfg['title'], s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content=".*?"', '<meta name="description" content="%s"' % cfg['desc'], s, count=1, flags=re.S)
    s = re.sub(r'<link rel="canonical" href=".*?"', '<link rel="canonical" href="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:url" content=".*?"', 'property="og:url" content="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:title" content=".*?"', 'property="og:title" content="%s"' % cfg['title'], s, count=1)
    s = re.sub(r'property="og:description" content=".*?"', 'property="og:description" content="%s"' % cfg['desc'], s, count=1)
    s = re.sub(r'name="twitter:title" content=".*?"', 'name="twitter:title" content="%s"' % cfg['title'], s, count=1)
    s = re.sub(r'name="twitter:description" content=".*?"', 'name="twitter:description" content="%s"' % cfg['desc'], s, count=1)
    s = re.sub(r'property="og:image" content="[^"]*"', 'property="og:image" content="https://egybasketball.com/img/%s-hero.png"' % IMG, s, count=1)
    if lang == 'fr':
        s = s.replace("<html dir='ltr' lang='en'", "<html dir='ltr' lang='fr'").replace('<html lang="en"', '<html lang="fr"')
    i = s.index("<div class='post-body")
    j = s.index('post-footer', i)
    j = s.rindex('<div', i, j)
    s = s[:i] + "<div class='post-body entry-content float-container'><div class=\"nw\">" + img + body + "</div>" + s[j:]
    s = finalize(s, lang, cfg)
    out = os.path.join(ROOT, cfg['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, 'w', encoding='utf8').write(s)
    print('written', cfg['out'], len(s))

