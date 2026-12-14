# -*- coding: utf-8 -*-
"""English twin for the ثريا محمد page + the two lists she joins (owner via Main, 14 Dec 2026)."""
import html, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'
EN = ROOT + '/en/p/'
shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body"); j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]

WIKI = 'https://ar.wikipedia.org/wiki/%D8%AB%D8%B1%D9%8A%D8%A7_%D9%85%D8%AD%D9%85%D8%AF'
BALAD = 'https://www.elbalad.news/6006963'
FILGOAL = 'https://www.filgoal.com/articles/506972'
FILGOAL_RENEW = 'https://www.filgoal.com/articles/433347'
SOURCES = [('Arabic Wikipedia — Soraya Mohamed (updated 3 Nov 2026)', WIKI),
           ('El Balad — profile, 20 Nov 2023', BALAD),
           ('FilGoal — she denies retirement plans, 10 June 2025', FILGOAL),
           ('FilGoal — Al Ahly renew her contract for four seasons, 26 April 2022', FILGOAL_RENEW)]
TABLE = [('Afrobasket 2015','8','9.4','1.1','2.5','5.6'),('Afrobasket 2017','12','15.3','4.2','4.3','13.5'),
         ('Afrobasket 2019 qualifiers','5','12.2','1.6','3.0','9.0'),('Afrobasket 2019','6','14.2','3.3','1.7','11.5'),
         ('Afrobasket 2021 qualifiers — Zone 5','5','12.8','0.8','3.6','11.0'),('Afrobasket 2021','6','15.2','3.2','2.7','13.8'),
         ('Afrobasket 2023 qualifiers','5','13.6','2.2','3.6','11.8'),('Afrobasket 2023','3','7.0','2.0','2.7','3.3')]

en_body = (
 '<div class="nw">'
 '<div style="background:linear-gradient(135deg,#1B2A41,#2b4064);color:#FFF4E8;border-radius:14px;padding:16px 18px;margin:6px 0 14px">'
 '<p style="margin:0;font-size:13px;letter-spacing:1px;color:#FFC79E">Egyptian basketball archive · EBA-088</p>'
 '<p style="margin:6px 0 0;font-size:30px;font-weight:900;line-height:1.2">Soraya Mohamed</p>'
 '<p style="margin:4px 0 0;font-size:15px">"Cleopatra of Egyptian basketball" — point guard / shooting guard · Al Ahly · Egypt national team</p>'
 '<p style="margin:6px 0 0;font-size:13px;color:#FFE3CC">Every fact on this page carries its published source at the bottom.</p></div>'
 '<h2>Player card</h2>'
 '<table style="width:100%;border-collapse:collapse;font-size:15px">'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Full name</td><td style="border:1px solid #ddd;padding:6px">Soraya Mohamed Yehia El-Degheidy</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Also written</td><td style="border:1px solid #ddd;padding:6px">Threya Mohamed</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Born</td><td style="border:1px solid #ddd;padding:6px">16 July 1995 — Cairo, Egypt</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Position</td><td style="border:1px solid #ddd;padding:6px">Point guard / shooting guard</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Height</td><td style="border:1px solid #ddd;padding:6px">1.73 m</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Jersey</td><td style="border:1px solid #ddd;padding:6px">8</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Clubs</td><td style="border:1px solid #ddd;padding:6px">El Seid (until 2018) — Al Ahly (from 2018/19)</td></tr>'
 '<tr><td style="border:1px solid #ddd;padding:6px;background:#fafafa">Education</td><td style="border:1px solid #ddd;padding:6px">October University for Modern Sciences and Arts</td></tr>'
 '</table><p style="font-size:13px;color:#6b7280">Source: Arabic Wikipedia.</p>'
 '<h2>Career</h2>'
 '<p>She started at El Seid and played for them in domestic and Arab competitions. At the 2015 Arab Clubs Championship she was named best player and best wing; at the 2017 edition, playing for Sporting, she took best playmaker and best three-point shooter.</p>'
 '<p>She moved to Al Ahly for the 2018/19 season. In her first season the team won bronze at the 2019 Africa Clubs Championship and she finished as top scorer of the Arab championship.</p>'
 '<p>In October 2021 she suffered an ACL tear that kept her out for a long spell; Al Ahly announced the injury on 13 October 2021 and renewed her contract for four seasons in April 2022.</p>'
 '<p>She then missed more than a year and three months for family reasons and the birth of her first child. In June 2025 she told FilGoal she was not thinking of retiring and was in rehabilitation, aiming to return, win the African title with Al Ahly and come back to the national team.</p>'
 '<p>She is among the first players to wear the hijab in FIBA competitions, and says it is part of her identity and of representing her country.</p>'
 '<h2>Titles with Al Ahly</h2>'
 '<ul class="lx"><li>Egyptian Super League: 3</li><li>Egypt Cup: 2</li><li>Murtabit League: 5</li>'
 '<li>Egyptian Super Cup: 4 — the last in 2023 against Gezira, her 14th career title</li>'
 '<li>Bronze, 2019 Africa Clubs Championship</li></ul>'
 '<p style="font-size:13px;color:#6b7280">Source: El Balad (20 Nov 2023) for the Al Ahly numbers and the 14th title; Wikipedia for the bronze.</p>'
 '<h2>With Egypt</h2>'
 '<ul class="lx"><li>Joined Egypt youth teams at 15: silver at the 2011 U16 Africa Championship and tournament MVP.</li>'
 '<li>Bronze at the 2012 U18 Africa Championship and a second MVP award.</li>'
 '<li>First senior cap at 16 — the youngest Egyptian to play for the senior team according to FIBA.</li>'
 '<li>Top scorer of Afrobasket 2019 in Senegal with 85 points, the first individual title by an Egyptian woman in the competition.</li>'
 '<li>31 Afrobasket games through 2025.</li>'
 '<li>3x3: 2019 Africa 3x3 title in Uganda, beating Mali 18-15 in the final — the first continental title in Egyptian women\'s basketball history — plus MVP and top scorer with 48 points.</li>'
 '<li>Named among the world\'s top 10 3x3 players in 2019 and in FIBA\'s African team of the decade in 2020.</li></ul>'
 '<p style="font-size:13px;color:#6b7280">Source: Arabic Wikipedia.</p>'
 '<h2>FIBA competition averages with the senior national team</h2>'
 '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">Competition</th><th style="padding:6px">Games</th>'
 '<th style="padding:6px">PPG</th><th style="padding:6px">Reb</th><th style="padding:6px">Ast</th><th style="padding:6px">EFF</th></tr></thead><tbody>'
 + ''.join('<tr><td style="border:1px solid #ddd;padding:6px">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
           '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
           '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td></tr>' % r for r in TABLE)
 + '</tbody></table></div><p style="font-size:13px;color:#6b7280">Source: Arabic Wikipedia.</p>'
 '<h2>Note on images</h2>'
 '<p style="font-size:14px">There is no photograph here: news-site images are not licensed for us and the Wikipedia image\'s commercial licence is not documented on our side, so the page stays without a photo until we can document one we may use.</p>'
 '<h2>Sources</h2><ol class="lx" style="font-size:14px">'
 + ''.join('<li>%s — <a href="%s" target="_blank" rel="noopener">%s</a></li>' % (html.escape(t), u, html.escape(u)) for t, u in SOURCES)
 + '</ol><p style="font-size:14px"><a href="../../p/legends.html">All Egyptian basketball legends</a> · <a href="../../p/ahly-women-players.html">Al Ahly women players</a></p></div>'
)

en_title = 'Soraya Mohamed — Cleopatra of Egyptian basketball | Al Ahly and Egypt guard'
en_desc = ('Profile of Soraya Mohamed (Threya Mohamed), Egyptian basketball guard for Al Ahly and Egypt: '
           'born 1995, her titles, national-team record and FIBA averages, every fact with its source.')
h = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % html.escape(en_title, quote=False), head, count=1, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(en_desc, quote=True), h, count=1)
h = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>https://egybasketball.com/en/p/en-legend-soraya-mohamed.html\g<2>', h, count=1)
h = h.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'").replace('lang="ar"', 'lang="en"')
h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', h)
h = h.replace('</head>', '<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/legend-soraya-mohamed.html"/>'
                         '<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-legend-soraya-mohamed.html"/>'
                         '<link rel="alternate" hreflang="x-default" href="https://egybasketball.com/p/legend-soraya-mohamed.html"/></head>', 1)
h = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + 'Soraya Mohamed' + m.group(2), h, count=1, flags=re.S)
en_page = h + "<div class='post-body entry-content float-container'>" + en_body + "</div>" + tail

if APPLY:
    import os
    os.makedirs(EN, exist_ok=True)
    open(EN + 'en-legend-soraya-mohamed.html', 'w', encoding='utf8').write(en_page)
print('wrote en/p/en-legend-soraya-mohamed.html' if APPLY else 'would write EN page')
