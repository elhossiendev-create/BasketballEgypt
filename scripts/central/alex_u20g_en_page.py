# -*- coding: utf-8 -*-
"""English page for the Alexandria U20 girls competition (owner via Main, 21 Dec 2026).

The competition had no English twin. This builds /en/p/c-alex-u20-girls.html from the database:
the five group tables, the play-off result and the final ranking. English chrome comes from the
EN Premier B women page shell; team names are the site's usual Latin forms and anything without
one keeps its stored name, so nothing is invented. hreflang pairs it with the Arabic page.

Usage: alex_u20g_en_page.py [ROOT]
"""
import html
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
E = lambda s: html.escape(str(s), quote=True)

EN = {'سموحة': 'Smouha', 'م.ش.سموحة': 'Smouha Youth Center', 'م ش سموحة': 'Smouha Youth Center',
      'سبورتنج': 'Sporting', 'الأوليمبي': 'Olympic', 'الاوليمبي': 'Olympic', 'الاوليمبى': 'Olympic',
      'الاتحاد السكندري': 'Al Ittihad Alexandria', 'الاتحاد': 'Al Ittihad Alexandria',
      'الجياد': 'El Giad', 'راية': 'Raya', 'رايه الإسكندرية': 'Raya Alexandria',
      'الترام': 'El Tram', 'الترام السكندري': 'El Tram', 'توماس النوبي': 'Thomas El Nubi'}
en = lambda n: EN.get((n or '').strip(), (n or '').strip())

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
STAGES = [(92, 'First preliminary round'), (93, 'Second preliminary round'),
          (95, 'Final round — first round-robin'), (243, 'Finals')]
TID = 16

po = db.execute("""select m.id, ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb, m.match_date
                   from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                   join stages s on s.id=m.stage_id
                   where s.tournament_id=? and s.name_ar like 'مباراة فاصلة%' and m.score_a is not null
                   order by m.match_date desc limit 1""", (TID,)).fetchone()

finals = db.execute("""select t.name_ar from standings s join teams t on t.id=s.team_id
                       where s.group_id=279 order by s.rank""").fetchall()

body = []
body.append('<div class="wb-h"><h1>Alexandria U20 girls 2026/2027: results and standings</h1>'
            '<div class="sub2">Alexandria region · 2026/2027 season</div>'
            '<div class="sub">Four stages · preliminary rounds, two round-robins and the finals</div></div>')
if po:
    champ, runner = (po['a'], po['b']) if po['sa'] > po['sb'] else (po['b'], po['a'])
    cs, rs = max(po['sa'], po['sb']), min(po['sa'], po['sb'])
    third = [en(r['name_ar']) for r in finals if r['name_ar'] not in (champ, runner)]
    body.append('<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
                'font-size:16px;text-align:center;margin:12px 0">🏆 Champion: %s · Runner-up: %s · Third: %s</p>'
                % (E(en(champ)), E(en(runner)), E(third[0] if third else en(finals[2]['name_ar']))))
    body.append('<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">The title was settled by a play-off on '
                '20 December 2026 (%s %d – %d %s). That result comes from the owner; the federation sheet ends on '
                '11 December.</p>' % (E(en(champ)), cs, rs, E(en(runner))))
body.append('<p><a href="../../p/c-alex-u20-girls.html" hreflang="ar" lang="ar">العربية</a></p>')

for sid, label in STAGES:
    groups = db.execute("""select g.id, g.name_ar from groups g where g.stage_id=? order by g.ordinal""", (sid,)).fetchall()
    for g in groups:
        rows = db.execute("""select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts
                             from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank""",
                          (g['id'],)).fetchall()
        if not rows:
            continue
        title = label if len(groups) == 1 else '%s — %s' % (label, 'Group 1' if g['name_ar'].endswith('1') else 'Group 2')
        body.append('<h2>%s</h2>' % E(title))
        body.append('<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:center">'
                    '<thead><tr>' + ''.join('<th style="background:#fff2e5;padding:7px">%s</th>' % h
                                            for h in ('#', 'Team', 'P', 'W', 'L', 'PF', 'PA', 'Diff', 'Pts')) +
                    '</tr></thead><tbody>')
        for r in rows:
            d = ('+%d' % r['diff']) if r['diff'] > 0 else str(r['diff'])
            cells = [r['rank'], E(en(r['name_ar'])), r['played'], r['wins'], r['losses'], r['pf'], r['pa'], d,
                     '<b>%d</b>' % r['pts']]
            body.append('<tr>' + ''.join('<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>' % c for c in cells) + '</tr>')
        body.append('</tbody></table></div>')

shell_src = io.open(os.path.join(ROOT, 'en/p/c-premier-b-women.html'), encoding='utf8').read()
i = shell_src.find('<div class="wb-h">')
if i < 0:
    i = shell_src.find('<h1')
    i = shell_src.rfind('<', 0, i)
shell = shell_src[:i]
title = 'Alexandria U20 girls 2026/2027: results and standings | Egy Basketball'
desc = ('Alexandria U20 girls 2026/2027: the five tables, the play-off result and the final ranking. '
        'Sporting finished second and Olympic third; Smouha won the title.')
shell = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), shell, flags=re.S)
shell = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % E(desc), shell, count=1)
shell = re.sub(r'<link[^>]*rel="canonical"[^>]*>',
               '<link rel="canonical" href="%s/en/p/c-alex-u20-girls.html">' % SITE, shell, count=1)
shell = re.sub(r'<link[^>]*hreflang="[^"]*"[^>]*>', '', shell)
shell = shell.replace('</head>',
                      '<link rel="alternate" hreflang="ar" href="%s/p/c-alex-u20-girls.html">'
                      '<link rel="alternate" hreflang="en" href="%s/en/p/c-alex-u20-girls.html">'
                      '<link rel="alternate" hreflang="x-default" href="%s/p/c-alex-u20-girls.html">'
                      '</head>' % (SITE, SITE, SITE))
out = shell + ''.join(body) + '</body></html>'
io.open(os.path.join(ROOT, 'en/p/c-alex-u20-girls.html'), 'w', encoding='utf8').write(out)
print('wrote en/p/c-alex-u20-girls.html (%d chars)' % len(out))

# pair the Arabic page with it
ar = os.path.join(ROOT, 'p/c-alex-u20-girls.html')
h = io.open(ar, encoding='utf8').read()
if 'hreflang="en"' not in h:
    h = h.replace('<link rel="alternate" hreflang="x-default"',
                  '<link rel="alternate" hreflang="en" href="%s/en/p/c-alex-u20-girls.html">'
                  '<link rel="alternate" hreflang="x-default"' % SITE, 1)
    io.open(ar, 'w', encoding='utf8').write(h)
    print('Arabic page: en hreflang added')

# the shell is cloned from the Premier B women page, so its social tags described that page;
# og_own_page.py rewrites them from this page's own title/description and the tournament card
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import og_own_page  # noqa: E402,F401  (runs on import, reads ROOT from argv)
