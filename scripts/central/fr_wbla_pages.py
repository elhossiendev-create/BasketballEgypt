# -*- coding: utf-8 -*-
"""French pages for the WBLA 2026 (owner via Main, 2026-12-14): /fr/p/ tournament page,
12 team pages and a results page, with ar/en/fr hreflang and a language switcher.
French copy written for readers, not word-for-word. Numbers come from the database.
Usage: fr_wbla_pages.py ROOT [--dry]
"""
import io, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
BASE = 'https://egybasketball.com'
CLUBS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']
BY_TEAM = {c['team_id']: c for c in CLUBS}
FR_COUNTRY = {'Egypt': 'Égypte', 'DR Congo': 'République démocratique du Congo', "Côte d'Ivoire": "Côte d'Ivoire",
              'Malawi': 'Malawi', 'Mozambique': 'Mozambique', 'Guinea': 'Guinée', 'Kenya': 'Kenya',
              'Rwanda': 'Rwanda', 'Angola': 'Angola', 'Cameroon': 'Cameroun', 'Nigeria': 'Nigéria'}
FR_CITY = {'Cairo': 'Le Caire', 'Kinshasa': 'Kinshasa', 'Abidjan': 'Abidjan', 'Lilongwe': 'Lilongwe',
           'Maputo': 'Maputo', 'Conakry': 'Conakry', 'Mombasa': 'Mombasa', 'Kigali': 'Kigali',
           'Luanda': 'Luanda', 'Yaoundé': 'Yaoundé', 'Lagos': 'Lagos'}
FR_MONTH = {12: 'décembre'}
FR_DAY = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
def htime(t):
    if not t:
        return '—'
    hh, mm = t.split(':')[:2]
    return '%dh%s' % (int(hh), mm)


def de(city):
    if city.startswith('Le '):
        return 'du ' + city[3:]
    if city[0] in 'AEIOUÉÈÊÎÔÀ':
        return "d'" + city
    return 'de ' + city


GROUP_FR = {275: 'Groupe A', 276: 'Groupe B', 277: 'Groupe C'}
GROUP_LINK = {275: 'groupe-a', 276: 'groupe-b', 277: 'groupe-c'}

db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
MATCHES = db.execute("""select m.id,m.match_date,m.match_time,m.group_id,m.score_a,m.score_b,m.status,
    m.team_a_id ia,m.team_b_id ib, v.name_ar venue, m.is_walkover
    from matches m left join venues v on v.id=m.venue_id where m.tournament_id=115
    order by m.match_date, ifnull(m.match_time,'99:99'), m.id""").fetchall()


def fr_date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return '%s %d %s %d' % (FR_DAY[d.weekday()], d.day, FR_MONTH[d.month], d.year)


def name(tid):
    c = BY_TEAM.get(tid)
    return c['en'] if c else 'Team %s' % tid


def slug(tid):
    c = BY_TEAM.get(tid)
    return 'equipe-%s.html' % c['slug'] if c else None


def standings(group_id):
    rows = {}
    for c in CLUBS:
        pass
    for m in MATCHES:
        if m['group_id'] != group_id or m['score_a'] is None:
            continue
        for tid in (m['ia'], m['ib']):
            rows.setdefault(tid, {'j': 0, 'g': 0, 'p': 0, 'pf': 0, 'pc': 0})
        a, b = m['ia'], m['ib']
        sa, sb = m['score_a'], m['score_b']
        rows[a]['j'] += 1; rows[b]['j'] += 1
        rows[a]['pf'] += sa; rows[a]['pc'] += sb
        rows[b]['pf'] += sb; rows[b]['pc'] += sa
        if sa > sb:
            rows[a]['g'] += 1
            if not m['is_walkover']:
                rows[b]['p'] += 1
        else:
            rows[b]['g'] += 1
            if not m['is_walkover']:
                rows[a]['p'] += 1
    for v in rows.values():
        v['pts'] = 2 * v['g'] + v['p']
    return sorted(rows.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pc']), -kv[1]['pf']))


TAGS_FR = ('#WBLA2026 #BasketballFeminin #Afrique #CotedIvoire #Cameroun #Congo')
TAGS_EN = ('#WBLA2026 #WomensBasketball #AfricaBasketball #EgyptBasketball #DRCongo #Guinea')
TAGS_AR = ('#WBLA2026 #كرة_السلة_سيدات #بطولة_إفريقيا_للأندية_سيدات #مصر #كوت_ديفوار #الكاميرون')


def tags_block():
    st = 'direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700'
    se = 'direction:ltr;text-align:left;font-size:14px;color:#E8590C;font-weight:700'
    return ('<!--FRTAGS--><p class="tags" style="%s">%s</p><p class="tags-en" style="%s">%s</p>'
            '<p class="tags-fr" style="%s">%s</p><!--/FRTAGS-->') % (st, TAGS_AR, se, TAGS_EN, se, TAGS_FR)


def switcher(ar, en, fr):
    return ('<p class="langs" style="font-size:14px;line-height:2;margin:8px 0 14px">'
            '<a href="%s" hreflang="ar" lang="ar">العربية</a> · '
            '<a href="%s" hreflang="en" lang="en">English</a> · '
            '<b>Français</b></p>') % (ar, en)


def head_from(src, lang_urls, title, desc, canonical, extra_schema=''):
    s = io.open(src, encoding='utf8').read()
    i = s.find('<div class="wb-h">')
    if i < 0:
        i = s.find('<h1')
        i = s.rfind('<', 0, i)
    shell = s[:i]
    shell = shell.replace("dir='ltr' lang='en'", "dir='ltr' lang='fr'").replace('dir="ltr" lang="en"', 'dir="ltr" lang="fr"')
    shell = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title.replace('&', '&amp;'), shell, flags=re.S)
    shell = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % desc.replace('"', '&quot;'), shell, count=1)
    shell = re.sub(r'<meta[^>]*property="og:title"[^>]*>', '<meta property="og:title" content="%s">' % title.replace('"', '&quot;'), shell, count=1)
    shell = re.sub(r'<meta[^>]*property="og:description"[^>]*>', '<meta property="og:description" content="%s">' % desc.replace('"', '&quot;'), shell, count=1)
    shell = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % canonical, shell, count=1)
    locale = ('<meta property="og:locale" content="fr_FR">'
              '<meta property="og:locale:alternate" content="ar_EG">'
              '<meta property="og:locale:alternate" content="en_US">')
    if re.search(r'<meta[^>]*property="og:locale"[^>]*>', shell):
        shell = re.sub(r'<meta[^>]*property="og:locale"[^>]*>', locale, shell, count=1)
    else:
        shell = shell.replace('</head>', locale + '</head>', 1)
    # hreflang trio
    shell = re.sub(r'<link[^>]*hreflang="[^"]*"[^>]*>', '', shell)
    trio = ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (l, u) for l, u in lang_urls)
    trio += '<link rel="alternate" hreflang="x-default" href="%s"/>' % lang_urls[0][1]
    shell = shell.replace('</head>', trio + extra_schema + '</head>')
    return shell


def write(path, html_text):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not DRY:
        io.open(p, 'w', encoding='utf8').write(html_text)


def tournament_page():
    ar = BASE + '/p/wbla-2026.html'
    en = BASE + '/en/p/en-wbla-2026.html'
    fr = BASE + '/fr/p/wbla-2026.html'
    title = "WBLA 2026 — Ligue africaine de basket-ball féminin au Caire (11-20 décembre)"
    desc = ("La Ligue africaine de basket-ball féminin 2026 se joue au Caire du 11 au 20 décembre : "
            "12 clubs venus de 11 pays, dont Al Ahly Sporting Club (Égypte), champion 2025 et club hôte. "
            "Groupes, calendrier, résultats et classement.")
    schema = ('<script type="application/ld+json">%s</script>' % json.dumps({
        '@context': 'https://schema.org', '@type': 'SportsEvent',
        'name': 'FIBA Women\'s Basketball League Africa 2026 (WBLA)',
        'startDate': '2026-12-11', 'endDate': '2026-12-20',
        'location': {'@type': 'Place', 'name': 'Le Caire, Égypte',
                     'address': {'@type': 'PostalAddress', 'addressLocality': 'Le Caire', 'addressCountry': 'Égypte'}},
        'url': fr, 'inLanguage': 'fr'}, ensure_ascii=False))
    shell = head_from(os.path.join(ROOT, 'en/p/en-wbla-2026.html'),
                      [('ar', ar), ('en', en), ('fr', fr)], title, desc, fr, schema)
    body = ['<div class="wb-h"><h1>WBLA 2026 — Ligue africaine de basket-ball féminin</h1>',
            '<div class="sub2">FIBA Women\'s Basketball League Africa 2026</div>',
            '<div class="sub">Le Caire, Égypte · 11-20 décembre 2026 · Al Ahly Sporting Club, hôte et champion 2025 · 12 équipes</div></div>',
            '<p>La Ligue africaine de basket-ball féminin 2026 (WBLA) réunit douze clubs au Caire, du 11 au 20 décembre 2026. '
            'Le champion en titre et le club hôte sont qualifiés d\'office ; les dix autres équipes sont passées par les '
            'tournois de qualification de zone. Al Ahly Sporting Club, club égyptien et tenant du titre, évolue à domicile.</p>',
            '<h2>Format de la compétition</h2>',
            '<p>Les douze équipes sont réparties en trois groupes de quatre. La phase de groupes se déroule du 11 au 16 décembre. '
            'Les quarts de finale sont programmés le 18 décembre, les demi-finales le 19 et la finale le 20 décembre. '
            'Chaque rencontre se joue en quatre quart-temps de dix minutes ; en cas d\'égalité à la fin du temps réglementaire, '
            'une ou plusieurs prolongations de cinq minutes départagent les deux équipes.</p>',
            '<p>Classement : victoire 2 points, défaite 1 point, forfait 0 point. À égalité de points, le point-average particulier '
            'puis le nombre de points marqués départagent les équipes.</p>']

    # pays participants
    body.append('<h2>Les pays représentés</h2><ul style="line-height:2">')
    seen = []
    for c in CLUBS:
        if c['country_en'] in seen:
            continue
        seen.append(c['country_en'])
        clubs = [x for x in CLUBS if x['country_en'] == c['country_en']]
        items = ', '.join('<a href="%s">%s</a>' % (slug(x['team_id']), x['en']) for x in clubs)
        body.append('<li><b>%s</b> : %s</li>' % (FR_COUNTRY[c['country_en']], items))
    body.append('</ul>')

    # groupes + classements
    body.append('<h2>Les groupes et les classements</h2>')
    for gid in (275, 276, 277):
        rows = standings(gid)
        if not rows:
            continue
        body.append('<h3 id="%s">%s</h3><table class="wb-t"><thead><tr><th>#</th><th>Équipe</th><th>J</th><th>G</th><th>P</th><th>Pts</th></tr></thead><tbody>' % (GROUP_LINK[gid], GROUP_FR[gid]))
        for i, (tid, v) in enumerate(rows, 1):
            c = BY_TEAM.get(tid)
            body.append('<tr><td>%d</td><td><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%d</td><td><b>%d</b></td></tr>'
                        % (i, slug(tid), c['en'] if c else tid, v['j'], v['g'], v['p'], v['pts']))
        body.append('</tbody></table>')

    # calendrier et résultats : à venir d'abord, puis les résultats du plus récent au plus ancien
    def _row(m):
        if m['score_a'] is None:
            score = 'à venir'
            statut = 'à venir'
        else:
            score = '%d-%d%s' % (m['score_a'], m['score_b'], ' (forfait)' if m['is_walkover'] else '')
            statut = 'forfait' if m['is_walkover'] else 'terminé'
        hh = htime(m['match_time'])
        aw = (m['score_a'] is not None and m['score_a'] > m['score_b'])
        bw = (m['score_a'] is not None and m['score_b'] > m['score_a'])
        a_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(m['ia'])) if aw else name(m['ia'])
        b_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(m['ib'])) if bw else name(m['ib'])
        return ('<p style="margin:4px 0">%s · <a href="%s">%s</a> — <b>%s</b> — <a href="%s">%s</a> · '
                '<small style="color:#8a6d3b">%s</small></p>'
                % (hh, slug(m['ia']) or '#', a_html, score, slug(m['ib']) or '#', b_html, statut))
    body.append('<h2>Calendrier et résultats</h2>')
    body.append('<h3 style="color:#E8590C">Matchs à venir</h3>')
    _up = sorted([m for m in MATCHES if m['score_a'] is None], key=lambda m: (m['match_date'], m['match_time'] or ''))
    for m in _up:
        body.append(_row(m))
    if not _up:
        body.append('<p>Aucun match à venir annoncé.</p>')
    body.append('<h3>Résultats de la phase de groupes (du plus récent au plus ancien)</h3>')
    _res = sorted([m for m in MATCHES if m['score_a'] is not None], key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True)
    _day = None
    for m in _res:
        if m['match_date'] != _day:
            _day = m['match_date']
            body.append('<h4 style="margin:10px 0 4px">%s</h4>' % fr_date(_day))
        body.append(_row(m))
    if not _res:
        body.append('<p>Aucun résultat enregistré.</p>')

    # vidéos
    body.append('<h2>Vidéos de présentation des équipes</h2><div style="display:flex;flex-wrap:wrap;gap:12px">')
    for c in CLUBS:
        v = '../media/wbla/wbla-%s-en.mp4' % c['slug']
        body.append('<div style="width:210px"><video controls playsinline preload="none" poster="../../media/wbla/wbla-%s-en.jpg" '
                    'style="width:100%%;border-radius:10px" aria-label="Vidéo de présentation — %s"><source src="../../media/wbla/wbla-%s-en.mp4" type="video/mp4"></video>'
                    '<p style="font-size:13px;margin:4px 0"><a href="%s">%s</a></p></div>'
                    % (c['slug'], c['en'], c['slug'], slug(c['team_id']), c['en']))
    body.append('</div>')
    body.append('<h2 id="resultats">Derniers résultats</h2>')
    fin = [m for m in MATCHES if m['score_a'] is not None]
    if not fin:
        body.append('<p>Aucun match terminé pour le moment.</p>')
    for m in fin:
        line = '%s %d-%d %s' % (name(m['ia']), m['score_a'], m['score_b'], name(m['ib']))
        if os.path.exists(os.path.join(ROOT, 'fr/p/wbla-match-%d.html' % m['id'])):
            line = '<a href="wbla-match-%d.html">%s</a>' % (m['id'], line)
        body.append('<p style="margin:4px 0">%s · %s · %s</p>' % (fr_date(m['match_date']), line,
                                                                  GROUP_FR.get(m['group_id'], '')))
    body.append('<p><a href="wbla-2026-resultats.html">Tous les résultats et les classements</a></p>')
    body.append('<p class="src">Source : liste officielle des équipes de la FIBA pour la WBLA 2026 (décembre 2026). '
                'Heures du Caire (UTC+2).</p>')
    write('fr/p/wbla-2026.html', shell + ''.join(body) + tags_block() + '</body></html>')


def team_page(c):
    tid = c['team_id']
    ar = BASE + '/p/wbla-club-%s.html' % c['slug']
    en = BASE + '/en/p/wbla-team-%s.html' % tid
    fr = BASE + '/fr/p/%s' % slug(tid)
    city = FR_CITY[c['city_en']]
    country = FR_COUNTRY[c['country_en']]
    at = ('au %s' % city[3:]) if city.startswith('Le ') else ('à %s' % city)
    title = "%s — basket-ball féminin %s, %s | WBLA 2026" % (c['en'], at, country)
    desc = ("%s — club de basket-ball féminin %s, %s, engagé dans la WBLA 2026 au Caire. "
            "Groupe, calendrier et résultats.") % (c['en'], at, country)
    shell = head_from(os.path.join(ROOT, 'en/p/wbla-team-%s.html' % tid),
                      [('ar', ar), ('en', en), ('fr', fr)], title, desc, fr)
    grp = None
    for m in MATCHES:
        if m['ia'] == tid or m['ib'] == tid:
            grp = m['group_id']
            break
    rows = ['<div class="wb-h"><h1>%s — basket-ball féminin %s, %s</h1>' % (c['en'], at, country),
            '<div class="sub" dir="rtl" lang="ar">%s</div></div>' % c['ar'],
            '<table class="wb-t" style="width:100%"><tbody>',
            '<tr><th>Pays</th><td>%s%s</td></tr>' % (country, '' if country == c['country_en'] else ' (%s)' % c['country_en']),
            '<tr><th>Ville</th><td>%s%s</td></tr>' % (city, '' if city == c['city_en'] else ' (%s)' % c['city_en']),
            '<tr><th>Nom officiel</th><td>%s</td></tr>' % c['en'],
            '<tr><th>Nom en arabe</th><td>%s</td></tr>' % c['ar']]
    if c.get('venue_ar'):
        rows.append('<tr><th>Salle</th><td dir="rtl" lang="ar">%s</td></tr>' % c['venue_ar'])
    if grp:
        rows.append('<tr><th>Groupe</th><td><a href="wbla-2026.html#%s">%s</a></td></tr>' % (GROUP_LINK[grp], GROUP_FR[grp]))
    rows.append('</tbody></table>')
    mine = [m for m in MATCHES if tid in (m['ia'], m['ib'])]
    if mine:
        rows.append('<h2>Calendrier et résultats</h2><ul style="line-height:2">')
        for m in mine:
            home = m['ia'] == tid
            opp = m['ib'] if home else m['ia']
            if m['score_a'] is None:
                own = 'à venir'
            else:
                own = ('%d-%d' % (m['score_a'], m['score_b'])) if home else ('%d-%d' % (m['score_b'], m['score_a']))
                if m['is_walkover']:
                    own += ' (forfait)'
            rows.append('<li>%s · %s · contre %s (%s) — <b>%s</b></li>' % (
                fr_date(m['match_date']), htime(m['match_time']), name(opp),
                'domicile' if home else 'extérieur', own))
        rows.append('</ul>')
    rows.append('<h2>Autres versions de cette page</h2><p><a href="%s" hreflang="ar" lang="ar">الصفحة بالعربية</a> · '
                '<a href="%s" hreflang="en" lang="en">English version</a> · <a href="wbla-2026.html">Toutes les équipes</a></p>'
                % (ar, en))
    rows.append('<p class="src">Source : liste officielle des équipes de la FIBA pour la WBLA 2026 (décembre 2026).</p>')
    write('fr/p/%s' % slug(tid), shell + ''.join(rows) + tags_block() + '</body></html>')


def results_page():
    ar = BASE + '/p/wbla-2026-results.html'
    en = BASE + '/en/p/en-wbla-2026-results.html'
    fr = BASE + '/fr/p/wbla-2026-resultats.html'
    title = "WBLA 2026 — résultats et classements (Le Caire, 11-20 décembre)"
    desc = ("Tous les résultats de la WBLA 2026 au Caire : scores, dates et classements des trois groupes, "
            "mis à jour au fil du tournoi.")
    shell = head_from(os.path.join(ROOT, 'en/p/en-wbla-2026.html'),
                      [('ar', ar), ('en', en), ('fr', fr)], title, desc, fr)
    body = ['<div class="wb-h"><h1>WBLA 2026 — résultats</h1><div class="sub">Le Caire, 11-20 décembre 2026</div></div>',
            ]
    up = sorted([m for m in MATCHES if m['score_a'] is None],
                key=lambda m: (m['match_date'], m['match_time'] or ''))
    if up:
        body.append('<h2 style="color:#E8590C">À venir</h2>')
        for m in up:
            body.append('<p style="margin:4px 0">%s · %s · <a href="%s">%s</a> — <a href="%s">%s</a> · %s</p>' % (
                fr_date(m['match_date']), htime(m['match_time']),
                slug(m['ia']) or '#', name(m['ia']), slug(m['ib']) or '#', name(m['ib']),
                GROUP_FR.get(m['group_id'], '')))
    body.append('<h2>Résultats (du plus récent au plus ancien)</h2>')
    day = None
    for m in sorted(MATCHES, key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True):
        if m['score_a'] is None:
            continue
        if m['match_date'] != day:
            day = m['match_date']
            body.append('<h2>%s</h2>' % fr_date(day))
        aw = (m['score_a'] is not None and m['score_a'] > m['score_b'])
        bw = (m['score_a'] is not None and m['score_b'] > m['score_a'])
        a_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(m['ia'])) if aw else name(m['ia'])
        b_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(m['ib'])) if bw else name(m['ib'])
        has_fr = os.path.exists(os.path.join(ROOT, 'fr/p/wbla-match-%d.html' % m['id']))
        score_html = ('<a href="wbla-match-%d.html"><b>%d-%d%s</b></a>' if has_fr else '<b>%d-%d%s</b>') % (
            (m['id'], m['score_a'], m['score_b'], ' (forfait)' if m['is_walkover'] else '') if has_fr
            else (m['score_a'], m['score_b'], ' (forfait)' if m['is_walkover'] else ''))
        body.append('<p style="margin:4px 0">%s · <a href="%s">%s</a> %s <a href="%s">%s</a> · %s</p>' % (
            htime(m['match_time']), slug(m['ia']) or '#', a_html, score_html,
            slug(m['ib']) or '#', b_html, GROUP_FR.get(m['group_id'], '')))
    body.append('<h2>Classements</h2>')
    for gid in (275, 276, 277):
        rows = standings(gid)
        if not rows:
            continue
        body.append('<h3 id="%s">%s</h3><table class="wb-t"><thead><tr><th>#</th><th>Équipe</th><th>J</th><th>G</th><th>P</th>'
                    '<th>Pts pour</th><th>Pts contre</th><th>Diff.</th><th>Pts</th></tr></thead><tbody>' % (GROUP_LINK[gid], GROUP_FR[gid]))
        for i, (tid, v) in enumerate(rows, 1):
            body.append('<tr><td>%d</td><td><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'
                        % (i, slug(tid), name(tid), v['j'], v['g'], v['p'], v['pf'], v['pc'], v['pf'] - v['pc'], v['pts']))
        body.append('</tbody></table>')
    write('fr/p/wbla-2026-resultats.html', shell + ''.join(body) + tags_block() + '</body></html>')


tournament_page()
for c in CLUBS:
    team_page(c)
results_page()
print('fr pages written:', 2 + len(CLUBS))
