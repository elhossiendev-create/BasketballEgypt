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
OG = SITE + '/img/zamalek-super-cup-champion-2026-12-14-og.jpg'
IMG = SITE + '/img/zamalek-super-cup-champion-2026-12-14.jpg'

FR_T = 'Zamalek bat Al Ahly 100-76 et remporte la Super Coupe d’Égypte de basket 2026/2027'
FR_D = ('Zamalek remporte la Super Coupe d’Égypte de basket 2026/2027 en battant Al Ahly 100-76 le 14 décembre 2026 : '
        'le score, le détail des quart-temps, les meilleurs marqueurs et les confrontations précédentes. Victoire en Super Coupe pour Zamalek.')
FR_K = ('Zamalek champion Super Coupe, victoire en Super Coupe, Super Coupe d’Égypte basket, Al Ahly Zamalek, 100-76, résultat Al Ahly Zamalek, '
        'basket égyptien, Ahmed Sami, Pierre Jackson, Egyptian Basketball Super Cup')

BODY = (
 '<p>La Super Coupe d’Égypte de basket-ball masculin, saison 2026/2027, a opposé Al Ahly et Zamalek le lundi 14 décembre 2026 '
 'dans la grande salle du complexe Dr Hassan Mostafa, à 6 Octobre, devant 650 supporters de chaque club.</p>'
 '<p><img src="../../img/zamalek-super-cup-trophy-2026-12-14.jpg" alt="Les joueurs de Zamalek célèbrent avec le trophée de la Super Coupe d’Égypte 2026/2027" style="max-height:460px;width:100%;object-fit:cover"></p>'
 '<p>Zamalek a été sacré champion de la Super Coupe d’Égypte après une large victoire 100-76 sur son rival Al Ahly, '
 'un écart de 24 points dans une finale où les Chevaliers blancs ont imposé leur contrôle.</p>'
 '<p>Zamalek a démarré fort et menait 25-15 à la fin du premier quart-temps, puis a porté un coup dur dans le deuxième '
 'pour rejoindre la pause à 52-27. Al Ahly a réduit l’écart dans le troisième quart-temps, terminé 69-51 pour Zamalek, '
 'avant que Zamalek explose offensivement dans le dernier quart avec 31 points pour sceller le titre.</p>'
 '<p>Ahmed Sami a été le meilleur marqueur des deux équipes avec 22 points, et l’Américain Pierre Jackson a ajouté 14 points.</p>'
 '<p>Al Ahly a souffert des pertes de balle et des fautes personnelles et a été maladroit à trois points, avec seulement '
 '5 réussites sur 31 tentatives. L’amélioration de son Américain Justin Wright dans le dernier quart n’a pas suffi.</p>'
 '<p>Félicitations à Zamalek et à ses supporters.</p>'
 '<h2>Le détail des quatre quart-temps</h2>'
 '<table><thead><tr><th>Quart-temps</th><th>Zamalek</th><th>Al Ahly</th><th>Écart</th></tr></thead><tbody>'
 '<tr><td>1er</td><td>25</td><td>15</td><td>+10 Zamalek</td></tr>'
 '<tr><td>2e</td><td>27</td><td>12</td><td>+15 Zamalek</td></tr>'
 '<tr><td>3e</td><td>17</td><td>24</td><td>+7 Al Ahly</td></tr>'
 '<tr><td>4e</td><td>31</td><td>25</td><td>+6 Zamalek</td></tr>'
 '<tr><td><b>Total</b></td><td><b>100</b></td><td><b>76</b></td><td><b>+24 Zamalek</b></td></tr></tbody></table>'
 '<p>Score cumulé à la fin de chaque quart-temps : 25-15, puis 52-27, puis 69-51, et enfin 100-76. '
 'Zamalek menait à la fin des quatre quart-temps. Sa meilleure mi-temps fut la première avec 52 points contre 27, '
 'et le meilleur quart-temps d’Al Ahly fut le troisième avec 24 points, le seul qu’il a gagné (+7), sans changer le cours du match.</p>'
 '<p><img src="../../img/zamalek-super-cup-q4-2026-12-14.jpg" alt="Capture du quatrième quart-temps à 2:52 avec Zamalek 89 - Al Ahly 66" style="max-height:460px;width:100%;object-fit:cover"></p>'
 '<h2>Les chiffres du match</h2><ul>'
 '<li>Meilleur marqueur des deux équipes : Ahmed Sami (Zamalek) avec 22 points.</li>'
 '<li>L’Américain Pierre Jackson (Zamalek) a marqué 14 points.</li>'
 '<li>Al Ahly n’a réussi que 5 tirs à trois points sur 31 tentatives.</li>'
 '<li>Al Ahly a souffert des pertes de balle et des fautes personnelles.</li>'
 '<li>L’Américain d’Al Ahly Justin Wright a mieux joué dans le dernier quart, sans pouvoir renverser le match.</li></ul>'
 '<p>Aucun autre chiffre (rebonds, nombre de pertes de balle) n’était disponible dans les sources, et aucun chiffre n’a été ajouté.</p>'
 '<h2>Les confrontations précédentes entre les deux clubs</h2>'
 '<p>D’après les archives du site :</p>'
 '<table><thead><tr><th>Date</th><th>Compétition</th><th>Résultat</th></tr></thead><tbody>'
 '<tr><td>Lundi 26 janvier 2026</td><td>Super League (11e journée)</td><td>Al Ahly 89-88 Zamalek</td></tr>'
 '<tr><td>Vendredi 17 avril 2026</td><td>Coupe d’Égypte, demi-finale</td><td>Zamalek 71-60 Al Ahly</td></tr>'
 '<tr><td>Lundi 26 octobre 2026</td><td>Ligue Murtabit, quart de finale aller</td><td>Al Ahly 89-77 Zamalek</td></tr>'
 '<tr><td>Vendredi 6 novembre 2026</td><td>Ligue Murtabit, quart de finale retour</td><td>Al Ahly 78-61 Zamalek</td></tr>'
 '<tr><td>Lundi 14 décembre 2026</td><td>Super Coupe d’Égypte</td><td>Zamalek 100-76 Al Ahly</td></tr></tbody></table>'
 '<h2>Pourquoi cette victoire est une surprise</h2>'
 '<p>Les archives montrent qu’Al Ahly avait gagné 3 des 4 confrontations de 2026 avant la Super Coupe, et les deux '
 'dernières avec 12 points d’écart en octobre et 17 points en novembre. Le plus grand écart de la série avant la Super Coupe '
 'était de 17 points pour Al Ahly, et la plus large victoire de Zamalek était de 11 points en demi-finale de la Coupe d’Égypte.</p>'
 '<p>La victoire de Zamalek par 24 points est le plus grand écart de toutes les confrontations documentées entre les deux clubs '
 'en 2026, et c’est la première fois dans cette série que Zamalek marque 100 points en un match contre Al Ahly '
 '(son meilleur total précédent était 88 en janvier 2026). C’est ce qui rend la victoire surprenante par son ampleur, '
 'et non par le simple fait d’un succès sur un match.</p>'
 '<h2>Le sacre</h2>'
 '<p>Avec cette victoire, Zamalek ouvre la saison 2026/2027 par la Super Coupe d’Égypte masculine, un titre de plus '
 'aux dépens de son rival historique dans un match qu’il a dominé largement. Al Ahly retient la leçon : '
 'pertes de balle et adresse à trois points restent ses deux chantiers pour la suite de la saison.</p>'
 '<p><b>À voir aussi :</b> <a href="../../p/m-2907.html">la fiche du match Al Ahly 76 - 100 Zamalek</a> | '
 '<a href="../../p/al-ahly-vs-zamalek-basketball.html">la page de la Super Coupe (hommes)</a> | '
 '<a href="../../p/st-126.html">l’étape de la Super Coupe</a></p>'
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
