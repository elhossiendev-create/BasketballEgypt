#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English twins for team pages (p/t-tm-<id>.html -> en/p/t-tm-<id>.html) and match pages
(p/m-<id>.html -> en/p/m-<id>.html).

English chrome comes from the lean EN shell; team names, club names, competition and venue
names stay exactly as stored (the site's EN match center does the same) so nothing is invented.
Each twin gets canonical, hreflang pair on both pages, and a sitemap entry.

Usage: en_twin_pages.py team <team_id>... | match <match_id>... [--root ROOT]
"""
import html, json, os, re, sqlite3, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if a != '--root']
for i, a in enumerate(sys.argv):
    if a == '--root': ROOT = sys.argv[i + 1]
SITE = 'https://egybasketball.com'
SHELL = ROOT + '/en/p/en-ahly-women-players.html'
SHELL_TITLE = 'Al Ahly women basketball players — profiles | Egy Basketball'
SHELL_EN = SITE + '/en/p/en-ahly-women-players.html'
SHELL_AR = SITE + '/p/ahly-women-players.html'
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)
WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MO = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row


def en_date(ds):
    import datetime
    if not ds or not isinstance(ds, str) or len(ds) < 10:
        return ''
    d = datetime.date.fromisoformat(ds[:10])
    return '%s %d %s %d' % (WD[d.weekday()], d.day, MO[d.month], d.year)


def en_time(tm):
    if not tm: return ''
    m = re.match(r'^(\d{1,2}):(\d{2})$', tm.strip())
    if not m: return tm
    h, mi = int(m.group(1)), int(m.group(2))
    ap = 'AM' if h < 12 else 'PM'
    h12 = h % 12 or 12
    return '%d:%02d %s' % (h12, mi, ap)


def head_for(title, desc, en_url, ar_url, crumb=''):
    s = open(SHELL, encoding='utf8').read()
    i = s.find("<div class='post-body")
    j = s.find("<div class='post-bottom'")
    if i < 0 or j < 0: raise SystemExit('shell markers missing')
    head = s[:i]
    head = head.replace(SHELL_TITLE, E(title))
    c = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../en/index.html">Home</a> &#8592; %s</nav>' % crumb) if crumb else ''
    head = re.sub(r'<nav class="crumbs".*?</nav>', lambda m: c, head, flags=re.S)
    head = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>", '', head, flags=re.S)
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(title), head, count=1, flags=re.S)
    head = re.sub(r'<link rel="alternate"[^>]*>', '', head)
    head = head.replace(SHELL_EN, en_url).replace(SHELL_AR, ar_url)
    head = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", '', head, flags=re.S)
    alt = ('<link rel="alternate" hreflang="ar" href="%s">'
           '<link rel="alternate" hreflang="en" href="%s">'
           '<link rel="alternate" hreflang="x-default" href="%s">' % (ar_url, en_url, ar_url))
    md = '<meta name="description" content="%s">' % E(desc)
    head = head.replace('</head>', alt + md + '</head>', 1)
    tail = s[j:]
    return head, tail


def finish(page, title, desc, en_url, jsonld=None):
    for prop in ('og:title', 'twitter:title'):
        page = re.sub(r'(<meta[^>]*(?:property|name)=["\']' + re.escape(prop) + r'["\'][^>]*content=["\'])[^"\']*',
                      lambda m: m.group(1) + E(title), page)
    for prop in ('og:url',):
        page = re.sub(r'(<meta[^>]*(?:property|name)=["\']' + re.escape(prop) + r'["\'][^>]*content=["\'])[^"\']*',
                      lambda m: m.group(1) + E(en_url), page)
    for prop in ('og:description', 'twitter:description', 'description'):
        page = re.sub(r'(<meta[^>]*(?:property|name)=["\']' + re.escape(prop) + r'["\'][^>]*content=["\'])[^"\']*',
                      lambda m: m.group(1) + E(desc), page)
    page = re.sub(r'<meta[^>]*name=["\']keywords["\'][^>]*>', '', page)
    page = re.sub(r'<meta[^>]*data-seo=["\']1["\'][^>]*>', '', page)
    if jsonld:
        page = page.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jsonld, 1)
    for bad in (SHELL_TITLE, 'en-ahly-women-players', 'ahly-women-players', 'Al Ahly women', 'أساطير كرة السلة', 'عبد العظيم'):
        if bad in page: raise SystemExit('shell leftover %r' % bad)
    return page


def sitemap_add(path, url, lastmod='2026-12-14'):
    x = open(path, encoding='utf8').read()
    if '<loc>%s</loc>' % url in x: return
    entry = '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (url, lastmod)
    x = x.replace('</urlset>', entry + '</urlset>')
    open(path, 'w', encoding='utf8').write(x)


def ar_pair(ar_path, ar_url, en_url):
    a = open(ar_path, encoding='utf8').read()
    a = re.sub(r'<link rel="alternate"[^>]*>', '', a)
    alt = ('<link rel="alternate" hreflang="ar" href="%s">'
           '<link rel="alternate" hreflang="en" href="%s">'
           '<link rel="alternate" hreflang="x-default" href="%s">' % (ar_url, en_url, ar_url))
    if '</head>' in a:
        a = a.replace('</head>', alt + '</head>', 1)
        open(ar_path, 'w', encoding='utf8').write(a)


COACH_DISPLAY = {}
_cd = ROOT + '/data/coach-display.json'
if os.path.exists(_cd):
    COACH_DISPLAY = {int(k): v for k, v in json.load(open(_cd, encoding='utf8')).items()}


def coach_of(team_id):
    r = db.execute("""select c.id, c.name, c.profile_slug, a.role, a.start_date from coach_assignments a
                      join coaches c on c.id=a.coach_id
                      where a.team_id=? and a.is_current=1 and (a.role like 'مدرب%' or a.role='المدير الفني')
                      limit 1""", (team_id,)).fetchone()
    if not r: return None
    nm = COACH_DISPLAY.get(r['id']) if 'id' in r.keys() else None
    if not nm:
        nm = r['name'] if r['name'].startswith('كابتن') else 'كابتن ' + r['name']
    return {'name': nm, 'slug': r['profile_slug'], 'role': r['role'], 'start': r['start_date']}


def build_team(tid):
    t = db.execute("select t.*, c.name_ar club from teams t join clubs c on c.id=t.club_id where t.id=?", (tid,)).fetchone()
    if not t: raise SystemExit('no team %s' % tid)
    slug = t['slug']
    if not slug:
        return (None, 0)
    en_url = SITE + '/en/p/t-%s.html' % slug
    ar_url = SITE + '/p/t-%s.html' % slug
    name = t['name_ar']
    comps = [r[0] for r in db.execute("""select distinct tr.name_ar from matches m join tournaments tr on tr.id=m.tournament_id
                                         where (m.team_a_id=? or m.team_b_id=?) and m.match_date>='2026-08-01'""", (tid, tid))]
    title = '%s — results, fixtures and coach | Egy Basketball' % name
    desc = '%s (%s): all matches, results and coach on Egy Basketball.' % (name, t['club'])
    crumb = '<span>%s</span>' % E(name)
    head, tail = head_for(title, desc, en_url, ar_url, crumb)
    o = ['<div dir="ltr" style="text-align:left"><h1 class="pt">%s</h1>' % E(name)]
    o.append('<h2>Team info</h2><ul><li>Club: %s</li>' % E(t['club']))
    if t['name_en']: o.append('<li>English name: %s</li>' % E(t['name_en']))
    if comps: o.append('<li>Competitions: %s</li>' % E(' · '.join(comps)))
    c = coach_of(tid)
    if c:
        link = ('<a href="../../p/%s.html">%s</a>' % (E(c['slug']), E(c['name']))) if c['slug'] else E(c['name'])
        o.append('<li>Head coach: %s%s</li>' % (link, (' (from %s)' % E(c['start'])) if c['start'] else ''))
    o.append('</ul>')
    rows = db.execute("""select m.id, m.match_date, m.score_a, m.score_b, m.status, tr.name_ar tour,
                                ta.id ta, ta.name_ar tan, tb.id tb, tb.name_ar tbn
                         from matches m join tournaments tr on tr.id=m.tournament_id
                         join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                         where (m.team_a_id=? or m.team_b_id=?) and m.match_date>='2026-08-01' order by m.match_date desc, m.id""", (tid, tid)).fetchall()
    o.append('<h2>Matches (%d)</h2>' % len(rows))
    o.append('<div class="tw"><table dir="ltr" style="width:100%;border-collapse:collapse;font-size:13px">'
             '<thead><tr><th style="border:1px solid #bbb;padding:4px;background:#FFF3EA">Date</th>'
             '<th style="border:1px solid #bbb;padding:4px;background:#FFF3EA">Competition</th>'
             '<th style="border:1px solid #bbb;padding:4px;background:#FFF3EA">Opponent</th>'
             '<th style="border:1px solid #bbb;padding:4px;background:#FFF3EA">Score</th>'
             '<th style="border:1px solid #bbb;padding:4px;background:#FFF3EA">Result</th></tr></thead><tbody>')
    for r in rows:
        home = r['ta'] == tid
        opp = r['tbn'] if home else r['tan']
        if r['score_a'] is None:
            sc, res = '—', 'scheduled'
        else:
            mine, theirs = (r['score_a'], r['score_b']) if home else (r['score_b'], r['score_a'])
            sc = '%d–%d' % (mine, theirs)
            res = 'win' if mine > theirs else ('loss' if mine < theirs else 'draw')
        mp = 'm-%d.html' % r['id']
        if not os.path.exists(ROOT + '/en/p/' + mp): mp = '../../p/' + mp
        o.append('<tr><td style="border:1px solid #bbb;padding:4px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:4px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:4px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:4px;text-align:center"><a href="%s">%s</a></td>'
                 '<td style="border:1px solid #bbb;padding:4px;text-align:center">%s<span class="mx"></span></td></tr>'
                 % (E(en_date(r['match_date'])), E(r['tour']), E(opp), mp, E(sc), res))
    o.append('</tbody></table></div>')
    o.append('<p style="font-size:13px;color:#6b7280">Arabic page: <a href="../../p/t-%s.html">%s</a></p></div>' % (E(slug), E(name)))
    jl = json.dumps({"@context": "https://schema.org", "@type": "SportsTeam", "name": name,
                     "sport": "Basketball", "url": en_url,
                     "memberOf": {"@type": "SportsOrganization", "name": t['club']}}, ensure_ascii=False)
    page = head + "<div class='post-body entry-content float-container'>" + ''.join(o) + tail
    page = finish(page, title, desc, en_url, jl)
    out = ROOT + '/en/p/t-%s.html' % slug
    open(out, 'w', encoding='utf8').write(page)
    if os.path.exists(ROOT + '/p/t-%s.html' % slug):
        ar_pair(ROOT + '/p/t-%s.html' % slug, ar_url, en_url)
    sitemap_add(ROOT + '/sitemap-teams.xml', en_url)
    return out, len(page)


def build_match(mid):
    # owner decision via Main, 1 Jan 2027: no English match pages at all (existing ones stay as they are)
    import os as _os
    if _os.path.exists(ROOT + '/en/p/m-%d.html' % mid):
        return 0, 0
    print('en match twin skipped by policy:', mid)
    return 0, 0


def _build_match_legacy(mid):
    r = db.execute("""select m.*, tr.name_ar tour, s.name_ar stage, g.name_ar grp,
                             ta.name_ar tan, ta.slug tas, tb.name_ar tbn, tb.slug tbs
                      from matches m left join tournaments tr on tr.id=m.tournament_id
                      left join stages s on s.id=m.stage_id left join groups g on g.id=m.group_id
                      join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      where m.id=?""", (mid,)).fetchone()
    if not r: raise SystemExit('no match %s' % mid)
    en_url = SITE + '/en/p/m-%d.html' % mid
    ar_url = SITE + '/p/m-%d.html' % mid
    def en_name(ar):
        row = db.execute("select name_en from names_en where kind='team' and name_ar=? and name_en is not null and name_en<>'' limit 1", (ar,)).fetchone()
        return row[0] if row else ar
    a, b = en_name(r['tan']), en_name(r['tbn'])
    head1 = '%s × %s' % (a, b)
    plain1 = head1
    if r['score_a'] is not None:
        plain1 = '%s %d-%d %s' % (a, r['score_a'], r['score_b'], b)
    def en_tour(ar):
        row = db.execute("select name_en from names_en where kind='tournament' and name_ar=? and name_en is not null and name_en<>'' limit 1", (ar,)).fetchone()
        return row[0] if row else (ar or 'Basketball')
    tour_en = en_tour(r['tour'])
    title = '%s — %s | %s | Egy Basketball' % (plain1, tour_en, en_date(r['match_date']))
    sc_txt = (' Final score: %s %d - %s %d.' % (a, r['score_a'], b, r['score_b'])) if r['score_a'] is not None else ''
    desc = '%s vs %s on %s%s.%s Match details, venue and coach.' % (
        a, b, en_date(r['match_date']), (', ' + tour_en) if r['tour'] else '', sc_txt)
    crumb = '<a href="en-match-center.html">Match centre</a> &#8592; <span>%s</span>' % E(plain1)
    head, tail = head_for(title, desc, en_url, ar_url, crumb)
    o = ['<div dir="ltr" style="text-align:left"><h1 class="pt">%s</h1>' % head1]
    o.append('<div class="tw"><table dir="ltr" style="width:100%;border-collapse:collapse;font-size:14px"><tbody>')
    o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700;width:32%%">Date</td><td style="border:1px solid #bbb;padding:5px">%s</td></tr>' % E(en_date(r['match_date'])))
    if r['match_time']:
        o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Time</td><td style="border:1px solid #bbb;padding:5px">%s</td></tr>' % E(en_time(r['match_time'])))
    o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Competition</td><td style="border:1px solid #bbb;padding:5px">%s</td></tr>' % E(r['tour'] or ''))
    if r['stage']:
        o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Stage</td><td style="border:1px solid #bbb;padding:5px"><a href="../../p/st-%d.html">%s</a></td></tr>' % (r['stage_id'], E(r['stage'])))
    if r['grp']:
        o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Group</td><td style="border:1px solid #bbb;padding:5px"><a href="../../p/g-%d.html">%s</a></td></tr>' % (r['group_id'], E(r['grp'])))
    if r['venue_id']:
        v = db.execute('select name_ar from venues where id=?', (r['venue_id'],)).fetchone()
        if v: o.append('<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Venue</td><td style="border:1px solid #bbb;padding:5px">%s</td></tr>' % E(v[0]))
    o.append('</tbody></table></div>')
    if r['score_a'] is not None:
        win = 'a' if r['score_a'] > r['score_b'] else ('b' if r['score_b'] > r['score_a'] else '')
        def side(slug, nm, sc, iswin):
            mark = ' <span style="color:#0B7A3B;font-weight:900">✓</span>' if iswin else ''
            if slug:
                p = 't-%s.html' % slug
                if not os.path.exists(ROOT + '/en/p/' + p): p = '../../p/t-%s.html' % slug
                name_cell = '<a href="%s">%s</a>%s' % (p, E(nm), mark)
            else:
                name_cell = '%s%s' % (E(nm), mark)
            return ('<tr><td style="border:1px solid #bbb;padding:6px">%s</td>'
                    '<td style="border:1px solid #bbb;padding:6px;text-align:center;font-weight:900">%d</td></tr>'
                    % (name_cell, sc))
        o.append('<h2>Score</h2><div class="tw"><table dir="ltr" style="width:100%;max-width:520px;'
                 'border-collapse:collapse;font-size:16px"><thead><tr>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">Team</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">Score</th></tr></thead><tbody>'
                 + side(r['tas'], a, r['score_a'], win == 'a') + side(r['tbs'], b, r['score_b'], win == 'b')
                 + '</tbody></table></div>')
        o.append('<p><small>%s</small></p>' % ('Final' if r['status'] == 'finished' else E(r['status'] or '')))
    for tid, nm in ((r['team_a_id'], a), (r['team_b_id'], b)):
        c = coach_of(tid)
        if c:
            link = ('<a href="../../p/%s.html">%s</a>' % (E(c['slug']), E(c['name']))) if c['slug'] else E(c['name'])
            o.append('<p style="font-size:14px;font-weight:700">%s — head coach: %s</p>' % (E(nm), link))
    o.append('<p style="font-size:13px;color:#6b7280">Arabic page: <a href="../../p/m-%d.html">%s</a></p></div>' % (mid, E(plain1)))
    jl = json.dumps({"@context": "https://schema.org", "@type": "SportsEvent", "name": head1,
                     "startDate": r['match_date'], "eventStatus": "https://schema.org/EventScheduled",
                     "location": {"@type": "Place", "name": (db.execute('select name_ar from venues where id=?', (r['venue_id'],)).fetchone() or [''])[0] if r['venue_id'] else ''},
                     "url": en_url, "inLanguage": "en"}, ensure_ascii=False)
    page = head + "<div class='post-body entry-content float-container'>" + ''.join(o) + tail
    page = finish(page, title, desc, en_url, jl)
    out = ROOT + '/en/p/m-%d.html' % mid
    open(out, 'w', encoding='utf8').write(page)
    if os.path.exists(ROOT + '/p/m-%d.html' % mid):
        ar_pair(ROOT + '/p/m-%d.html' % mid, ar_url, en_url)
    sitemap_add(ROOT + '/sitemap-matches.xml', en_url)
    return out, len(page)


if __name__ == '__main__':
    kind = args[0]
    ids = [int(x) for x in args[1:] if x.isdigit()]
    for i in ids:
        out, n = (build_team(i) if kind == 'team' else build_match(i))
        print(out or 'skip (no slug) %d' % i, n)
