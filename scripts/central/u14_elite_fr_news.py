# -*- coding: utf-8 -*-
"""French version of the Cairo U14 Elite (boys) champion story (news-u14-elite-champion-2026-12-19).

Full translation of the owner's Arabic text; numbers and the final table come from the same source
as the Arabic and English pages. The English page is the shell, so the byline, the share row and the
site chrome stay identical; only the head fields and the article body are replaced.

Usage: u14_elite_fr_news.py [ROOT]
"""
import io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'news-u14-elite-champion-2026-12-19'
SHELL = 'en/p/en-%s.html' % SLUG
OUT = 'fr/p/fr-%s.html' % SLUG
IMG = '../../img/u14-elite-champion-2026-12-19.jpg'
AR = 'https://egybasketball.com/p/%s.html' % SLUG
EN = 'https://egybasketball.com/en/p/en-%s.html' % SLUG
FR = 'https://egybasketball.com/fr/p/fr-%s.html' % SLUG
TITLE = "Rebound champions Élite U14 du Caire : trois victoires en trois matchs et un parcours parfait vers le titre"
DESC = ("Rebound remporte le championnat Élite U14 de la région du Caire avec trois victoires en trois "
        "matchs ; Nasr City deuxième, Wadi Degla Sheraton troisième et El Tayaran quatrième.")

TD = 'style="border:1px solid #ddd;padding:7px"'
BODY = """
<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;width:100%;font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">{title}</h1>
<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">Préparé par : Elhossien Mohamed</p>
<p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">Contact : <a href="mailto:elhossien@egybasketball.com" style="color:#E8590C;text-decoration:none;font-weight:700">elhossien@egybasketball.com</a></p>
<p class="langs" style="font-size:14px;line-height:2;margin:8px 0 14px"><a href="../../p/{slug}.html" hreflang="ar" lang="ar">العربية</a> · <a href="../en/en-{slug}.html" hreflang="en" lang="en">English</a> · <b>Français</b></p>
<div class="nw"><img src="{img}" width="1280" height="853" alt="Rebound, champions Élite U14 de la région du Caire 2026" style="max-width:100%;height:auto;border-radius:12px"></div>
<p>Dans un tournoi très disputé, Rebound a décroché le titre Élite U14 de la région du Caire avec un parcours parfait : trois victoires en trois matchs, devant tous ses adversaires, et la première place avec 6 points.</p>
<p>La compétition Élite U14 de la région du Caire s'est achevée après six matchs entre quatre équipes — Rebound, Nasr City, Wadi Degla Sheraton et El Tayaran — réunies en un tournoi toutes rondes pour désigner le champion.</p>
<p>Le titre est revenu à Rebound, qui a battu El Tayaran, Nasr City et Wadi Degla Sheraton, s'offrant le sacre sans avoir à attendre les résultats des autres matchs.</p>
<h2>Rebound, champion avec un sans-faute</h2>
<p>Rebound a lancé son tournoi par une large victoire sur El Tayaran 50–17, avant de livrer un match très serré face à Nasr City, gagné d'un seul point 38–37, l'une des rencontres les plus disputées de la compétition.</p>
<p>Lors du dernier match, Rebound affrontait Wadi Degla Sheraton dans une rencontre décisive pour le titre, et l'a emportée 51–41 pour signer trois victoires en trois matchs.</p>
<p>L'équipe a marqué 139 points et en a encaissé 95, soit une différence de +44, pour terminer seule en tête avec 6 points.</p>
<p>Rebound a gagné aussi bien les matchs à large écart que celui décidé sur la dernière possession, ce qui dit autant de sa concentration et de son état d'esprit que des scores.</p>
<h2>Nasr City, deuxième logiquement</h2>
<p>Nasr City termine deuxième avec 5 points, deux victoires et une défaite.</p>
<p>L'équipe a ouvert par une victoire 33–30 sur Wadi Degla Sheraton, puis s'est inclinée d'un point 37–38 face à Rebound, avant de conclure par un succès 50–20 sur El Tayaran.</p>
<p>Nasr City a marqué 120 points et en a encaissé 88, une différence de +32.</p>
<h2>Wadi Degla Sheraton, troisième</h2>
<p>Wadi Degla Sheraton prend la troisième place avec 4 points, une victoire et deux défaites.</p>
<p>L'équipe a perdu 30–33 contre Nasr City, s'est reprise en battant El Tayaran 55–31, puis s'est inclinée lors du dernier match face à Rebound 41–51.</p>
<p>Wadi Degla Sheraton a marqué 126 points et en a encaissé 115, une différence de +11.</p>
<h2>El Tayaran, la participation et le défi</h2>
<p>El Tayaran termine quatrième avec 3 points après trois défaites face à Rebound, Nasr City et Wadi Degla Sheraton.</p>
<p>Au-delà des résultats, disputer ce niveau reste une occasion réelle pour les joueurs d'acquérir de l'expérience face à des styles différents et de continuer à progresser.</p>
<h2>Les staffs techniques</h2>
<p>Plusieurs staffs ont dirigé leurs équipes pendant la compétition, parmi lesquels :</p>
<p>Capitaine Louay — entraîneur principal de Rebound, champion.<br>Capitaine Mohamed Issa — entraîneur principal de Nasr City, deuxième.<br>Capitaine Mohamed Fahd — entraîneur principal de Wadi Degla Sheraton, troisième.</p>
<p>Les staffs et les joueurs méritent d'être salués pour leur travail dans une catégorie d'âge essentielle à la formation des talents et à la relève du basket égyptien.</p>
<h2>Classement final</h2>
<table style="border-collapse:collapse;width:100%;font-size:15px"><thead><tr>
<th {td}>Rang</th><th {td}>Équipe</th><th {td}>V</th><th {td}>D</th><th {td}>Pts</th><th {td}>PM</th><th {td}>PE</th><th {td}>Diff</th></tr></thead><tbody>
<tr><td {td}>1</td><td {td}>Rebound</td><td {td}>3</td><td {td}>0</td><td {td}>6</td><td {td}>139</td><td {td}>95</td><td {td}>+44</td></tr>
<tr><td {td}>2</td><td {td}>Nasr City</td><td {td}>2</td><td {td}>1</td><td {td}>5</td><td {td}>120</td><td {td}>88</td><td {td}>+32</td></tr>
<tr><td {td}>3</td><td {td}>Wadi Degla Sheraton</td><td {td}>1</td><td {td}>2</td><td {td}>4</td><td {td}>126</td><td {td}>115</td><td {td}>+11</td></tr>
<tr><td {td}>4</td><td {td}>El Tayaran</td><td {td}>0</td><td {td}>3</td><td {td}>3</td><td {td}>68</td><td {td}>155</td><td {td}>-87</td></tr>
</tbody></table>
<p>Barème : deux points pour une victoire, un point pour une défaite.</p>
<h2>Les six résultats</h2>
<table style="border-collapse:collapse;width:100%;font-size:15px"><thead><tr><th {td}>Match</th><th {td}>Score</th></tr></thead><tbody>
<tr><td {td}>Rebound – El Tayaran</td><td {td}>50–17</td></tr>
<tr><td {td}>Nasr City – Wadi Degla Sheraton</td><td {td}>33–30</td></tr>
<tr><td {td}>Rebound – Nasr City</td><td {td}>38–37</td></tr>
<tr><td {td}>Wadi Degla Sheraton – El Tayaran</td><td {td}>55–31</td></tr>
<tr><td {td}>Nasr City – El Tayaran</td><td {td}>50–20</td></tr>
<tr><td {td}>Rebound – Wadi Degla Sheraton</td><td {td}>51–41</td></tr>
</tbody></table>
<h2>Rebound mérite son titre</h2>
<p>Ce n'est pas seulement une première place au classement : trois victoires contre les trois adversaires, avec un staff dirigé par le capitaine Louay, ont offert à Rebound le titre Élite U14 de la région du Caire.</p>
<p>Aucune équipe n'a terminé à égalité de points : l'ordre final découle donc des points, sans avoir besoin du recours aux confrontations directes ni à la différence globale.</p>
<p>Félicitations à Rebound, à son staff, à ses joueurs et à ses supporters, et bonne chance aux quatre équipes pour la suite.</p>
<p>Page de la phase : <a href="../../p/st-270.html">finale Élite U14 du Caire — classement et résultats du tournoi toutes rondes</a> · Compétition : <a href="../../p/c-u14-boys.html">U14 garçons, région du Caire</a>.</p>
<p class="src">Source : l'affiche officielle du champion publiée par la Fédération égyptienne de basket-ball, résultats et classement vérifiés sur la base de données du site.</p>
<p class="stlink">Toutes les actualités : <a href="actualites.html">page des actualités</a> · <a href="../../p/{slug}.html">النسخة العربية</a></p>
""".replace('{title}', TITLE).replace('{img}', IMG).replace('{slug}', SLUG).replace('{td}', TD)

LD = {"@context": "https://schema.org", "@type": "NewsArticle",
      "mainEntityOfPage": {"@type": "WebPage", "@id": FR}, "headline": TITLE, "description": DESC,
      "image": "https://egybasketball.com/img/u14-elite-champion-2026-12-19.jpg",
      "datePublished": "2026-12-19T21:30:00+02:00", "dateModified": "2026-12-19T23:30:00+02:00",
      "inLanguage": "fr", "author": {"@type": "Person", "name": "Elhossien Mohamed"},
      "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}}

s = io.open(os.path.join(ROOT, SHELL), encoding='utf-8').read()
s = s.replace("dir='ltr' lang='en'", "dir='ltr' lang='fr'").replace('dir="ltr" lang="en"', 'dir="ltr" lang="fr"')
s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % TITLE, s, count=1, flags=re.S)
s = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % DESC, s, count=1)
s = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % FR, s, count=1)
s = re.sub(r'property="og:url" content="[^"]*"', 'property="og:url" content="%s"' % FR, s, count=1)
s = re.sub(r'property="og:title" content="[^"]*"', 'property="og:title" content="%s"' % TITLE, s, count=1)
s = re.sub(r'property="og:description" content="[^"]*"', 'property="og:description" content="%s"' % DESC, s, count=1)
s = re.sub(r'name="twitter:title" content="[^"]*"', 'name="twitter:title" content="%s"' % TITLE, s, count=1)
s = re.sub(r'name="twitter:description" content="[^"]*"', 'name="twitter:description" content="%s"' % DESC, s, count=1)
alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (k, v) for k, v in
              (('ar', AR), ('en', EN), ('fr', FR), ('x-default', AR)))
s = re.sub(r'(?:<link rel="alternate" hreflang="[a-z-]+" href="[^"]*">\s*)+', alt, s)
s = re.sub(r"data-title='[^']*'", "data-title='%s'" % TITLE.replace("'", '&#39;'), s)
s = re.sub(r"data-desc='[^']*'", "data-desc='%s'" % DESC.replace("'", '&#39;'), s)
s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@type": "NewsArticle".*?</script>',
           '<script type="application/ld+json">%s</script>' % json.dumps(LD, ensure_ascii=False), s, count=1, flags=re.S)
i = s.find('<h1')
j = s.find("<div class='post-bottom'>")
if i < 0 or j < i:
    raise SystemExit('content region not found')
s = s[:i] + BODY + s[j:]
out = os.path.join(ROOT, OUT)
os.makedirs(os.path.dirname(out), exist_ok=True)
io.open(out, 'w', encoding='utf-8').write(s)
print('written', OUT, len(s))
