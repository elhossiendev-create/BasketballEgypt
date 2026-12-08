# -*- coding: utf-8 -*-
"""English versions of the WBLA 2026 pages (hub + 12 clubs + Al Ahly schedule).
Mirrors the Arabic pages with proper English copy, hreflang pairs and cross-links.
Idempotent: rewrites the same 14 files every run.
Usage: wbla_en_pages.py ROOT
"""
import os, re, sys, html, json, sqlite3

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
B = 'https://egybasketball.com'
SHELL = ROOT + '/en/p/en-premier-men.html'
DATA = json.load(open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))
E = html.escape
GRP = {'المجموعة الأولى': 'Group A', 'المجموعة الثانية': 'Group B', 'المجموعة الثالثة': 'Group C'}
GROUPS = {'الأولى': 'Group A', 'الثانية': 'Group B', 'الثالثة': 'Group C'}

sh = open(SHELL, encoding='utf-8').read()
head = sh[:sh.find('<main')]
tail = sh[sh.find('</main>') + len('</main>'):]

CLUBS = DATA['clubs']
c = sqlite3.connect('/tmp/central/multi_v3.db')
GMAP = {'المجموعة الأولى': 'Group A', 'المجموعة الثانية': 'Group B', 'المجموعة الثالثة': 'Group C'}
for cl in CLUBS:
    r = c.execute("""select g.name_ar from group_teams gt join groups g on g.id=gt.group_id
        join stages s on s.id=g.stage_id join tournaments t on t.id=s.tournament_id
        where gt.team_id=? and t.name_ar like '%WBLA%'""", (cl['team_id'],)).fetchone()
    cl['group_en'] = GMAP.get(r[0], r[0]) if r else ''


def page(slug, title, desc, h1, body_html, ar_url):
    url = '%s/en/p/%s' % (B, slug)
    hd = head
    hd = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), hd, count=1)
    hd = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
                lambda m: m.group(1) + E(desc) + m.group(2), hd, count=1)
    hd = re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])',
                lambda m: m.group(1) + url + m.group(2), hd, count=1)
    for code, u in (('ar-EG', ar_url), ('en', url), ('x-default', ar_url)):
        tag = '<link rel="alternate" hreflang="%s" href="%s">' % (code, u)
        pat = r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % re.escape(code)
        hd = re.sub(pat, tag, hd, count=1) if re.search(pat, hd) else hd.replace('</head>', tag + '\n</head>', 1)
    for prop in ('og:title', 'twitter:title'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])'
                    % re.escape(prop), lambda m: m.group(1) + E(title) + m.group(2), hd)
    for prop in ('og:description', 'twitter:description'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])'
                    % re.escape(prop), lambda m: m.group(1) + E(desc) + m.group(2), hd)
    for prop in ('og:url',):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])'
                    % re.escape(prop), lambda m: m.group(1) + url + m.group(2), hd)
    hd = re.sub(r'(<meta[^>]*property=["\']og:locale["\'][^>]*content=["\'])[^"\']*(["\'])',
                lambda m: m.group(1) + 'en_US' + m.group(2), hd)
    hd = re.sub(r"<style>\.post-title\{[^}]*\}</style>\n?", "", hd)
    if 'post-title{display:block' not in hd:
        hd = hd.replace('</head>', "<style>.post-title{display:block!important;float:none!important;clear:both!important;width:100%!important;font-size:1.45em;margin:0 0 14px;font-weight:700;line-height:1.5}</style>\n</head>", 1)
    body = ("<main class='centered-bottom' id='main' role='main' tabindex='-1'>"
            "<h1 class='post-title entry-title'>%s</h1>"
            "<div class='post-body entry-content float-container'><div class='nw'>" % E(h1)) + body_html + \
           "<p class='src'><a href='%s'>النسخة العربية</a> · Arabic version of this page</p></div></div></main>" % ar_url
    open(os.path.join(ROOT, 'en/p', slug), 'w', encoding='utf-8').write(hd + body + tail)
    return slug


made = []
# ---- hub ----
rows = []
for cl in CLUBS:
    g = cl.get('group_en') or ''
    rows.append("<tr><td><a href='%s'>%s</a></td><td dir='ltr'>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                % ('en-wbla-club-%s.html' % cl['slug'], E(cl['en']), E(cl['code']), E(cl['country_en']),
                   E(cl['city_en']), E(g)))
hub = ("<p>The Women's Basketball League Africa 2026 (WBLA) is the continental club championship for women's "
       "basketball, organised by FIBA Africa. The 2026 edition is hosted in Cairo, Egypt, from 11 to 20 December 2026, "
       "with twelve clubs from across the continent.</p>"
       "<h2>The 12 clubs</h2>"
       "<table class='sup'><thead><tr><th>Club (official FIBA name)</th><th>Code</th><th>Country</th><th>City</th><th>Group</th></tr></thead><tbody>"
       + ''.join(rows) + "</tbody></table>"
       "<p>Every name above is the official spelling published by FIBA; each club page also lists the common short forms "
       "used in English and Arabic.</p>"
       "<h2>Al Ahly fixtures</h2>"
       "<table class='sup'><thead><tr><th>Date</th><th>Opponent</th><th>Time</th></tr></thead><tbody>"
       "<tr><td>Friday 11 December 2026</td><td>C.N.S.S. (DR Congo)</td><td>7:30 PM</td></tr>"
       "<tr><td>Sunday 13 December 2026</td><td>FBA (Côte d'Ivoire)</td><td>8:00 PM</td></tr>"
       "<tr><td>Tuesday 15 December 2026</td><td>Bravehearts (Malawi)</td><td>8:00 PM</td></tr>"
       "</tbody></table>"
       "<p style='background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9'>"
       "These times were reported by a single source (El Watan Sport, 8 December 2026). FIBA has not published the "
       "official schedule yet, so treat them as unconfirmed.</p>"
       "<h2>Links</h2><p><a href='en-wbla-2026-ahly-women-basketball-schedule.html'>Al Ahly match schedule</a></p>"
       "<p class='src'>Sources: <a href='https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/teams' rel='noopener nofollow'>FIBA WBLA 2026 team list</a>.</p>")
made.append(page('en-wbla-2026.html',
                 "WBLA 2026 in Cairo: the 12 clubs and Al Ahly fixtures | Egy Basketball",
                 "Women's Basketball League Africa 2026 in Cairo: all 12 clubs with their official FIBA names, countries, cities and Al Ahly's fixtures.",
                 "Women's Basketball League Africa 2026 (WBLA) in Cairo",
                 hub, B + '/p/wbla-2026.html'))

# ---- clubs ----
for cl in CLUBS:
    slug = 'en-wbla-club-%s.html' % cl['slug']
    alts = ', '.join(cl['alt_en'])
    venue = cl.get('venue_en') or ''
    rows = [('Official FIBA name', cl['en']), ('Short code', cl['code']),
            ('Country', cl['country_en']), ('City', cl['city_en'])]
    if venue:
        rows.append(('Home venue', venue))
    if cl.get('group_en'):
        rows.append(('Group', cl['group_en']))
    tbl = "<table class='sup'><thead><tr><th>Item</th><th>Detail</th></tr></thead><tbody>" + ''.join(
        "<tr><td>%s</td><td>%s</td></tr>" % (E(k), E(v)) for k, v in rows) + "</tbody></table>"
    body = ("<p>%s (%s) are a %s club from %s competing in the Women's Basketball League Africa 2026 in Cairo. "
            "The official FIBA spelling is <b dir='ltr'>%s</b>, code <b dir='ltr'>%s</b>.</p>"
            % (E(cl['en']), E(cl['code']), E(cl['country_en']), E(cl['city_en']), E(cl['en']), E(cl['code']))
            + "<h2>Club details</h2>" + tbl
            + "<h2>Also written as</h2><p>%s</p>" % E(alts)
            + "<p style='background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9'>"
              "Names, country and city come from the official FIBA team list and the championship's “Meet the Team” "
              "pages (December 2026).</p>"
            + "<h2>Links</h2><p><a href='en-wbla-2026.html'>WBLA 2026 hub: clubs, groups and fixtures</a> — "
              "<a href='en-wbla-2026-ahly-women-basketball-schedule.html'>Al Ahly match schedule</a></p>"
            + "<p class='src'>Source: <a href='https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/teams' rel='noopener nofollow'>FIBA WBLA 2026 team list</a>.</p>")
    made.append(page(slug, "%s — WBLA 2026: official name and details | Egy Basketball" % cl['en'],
                     "%s (%s) at the Women's Basketball League Africa 2026: official FIBA name, country, city, home venue and alternate spellings." % (cl['en'], cl['code']),
                     "%s — %s" % (cl['en'], cl['code']),
                     body, B + '/p/wbla-club-%s.html' % cl['slug']))

# ---- Al Ahly schedule ----
sched = ("<p>Al Ahly Sporting Club (AHL) represent Egypt at the Women's Basketball League Africa 2026 in Cairo. "
         "Their three group fixtures are listed below.</p>"
         "<table class='sup'><thead><tr><th>Date</th><th>Opponent</th><th>Time</th></tr></thead><tbody>"
         "<tr><td>Friday 11 December 2026</td><td>C.N.S.S. (DR Congo)</td><td>7:30 PM</td></tr>"
         "<tr><td>Sunday 13 December 2026</td><td>FBA — Friend's Basketball Association (Côte d'Ivoire)</td><td>8:00 PM</td></tr>"
         "<tr><td>Tuesday 15 December 2026</td><td>BRAVEHEARTS Basketball Club (Malawi)</td><td>8:00 PM</td></tr>"
         "</tbody></table>"
         "<p style='background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9'>"
         "Single source: these times were published by El Watan Sport on 8 December 2026. FIBA has not released the "
         "official schedule, so they are shown as unconfirmed.</p>"
         "<h2>Links</h2><p><a href='en-wbla-2026.html'>WBLA 2026 hub</a> — "
         "<a href='en-wbla-club-al-ahly.html'>Al Ahly Sporting Club</a></p>")
made.append(page('en-wbla-2026-ahly-women-basketball-schedule.html',
                 "Al Ahly at WBLA 2026: match schedule | Egy Basketball",
                 "Al Ahly's fixtures at the Women's Basketball League Africa 2026 in Cairo, with the source for each time.",
                 "Al Ahly at WBLA 2026: match schedule",
                 sched, B + '/p/wbla-2026-ahly-women-basketball-schedule.html'))

print('written', len(made))
for m in made: print(m)
