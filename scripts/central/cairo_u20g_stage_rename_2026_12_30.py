# -*- coding: utf-8 -*-
"""Owner's correction (30 Dec 2026, via Main): the 8-team round-robin of Cairo U20 girls that the
site called «الدور قبل النهائي» is a gathering inside the finals, not a semi-final. The stage is
renamed «الدورة المجمعة الأولى» (DB), and the pages that still carry the old label or a stale
match count / stale 5-game table are rebuilt from the DB:
  - the stage page, its group page, both competition pages (nav step, نظام البطولة list, الترتيب table)
Idempotent. Usage: cairo_u20g_stage_rename_2026_12_30.py [ROOT]
"""
import io, re, sqlite3, sys, html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
STAGE, GROUP = 89, 193
OLD, NEW = 'الدور قبل النهائي', 'الدورة المجمعة الأولى'
PAGES = ['p/st-89.html', 'p/g-193.html', 'p/c-cairo-u20-girls.html', 'p/c-u20-girls.html']
E = lambda s: html.escape(str(s), quote=True)

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
c.execute("update stages set name_ar=? where id=? and name_ar=?", (NEW, STAGE, OLD))
c.commit()
counts = {r['id']: r['n'] for r in c.execute(
    "select stage_id id, count(*) n from matches where stage_id in (89,90) group by stage_id")}
rows = [dict(r) for r in c.execute("""select s.rank, s.played, s.wins, s.losses, s.pts, t.name_ar nm
    from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank""", (GROUP,))]

changed = []
for rel in PAGES:
    p = ROOT + '/' + rel
    try:
        s = io.open(p, encoding='utf8').read()
    except FileNotFoundError:
        continue
    o = s
    s = s.replace(OLD, NEW)
    # stale match counts in the نظام البطولة list
    s = re.sub(r'(href="st-89\.html">[^<]*</a>\s*—\s*)\d+(\s*مباراة)', lambda m: m.group(1) + str(counts.get(89, 0)) + m.group(2), s)
    s = re.sub(r'(href="st-90\.html">[^<]*</a>\s*—\s*)\d+(\s*مباراة)', lambda m: m.group(1) + str(counts.get(90, 0)) + m.group(2), s)
    # rebuild the standings table that still counts 5 games: keep each team's own link
    m = re.search(r'(<h3[^>]*>' + re.escape(NEW) + r' — المجموعة 1</h3>.*?<tbody>)(.*?)(</tbody>)', s, re.S)
    if m:
        body = m.group(2)
        hrefs = dict((n, h) for h, n in re.findall(r'<a class="tl" href="([^"]+)">([^<]+)</a>', body))
        td = 'style="border:1px solid #bbb;padding:4px"'
        out = []
        for r in rows:
            link = '<a class="tl" href="%s">%s</a>' % (hrefs.get(r['nm'], '#'), E(r['nm']))
            out.append('<tr><td %s>%d</td><td class="n" %s>%s</td><td %s>%d</td><td %s>%d</td>'
                       '<td %s>%d</td><td %s><b>%d</b></td></tr>'
                       % (td, r['rank'], td, link, td, r['played'], td, r['wins'],
                          td, r['losses'], td, r['pts']))
        s = s[:m.start(2)] + ''.join(out) + s[m.end(2):]
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        changed.append(rel)
print('renamed stage', STAGE, '->', NEW, '| counts', counts, '| pages changed', changed)
