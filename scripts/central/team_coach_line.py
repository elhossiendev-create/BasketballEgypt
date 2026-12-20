# -*- coding: utf-8 -*-
"""«المدرب: …» line under the title of every team page whose team has a current coach.

Owner via Main 20 Dec 2026: a team's coach is linked from the team page as well as from the match
cards. The line comes from coach_assignments (is_current=1, role مدرب/المدير الفني) joined to the
coach's page slug, so it appears only when both exist — no coach in the DB means no line.
Idempotent via <!--TCOACH-->. Usage: team_coach_line.py ROOT
"""
import io, os, re, sys, html, sqlite3

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
MARK = '<!--TCOACH-->'
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

coaches = {}
for r in db.execute("""select a.team_id, c.name, c.honorific, c.profile_slug, a.role
                       from coach_assignments a join coaches c on c.id = a.coach_id
                       where a.is_current = 1 and a.team_id is not null
                         and (a.role like 'مدرب%' or a.role = 'المدير الفني')
                         and c.profile_slug is not null and c.profile_slug <> ''
                       order by case when a.role = 'المدير الفني' then 0 else 1 end, a.id"""):
    slug = r['profile_slug']
    if not os.path.exists(os.path.join(ROOT, 'p', slug)):
        continue
    hon = r['honorific'] or 'كابتن'
    nm = r['name'] if str(r['name']).startswith(hon) else '%s %s' % (hon, r['name'])
    coaches.setdefault(r['team_id'], []).append((nm, slug))

pages = {}
for r in db.execute("select team_id, page_slug from team_page_link where lang='ar' and page_slug is not null and page_slug <> ''"):
    pages.setdefault(r['team_id'], []).append(r['page_slug'])

done = 0
for team_id, people in coaches.items():
    line = '<p class="tco">%s: %s</p>%s' % (
        'المدرب' if len(people) == 1 else 'الجهاز الفني',
        ' · '.join('<a class="tl" href="%s">%s</a>' % (E(s), E(n)) for n, s in people), MARK)
    for slug in pages.get(team_id, []):
        p = os.path.join(ROOT, 'p', slug)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf8').read()
        if MARK in s:
            s2 = re.sub(r'<p class="tco">.*?</p>' + re.escape(MARK), lambda _m: line, s, count=1, flags=re.S)
        else:
            # team pages come in two shapes: title + «منطقة … · فئة …» line, and title + «النادي: …»
            m = (re.search(r'(<h1 class="pt">.*?</h1>\s*<p><small>.*?</small></p>)', s, re.S)
                 or re.search(r'(<h1 class="pt">.*?</h1>\s*<p class="tclub".*?</p>)', s, re.S))
            if not m:
                continue
            s2 = s[:m.end()] + line + s[m.end():]
        if s2 != s:
            io.open(p, 'w', encoding='utf8').write(s2)
            done += 1
print('team coach lines: %d page(s), %d team(s)' % (done, len(coaches)))
