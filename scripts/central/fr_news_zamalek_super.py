# -*- coding: utf-8 -*-
"""French twin of the Zamalek Super Cup article, plus the three-language hreflang set
(ar / en / fr / x-default) on all three pages and the sitemap-news entries.
Builds fr/p/fr-actualite-zamalek-super-coupe-2026-12-14.html from the French shell
fr/p/wbla-2026.html and a minimal French news index fr/p/actualites.html.
Idempotent. Usage: ROOT"""
import html, json, re, sys

R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
AR = SITE + '/p/news-zamalek-super-cup-champion-2026-12-14.html'
EN = SITE + '/en/p/en-news-zamalek-super-cup-champion-2026-12-14.html'
FR = SITE + '/fr/p/fr-actualite-zamalek-super-coupe-2026-12-14.html'
OG = SITE + '/img/zamalek-super-cup-trophy-og.jpg'
IMG = SITE + '/img/zamalek-super-cup-champion-2026-12-14.jpg'

FR_T = 'Zamalek bat Al Ahly 100-76 et remporte la Super Coupe d’Égypte de basket 2026/2027'
FR_D = ('Zamalek remporte la Super Coupe d’Égypte de basket 2026/2027 en battant Al Ahly 100-76 le 14 décembre 2026 : '
        'le score, le détail des quart-temps, les meilleurs marqueurs et les confrontations précédentes. Victoire en Super Coupe pour Zamalek.')
FR_K = ('Zamalek champion Super Coupe, victoire en Super Coupe, Super Coupe d’Égypte basket, Al Ahly Zamalek, 100-76, résultat Al Ahly Zamalek, '
        'basket égyptien, Ahmed Sami, Pierre Jackson, Egyptian Basketball Super Cup')

BODY = (
 '<p style="font-size:18px;font-weight:900;color:#1B2A41;margin:10px 0 4px">Les Chevaliers blancs remportent le sommet de 24 points</p>'
 '<p>Zamalek a été sacré champion de la Super Coupe d’Égypte de basket-ball masculin, saison 2026/2027, après une large victoire 100-76 '
 'sur son rival Al Ahly, le lundi 14 décembre au soir, dans la grande salle du complexe Dr Hassan Mostafa à 6 Octobre, '
 'devant 650 supporters de chaque club.</p>'
 '<p><img src="../../img/zamalek-super-cup-trophy-2026-12-14.jpg" alt="Les joueurs de Zamalek célèbrent avec le trophée de la Super Coupe d’Égypte 2026/2027" style="max-height:460px;width:100%;object-fit:cover"></p>'
 '<h2>Le contrôle dès le début</h2>'
 '<p>Zamalek est entré dans le match avec force et a terminé le premier quart-temps en tête 25-15, puis a porté son coup le plus fort '
 'dans le deuxième quart-temps, gagné 27-12, pour rejoindre la pause avec une avance confortable de 52-27.</p>'
 '<p>Al Ahly a tenté de revenir dans le troisième quart-temps et l’a gagné 24-17, mais Zamalek a conservé une grande avance à 69-51, '
 'avant de marquer 31 points dans le dernier quart-temps pour sceller le titre.</p>'
 '<p><img src="../../img/zamalek-super-cup-q4-2026-12-14.jpg" alt="Capture du quatrième quart-temps à 2:52 avec Zamalek 89 - Al Ahly 66" style="max-height:460px;width:100%;object-fit:cover"></p>'
 '<h2>Les stars du match</h2>'
 '<p>Ahmed Sami a dominé le classement des marqueurs des deux équipes avec 22 points, et l’Américain Pierre Jackson a ajouté 14 points.</p>'
 '<p>De son côté, Al Ahly a souffert des pertes de balle et des fautes personnelles, et a manqué de réussite à trois points '
 'avec seulement 5 tirs réussis sur 31 tentatives. L’amélioration de son Américain Justin Wright dans le dernier quart '
 'n’a pas suffi à sauver la situation.</p>'
 '<h2>Une victoire qui renverse la tendance</h2>'
 '<p>Cette victoire intervient alors qu’Al Ahly avait l’avantage avec trois succès en quatre confrontations en 2026, '
 'dont les deux derniers matchs. L’écart de 24 points est le plus large des confrontations documentées entre les deux clubs cette année, '
 'et Zamalek a atteint la barre des 100 points face à son rival pour la première fois dans cette série.</p>'
 '<p>Zamalek ajoute ainsi la Super Coupe à son palmarès aux dépens de son rival historique, tandis qu’Al Ahly doit revoir sa copie, '
 'notamment dans la conservation du ballon et l’adresse à longue distance.</p>'
 '<p class="dt">Préparé par : Elhossien Mahmoud Mohamed</p>'
 '<p class="ht">#ZamalekChampion #SuperCoupe #AhlyZamalek #BasketEgyptien #SuperCoupe2026 #EgyptBasketball</p>'
 '<p><b>À voir aussi :</b> <a href="../../p/m-2907.html">la fiche du match Al Ahly 76 - 100 Zamalek</a> | '
 '<a href="../../p/al-ahly-vs-zamalek-basketball.html">la page de la Super Coupe (hommes)</a> | '
 '<a href="../../p/st-126.html">l’étape de la Super Coupe</a></p>'
 '<p class="src">Source : texte du propriétaire du site.</p>'
)

TAGS = ('<!--FRTAGS--><p class="tags" style="direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700">'
        '#الزمالك_بطل_السوبر #كأس_السوبر #الأهلي_الزمالك #كرة_السلة_المصرية #SuperCup #EgyptBasketball</p>'
        '<p class="tags-en" style="direction:ltr;text-align:left;font-size:14px;color:#E8590C;font-weight:700">'
        '#ZamalekChampions #SuperCup #AhlyZamalek #EgyptianBasketball #SuperCup2026 #EgyptBasketball</p>'
        '<p class="tags-fr" style="direction:ltr;text-align:left;font-size:14px;color:#E8590C;font-weight:700">'
        '#ZamalekChampion #SuperCoupe #AhlyZamalek #BasketEgyptien #SuperCoupe2026 #EgyptBasketball</p><!--/FRTAGS-->')


def ld():
    return json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                       "mainEntityOfPage": {"@type": "WebPage", "@id": FR},
                       "headline": FR_T[:110], "description": FR_D, "image": [OG, IMG],
                       "datePublished": "2026-12-14T21:00:00+02:00",
                       "dateModified": "2026-12-14T21:00:00+02:00", "inLanguage": "fr",
                       "articleSection": "Super Coupe",
                       "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                       "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/",
                                     "logo": {"@type": "ImageObject", "url": SITE + "/img/logo-b-64.png"}}},
                      ensure_ascii=False)


def build_fr():
    shell = open(R + '/fr/p/wbla-2026.html', encoding='utf8').read()
    i = shell.find('<h1')
    j = shell.find('<!--FRTAGS-->')
    head = shell[:i]
    tail = shell[j:]
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | Egy Basketball</title>' % html.escape(FR_T), head, count=1, flags=re.S)
    head = re.sub(r'<link data-seo="1" rel="canonical"[^>]*>', '<link data-seo="1" rel="canonical" href="%s">' % FR, head, count=1)
    head = re.sub(r'<meta[^>]*name=["\']description["\'][^>]*>', '', head)
    head = re.sub(r'<meta[^>]*property=["\']og:(title|description|url|image)["\'][^>]*>', '', head)
    head = re.sub(r'<meta[^>]*name=["\']twitter:(title|description|image)["\'][^>]*>', '', head)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', head)
    head = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', head, flags=re.S)
    metas = ('<meta name="description" content="%s"><meta name="keywords" content="%s">'
             '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
             '<meta property="og:type" content="article"><meta property="og:url" content="%s">'
             '<meta property="og:image" content="%s"><meta property="og:locale" content="fr_FR">'
             '<meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">'
             '<meta name="twitter:image" content="%s">'
             % (html.escape(FR_D, quote=True), html.escape(FR_K, quote=True), html.escape(FR_T, quote=True),
                html.escape(FR_D, quote=True), FR, OG, html.escape(FR_T, quote=True),
                html.escape(FR_D, quote=True), OG))
    langs = ('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
             '<link rel="alternate" hreflang="fr" href="%s"/><link rel="alternate" hreflang="x-default" href="%s"/>'
             % (AR, EN, FR, AR))
    head = head.replace('</head>', metas + langs + '<script type="application/ld+json">%s</script></head>' % ld(), 1)
    h1 = '<h1>%s</h1><p class="sub2" style="margin:4px 0 14px;font-weight:800;color:#1B2A41">%s</p>' % (
        html.escape(FR_T), 'Victoire en Super Coupe pour Zamalek <bdi>100-76</bdi>')
    page = head + h1 + BODY + tail
    open(R + '/fr/p/fr-actualite-zamalek-super-coupe-2026-12-14.html', 'w', encoding='utf8').write(page)


def langs_on(path):
    s = open(path, encoding='utf8').read()
    s = re.sub(r'<link rel="alternate" hreflang="(ar|en|fr|x-default)"[^>]*>', '', s)
    pair = ('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
            '<link rel="alternate" hreflang="fr" href="%s"/><link rel="alternate" hreflang="x-default" href="%s"/>'
            % (AR, EN, FR, AR))
    s = s.replace('</head>', pair + '</head>', 1)
    open(path, 'w', encoding='utf8').write(s)


def fr_index():
    p = R + '/fr/p/actualites.html'
    shell = open(R + '/fr/p/wbla-2026.html', encoding='utf8').read()
    i = shell.find('<h1')
    j = shell.find('<!--FRTAGS-->')
    head = shell[:i]
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>Actualités du basket égyptien | Egy Basketball</title>', head, count=1, flags=re.S)
    head = re.sub(r'<link data-seo="1" rel="canonical"[^>]*>', '<link data-seo="1" rel="canonical" href="%s/fr/p/actualites.html">' % SITE, head, count=1)
    head = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', head, flags=re.S)
    card = ('<div class="nw" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:12px 14px;margin:0 0 12px">'
            '<small>14 décembre 2026</small><h3><a href="fr-actualite-zamalek-super-coupe-2026-12-14.html">%s</a></h3>'
            '<p>%s</p></div>' % (html.escape(FR_T), html.escape(FR_D)))
    body = ('<h1>Actualités</h1><p class="sub2" style="margin:4px 0 14px">Les dernières nouvelles du basket égyptien.</p>'
            + card + '<p><a href="../../p/news.html">Toutes les actualités en arabe</a></p>')
    open(p, 'w', encoding='utf8').write(head + body + shell[j:])


def sitemap():
    p = R + '/sitemap-news.xml'
    s = open(p, encoding='utf8').read()
    today = '2026-12-14'
    entry = ('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.8</priority>'
             '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="fr" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>'
             % (AR, today, AR, EN, FR, AR))
    if FR in s:
        return
    s = re.sub(r'<url><loc>%s</loc>.*?</url>' % re.escape(AR), lambda m: entry, s, count=1, flags=re.S)
    if FR not in s:
        s = s.replace('</urlset>', entry + '</urlset>', 1)
    open(p, 'w', encoding='utf8').write(s)


build_fr()
langs_on(R + '/p/news-zamalek-super-cup-champion-2026-12-14.html')
langs_on(R + '/en/p/en-news-zamalek-super-cup-champion-2026-12-14.html')
langs_on(R + '/fr/p/fr-actualite-zamalek-super-coupe-2026-12-14.html')
fr_index()
sitemap()
print('FR page + hreflang + fr news index + sitemap done')
