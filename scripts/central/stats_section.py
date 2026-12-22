# -*- coding: utf-8 -*-
"""«إحصائيات» section: an index of every team that has an official stats sheet, plus the
internal links and structured data around each sheet page.

Owner rules (22 Dec 2026):
  * a team page exists only for a team with an official federation stats sheet — never invented;
  * under-18 names stay as shirt numbers until the owner approves that team explicitly
    (the Gezira U14 girls are approved, so their names are published).

Data: stats_sheets registers which (team, tournament) pairs have a sheet, its page and whether
names are approved. Rows come from player_season_stats.

Writes: p/stats.html (index), and the SEO/JSON-LD head of each sheet page.
Usage: stats_section.py [ROOT] [--apply]
"""
import html, io, json, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
E = html.escape

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
APPLY = '--apply' in sys.argv


def ensure_table(c):
    c.execute("""CREATE TABLE IF NOT EXISTS stats_sheets(
        team_id INTEGER NOT NULL, tournament_id INTEGER NOT NULL, page TEXT NOT NULL,
        source TEXT, as_of TEXT, names_public INTEGER DEFAULT 0,
        PRIMARY KEY(team_id, tournament_id))""")


def sheets(c):
    return c.execute("""select ss.team_id, ss.tournament_id, ss.page, ss.source, ss.as_of, ss.names_public,
                               t.name_ar, t.name_en, tr.name_ar, tr.age_group_id,
                               (select count(*) from player_season_stats s where s.team_id=ss.team_id and s.tournament_id=ss.tournament_id)
                        from stats_sheets ss join teams t on t.id=ss.team_id
                        join tournaments tr on tr.id=ss.tournament_id
                        order by tr.name_ar, t.name_ar""").fetchall()


def club_of(c, team_id):
    row = c.execute("select cl.name_ar, cl.slug from teams t join clubs cl on cl.id=t.club_id where t.id=?",
                    (team_id,)).fetchone()
    return row if row else (None, None)


def build_index(c, rows):
    cards = []
    for tid, trid, page, source, asof, names_public, tname, ten, trname, agid, n in rows:
        club, slug = club_of(c, tid)
        cards.append((trname, '<a class="card" href="%s"><b>%s</b><span>%s · %d لاعبة · %s</span></a>' % (
            E(page), E(tname), E(trname), n, E(club or ''))))
    groups = {}
    for trname, card in cards:
        groups.setdefault(trname, []).append(card)
    body = ''
    for trname in sorted(groups):
        body += '<h2>%s</h2><div class="grid">%s</div>' % (E(trname), ''.join(groups[trname]))
    if not cards:
        body = '<p class="empty">لسه مفيش كشوف إحصائيات منشورة.</p>'
    return ''.join([
        '<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>إحصائيات الفرق واللاعبين | Egy Basketball</title>',
        '<meta name="description" content="كل كشوف إحصائيات فرق كرة السلة المصرية المنشورة رسميًا: نقاط وريباوند وأسيست وتقييم لكل لاعبة ولاعب، مقسّمة بالبطولة والفئة.">',
        '<link rel="canonical" href="', SITE, '/p/stats.html">',
        '<style>*{box-sizing:border-box}body{margin:0;background:#FFF7EC;color:#1B2A41;font-family:system-ui,-apple-system,Tahoma,sans-serif}',
        'main{max-width:860px;margin:0 auto;padding:16px 12px 30px}h1{font-size:21px;margin:0 0 4px}',
        '.lead{color:#6b7280;font-size:13px;margin:0 0 14px}',
        'input{width:100%;padding:11px 12px;border:1px solid #e5d5c2;border-radius:12px;font-size:15px;font-family:inherit;background:#fff}',
        'h2{font-size:15px;margin:20px 0 8px;color:#16233a}',
        '.grid{display:grid;gap:8px;grid-template-columns:1fr}@media(min-width:620px){.grid{grid-template-columns:1fr 1fr}}',
        '.card{display:block;background:#fff;border:1px solid #e5d5c2;border-radius:12px;padding:12px;text-decoration:none;color:inherit}',
        '.card b{display:block;font-size:15px;margin-bottom:3px}.card span{font-size:12px;color:#6b7280}',
        '.empty{color:#6b7280;font-size:14px}</style></head><body><main>',
        '<h1>إحصائيات</h1><p class="lead">كل فريق عنده كشف إحصائيات رسمي من لجنة الإحصاء بالاتحاد. '
        'الأرقام من الكشوف الرسمية بس — مفيش أرقام مقدّرة.</p>',
        '<input id="q" type="search" placeholder="دوّر على فريق أو بطولة…" aria-label="بحث">',
        '<div id="list">', body, '</div>',
        '<script>(function(){var q=document.getElementById("q"),l=document.getElementById("list");'
        'q.addEventListener("input",function(){var v=q.value.trim();'
        'l.querySelectorAll("h2").forEach(function(h){var g=h.nextElementSibling,any=false;'
        'if(!g)return;g.querySelectorAll(".card").forEach(function(c){var m=!v||c.textContent.indexOf(v)>-1;'
        'c.style.display=m?"":"none";if(m)any=true;});h.style.display=any?"":"none";if(g)g.style.display=any?"":"none";});});})();</script>',
        '<p class="lead" style="margin-top:18px">المصدر: كشوف لجنة الإحصاء بالاتحاد المصري لكرة السلة.</p>',
        '</main></body></html>'])


def sports_team_jsonld(c, row):
    tid, trid, page, source, asof, names_public, tname, ten, trname, agid, n = row
    club, slug = club_of(c, tid)
    obj = {"@context": "https://schema.org", "@type": "SportsTeam",
           "name": tname, "sport": "Basketball",
           "url": "%s/p/%s" % (SITE, page),
           "memberOf": {"@type": "SportsOrganization", "name": club or tname},
           "description": "إحصائيات فريق %s في %s موسم 2026/2027" % (tname, trname)}
    if ten:
        obj["alternateName"] = ten
    return obj


def player_jsonld(c, team_id, trid, page):
    out = []
    rows = c.execute("""select p.full_name_ar, r.jersey_raw, s.pts, s.trb, s.ast, s.ef
                        from rosters r join players p on p.id=r.player_id
                        join player_season_stats s on s.player_id=r.player_id
                             and s.team_id=r.team_id and s.tournament_id=r.tournament_id
                        where r.team_id=? and r.tournament_id=? order by s.ef desc""", (team_id, trid)).fetchall()
    for name, jraw, pts, trb, ast, ef in rows:
        out.append({"@context": "https://schema.org", "@type": "Person", "name": name,
                    "jobTitle": "لاعبة كرة سلة", "url": "%s/p/%s" % (SITE, page),
                    "memberOf": {"@type": "SportsTeam", "name": "الجزيرة"}})
    return out


def inject_jsonld(path, blocks):
    s = io.open(path, encoding='utf8').read()
    s = re.sub(r'<script type="application/ld\+json" data-stats="1">.*?</script>', '', s, flags=re.S)
    payload = ''.join('<script type="application/ld+json" data-stats="1">%s</script>' % json.dumps(b, ensure_ascii=False)
                      for b in blocks)
    if '</head>' in s:
        s = s.replace('</head>', payload + '</head>', 1)
    return s


def main():
    c = sqlite3.connect(DB)
    if APPLY:
        ensure_table(c)
        c.execute("""INSERT OR REPLACE INTO stats_sheets (team_id, tournament_id, page, source, as_of, names_public)
                     VALUES (6, 3, 'gezira-u14g-finals-stats.html',
                             'كشف لجنة الإحصاء الرسمي: GEZIRA U14 Girls 26/27 Final Stats', '2026-12-22', 1)""")
        c.commit()
    rows = sheets(c)
    if not rows:
        print('no stats sheets registered')
        return
    page = build_index(c, rows)
    if APPLY:
        io.open(os.path.join(ROOT, 'p', 'stats.html'), 'w', encoding='utf8').write(page)
    print('p/stats.html: %d team sheet(s) %s' % (len(rows), 'written' if APPLY else 'ready'))

    for row in rows:
        tid, trid, pg, source, asof, names_public, tname, ten, trname, agid, n = row
        fp = os.path.join(ROOT, 'p', pg)
        if not os.path.exists(fp):
            print('  missing page:', pg)
            continue
        blocks = [sports_team_jsonld(c, row)]
        if names_public:
            blocks += player_jsonld(c, tid, trid, pg)
        s = inject_jsonld(fp, blocks)
        if APPLY:
            io.open(fp, 'w', encoding='utf8').write(s)
        print('  %s: %d JSON-LD block(s)' % (pg, len(blocks)))


if __name__ == '__main__':
    main()
