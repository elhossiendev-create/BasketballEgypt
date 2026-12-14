# -*- coding: utf-8 -*-
"""French page for the Mohamed Salim "Soly" article + ar/en/fr hreflang + sitemap-news entry. Usage: ROOT"""
import html, json, re, sys
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
SITE='https://egybasketball.com'
SLUG='mohamed-salim-soly-zamalek-super-cup-2026-12-14'
AR=SITE+'/p/news-%s.html'%SLUG
EN=SITE+'/en/p/en-news-%s.html'%SLUG
FR=SITE+'/fr/p/fr-actualite-%s.html'%SLUG
OG=SITE+'/img/zamalek-super-cup-trophy-og.jpg'
T='Mohamed Salim « Soly » : du projet Telecom Egypt au podium avec Zamalek'
D='Mohamed Salim « Soly » a mené Zamalek au titre de la Super Coupe d’Égypte de basket 2026/2027 après la victoire 100-76 sur Al Ahly : ses années à Telecom Egypt, son travail avec les sélections égyptiennes et son poste chez les U16.'
K='Mohamed Salim Soly, entraîneur Zamalek basket, Super Coupe d’Égypte basket, Telecom Egypt basket, équipe d’Égypte U16, Zamalek basketball coach'
BODY=(
 '<p style="font-size:17px;font-weight:800;color:#1B2A41">Son premier titre avec le Château blanc couronne une carrière d’entraîneur menée entre clubs et sélections nationales</p>'
 '<p>Dans une nouvelle étape de sa carrière, Mohamed Salim « Soly » a conduit l’équipe première de basket de Zamalek au titre de la Super Coupe d’Égypte, après la victoire 100-76 sur Al Ahly : son premier trophée avec le club blanc, et un début d’aventure zamalékite avec une compétition qui compte particulièrement dans son parcours.</p>'
 '<p>Mais arriver sur le podium avec Zamalek n’a pas été l’affaire d’un instant : c’est le fruit d’années de travail et de progression dans l’entraînement, et de plusieurs expériences en club et en sélection en Égypte.</p>'
 '<h2>Dix ans de travail et la construction du projet Telecom Egypt</h2>'
 '<p>L’expérience de Mohamed Salim à Telecom Egypt est l’une des étapes les plus marquantes de sa carrière : il est resté lié au club pendant environ dix ans, d’abord comme entraîneur adjoint au sein du staff technique avant de prendre la direction technique de l’équipe.</p>'
 '<p>Au sein du staff, il a contribué à la quatrième place de l’équipe dans le championnat égyptien et à deux troisièmes places en Coupe d’Égypte.</p>'
 '<p>Devenu entraîneur principal, il a mené Telecom Egypt à deux titres de la région du Caire, à une troisième place en championnat et à la finale de la Coupe d’Égypte, terminée à la deuxième place : un résultat historique pour le club.</p>'
 '<p>Ces résultats n’étaient pas des succès d’une seule saison : ils reflétaient un projet visant à bâtir une équipe capable de rivaliser avec les grands clubs et de s’imposer comme une formation influente du basket égyptien.</p>'
 '<h2>Une expérience internationale avec la sélection égyptienne</h2>'
 '<p>L’expérience de Soly s’est étendue aux sélections nationales : il a été entraîneur adjoint du staff de l’équipe première d’Égypte et a participé avec elle à la Coupe du monde de basket et à l’AfroBasket.</p>'
 '<p>Il a également été entraîneur général de la sélection égyptienne sacrée championne arabe, combinant expérience des clubs et travail au sein des staffs nationaux.</p>'
 '<p>Ces expériences lui donnent une connaissance variée des différents niveaux de compétition et du travail dans un cadre technique visant à représenter le basket égyptien à l’international.</p>'
 '<h2>Zamalek : un nouveau défi et de grandes ambitions</h2>'
 '<p>En juillet 2026, Zamalek a annoncé la nomination de Mohamed Salim comme entraîneur principal de l’équipe première de basket pour la saison 2026/2027, en succession de Wael Badr.</p>'
 '<p>Le choix est venu après sa saison avec Telecom Egypt, marquée par une finale de Coupe d’Égypte et une place parmi les premiers du championnat.</p>'
 '<p>La nouvelle mission était un test important pour sa carrière, avec la direction de l’un des plus grands clubs de basket égyptiens et les ambitions des supporters qui l’accompagnent.</p>'
 '<h2>De Zamalek à la sélection égyptienne U16</h2>'
 '<p>En septembre 2026, la Fédération égyptienne de basket lui a confié le poste d’entraîneur principal de la sélection U16 garçons.</p>'
 '<p>Le staff comprend Mohamed Ashraf Tawfik et Moamen Abu El-Enein comme entraîneurs et Ibrahim Abu Khadra comme responsable du développement de la performance.</p>'
 '<p>Cette nomination ajoute une nouvelle dimension à son parcours : diriger un club ambitieux tout en participant à la préparation d’une nouvelle génération de joueurs égyptiens.</p>'
 '<h2>La Super Coupe : premier fruit du parcours blanc</h2>'
 '<p>La Super Coupe a été le premier titre de Soly avec Zamalek, après un match solide face à Al Ahly : supériorité dès le début, 52-27 à la pause et une victoire finale de 24 points d’écart.</p>'
 '<p>Avec ce titre, Soly ajoute un trophée à son palmarès et ouvre un nouveau chapitre avec le Château blanc.</p>'
 '<p>Des années à Telecom Egypt au travail avec l’équipe première d’Égypte, puis la direction de Zamalek et de la sélection U16 : le parcours de Mohamed Salim illustre une progression régulière dans l’entraînement, du bâtiment d’une équipe compétitive à des responsabilités plus grandes en club et en sélection.</p>'
 '<p><b>Félicitations à Mohamed Salim « Soly », à son staff et aux joueurs de Zamalek, avec nos vœux de nouvelles réussites.</b></p>'
 '<p class="ht">#MohamedSalimSoly #Zamalek #BasketEgyptien #SuperCoupe #EgyptBasketball</p>'
 '<p><b>À voir aussi :</b> <a href="../../p/m-2907.html">la fiche du match Al Ahly 76 - 100 Zamalek</a> | '
 '<a href="../../p/news-zamalek-super-cup-champion-2026-12-14.html">l’article de la Super Coupe</a> | '
 '<a href="../../p/coach-mohamed-salim-soly.html">la fiche de l’entraîneur</a> | <a href="../../p/t-tm-00524.html">l’équipe de Zamalek</a></p>'
 '<p class="dt">Préparé par : Elhossien Mahmoud Mohamed</p>')
LD={"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":FR},
    "headline":T[:110],"description":D,"image":[OG],"datePublished":"2026-12-14T22:00:00+02:00",
    "dateModified":"2026-12-14T22:00:00+02:00","inLanguage":"fr","articleSection":"Entraîneurs",
    "author":{"@type":"Person","name":"Elhossien Mohamed"},
    "publisher":{"@type":"Organization","name":"Egy Basketball","url":SITE+"/","logo":{"@type":"ImageObject","url":SITE+"/img/logo-b-64.png"}}}
shell=open(R+'/fr/p/wbla-2026.html',encoding='utf8').read()
i=shell.find('<h1'); j=shell.find('<!--FRTAGS-->')
head=shell[:i]; tail=shell[j:]
head=re.sub(r'<title>.*?</title>',lambda m:'<title>%s | Egy Basketball</title>'%html.escape(T),head,count=1,flags=re.S)
head=re.sub(r'<link data-seo="1" rel="canonical"[^>]*>','<link data-seo="1" rel="canonical" href="%s">'%FR,head,count=1)
for pat in (r'<meta[^>]*name=["\']description["\'][^>]*>',r'<meta[^>]*property=["\']og:(title|description|url|image)["\'][^>]*>',
            r'<meta[^>]*name=["\']twitter:(title|description|image)["\'][^>]*>',r'<link rel="alternate" hreflang="[^"]*"[^>]*>',
            r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>'):
    head=re.sub(pat,'',head,flags=re.S)
metas=('<meta name="description" content="%s"><meta name="keywords" content="%s">'
 '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="article">'
 '<meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:locale" content="fr_FR">'
 '<meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">'
 %(html.escape(D,quote=True),html.escape(K,quote=True),html.escape(T,quote=True),html.escape(D,quote=True),FR,OG,
   html.escape(T,quote=True),html.escape(D,quote=True),OG))
langs=('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
 '<link rel="alternate" hreflang="fr" href="%s"/><link rel="alternate" hreflang="x-default" href="%s"/>'%(AR,EN,FR,AR))
head=head.replace('</head>',metas+langs+'<script type="application/ld+json">%s</script></head>'%json.dumps(LD,ensure_ascii=False),1)
page=head+'<h1>%s</h1>'%html.escape(T)+BODY+tail
open(R+'/fr/p/fr-actualite-%s.html'%SLUG,'w',encoding='utf8').write(page)

def langs_on(path):
    s=open(path,encoding='utf8').read()
    s=re.sub(r'<link rel="alternate" hreflang="(ar|en|fr|x-default)"[^>]*>','',s)
    s=s.replace('</head>',langs+'</head>',1)
    open(path,'w',encoding='utf8').write(s)
langs_on(R+'/p/news-%s.html'%SLUG); langs_on(R+'/en/p/en-news-%s.html'%SLUG)
# sitemap-news
p=R+'/sitemap-news.xml'; s=open(p,encoding='utf8').read()
entry=('<url><loc>%s</loc><lastmod>2026-12-14</lastmod><changefreq>daily</changefreq><priority>0.8</priority>'
 '<xhtml:link rel="alternate" hreflang="ar" href="%s"/><xhtml:link rel="alternate" hreflang="en" href="%s"/>'
 '<xhtml:link rel="alternate" hreflang="fr" href="%s"/><xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>'%(AR,AR,EN,FR,AR))
if AR in s:
    s=re.sub(r'<url><loc>%s</loc>.*?</url>'%re.escape(AR),lambda m:entry,s,count=1,flags=re.S)
    if FR not in s: s=s.replace('</urlset>',entry+'</urlset>',1)
else:
    s=s.replace('</urlset>',entry+'</urlset>',1)
open(p,'w',encoding='utf8').write(s)
print('FR + hreflang + sitemap done')
