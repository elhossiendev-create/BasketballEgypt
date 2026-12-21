# -*- coding: utf-8 -*-
"""«المدرب: …» line on the team page, the match page and the tournament page.

A coach page is only useful if people can reach it from the pages where his team appears.
This puts one compact, linked line directly under the page title of the pages named on the
command line, from the coach_assignments table (current coach of that team), and does nothing
when the line is already there. Usage: coach_link_line.py ROOT TEAM_ID [PAGE ...]
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
TEAM = int(sys.argv[2])
PAGES = [a for a in sys.argv[3:] if not a.startswith('--')]
SHOW = next((a.split('=', 1)[1] for a in sys.argv[3:] if a.startswith('--name=')), None)
E = lambda s: html.escape(str(s), quote=True)
MARK = '<!--CLINE-->'

db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
r = db.execute("""select c.name, c.honorific, c.profile_slug, a.role
                  from coach_assignments a join coaches c on c.id = a.coach_id
                  where a.team_id = ? and a.is_current = 1 and c.profile_slug is not null
                    and c.profile_slug <> ''
                  order by case when a.role = 'المدير الفني' then 0 else 1 end, a.id""", (TEAM,)).fetchone()
if not r:
    raise SystemExit('no current coach with a page for team %d' % TEAM)
name = SHOW or (r['name'] if str(r['name']).startswith(r['honorific'] or 'كابتن') else '%s %s' % (r['honorific'] or 'كابتن', r['name']))
line = ('%s<p class="cline" style="font-size:14px;margin:2px 0 12px">المدرب: '
        '<a class="tl" href="%s">%s</a></p>' % (MARK, E(r['profile_slug']), E(name)))

for page in PAGES:
    p = os.path.join(ROOT, page)
    if not os.path.exists(p):
        print('missing page', page); continue
    s = io.open(p, encoding='utf-8').read()
    if MARK in s:
        print('already linked', page); continue
    m = re.search(r'</h1>', s)
    if not m:
        print('no title on', page); continue
    s = s[:m.end()] + line + s[m.end():]
    io.open(p, 'w', encoding='utf-8').write(s)
    print('linked', page, '->', r['profile_slug'])
