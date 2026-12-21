# -*- coding: utf-8 -*-
"""French match pages for the WBLA 2026: /fr/p/wbla-match-<id>.html for every match with a result.

Built from the database plus the official record (scripts/central/wbla_official.json, which holds the
quarter scores read from the FIBA game page). Same shell, hashtag block (ar/en/fr) and language
switcher as the other French WBLA pages, with the ar/en/fr hreflang trio.

Usage: fr_wbla_match_pages.py ROOT [--dry]
"""
import datetime
import io
import json
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
BASE = 'https://egybasketball.com'
CLUBS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']
BY_TEAM = {c['team_id']: c for c in CLUBS}
OFF = {m['match_id']: m for m in json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_official.json'), encoding='utf8'))['matches']}
LANGS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_langs.json'), encoding='utf8'))['countries']


def langs_for(m):
    """Owner rule 2026-12-14: the page follows the countries of the two teams. Arabic always."""
    out = {'ar'}
    for tid in (m['ia'], m['ib']):
        c = BY_TEAM.get(tid)
        out |= set(LANGS.get(c['country_en'], []) if c else [])
    return out
FR_MONTH = {12: 'décembre', 1: 'janvier', 2: 'février', 11: 'novembre'}
FR_DAY = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
GROUP_FR = {275: 'Groupe A', 276: 'Groupe B', 277: 'Groupe C'}
FR_VENUE = {'صالة الأمير عبد الله الفيصل – الجزيرة': 'Salle Prince Abdallah Al Faisal',
            'صالة الأمير عبد الله الفيصل': 'Salle Prince Abdallah Al Faisal'}


def htime(t):
    if not t:
        return '—'
    hh, mm = t.split(':')[:2]
    return '%dh%s' % (int(hh), mm)


def fr_date(iso):
    d = datetime.date.fromisoformat(iso)
    return '%s %d %s %d' % (FR_DAY[d.weekday()], d.day, FR_MONTH[d.month], d.year)


def name(tid):
    c = BY_TEAM.get(tid)
    return c['en'] if c else 'Équipe %s' % tid


def slug(tid):
    c = BY_TEAM.get(tid)
    return 'equipe-%s.html' % c['slug'] if c else None


db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
MATCHES = db.execute("""select m.id,m.match_date,m.match_time,m.group_id,m.score_a,m.score_b,m.status,
    m.team_a_id ia,m.team_b_id ib, v.name_ar venue, m.is_walkover
    from matches m left join venues v on v.id=m.venue_id where m.tournament_id=115
    order by m.match_date, ifnull(m.match_time,'99:99'), m.id""").fetchall()


def standings(group_id):
    rows = {}
    for m in MATCHES:
        if m['group_id'] != group_id or m['score_a'] is None:
            continue
        a, b = m['ia'], m['ib']
        for tid in (a, b):
            rows.setdefault(tid, {'j': 0, 'g': 0, 'p': 0, 'pf': 0, 'pc': 0})
        sa, sb = m['score_a'], m['score_b']
        rows[a]['j'] += 1
        rows[b]['j'] += 1
        rows[a]['pf'] += sa
        rows[a]['pc'] += sb
        rows[b]['pf'] += sb
        rows[b]['pc'] += sa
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


TAGS_FR = '#WBLA2026 #BasketballFeminin #Afrique #CotedIvoire #Cameroun #Congo'
TAGS_EN = '#WBLA2026 #WomensBasketball #AfricaBasketball #EgyptBasketball #DRCongo #Guinea'
TAGS_AR = '#WBLA2026 #كرة_السلة_سيدات #بطولة_إفريقيا_للأندية_سيدات #مصر #كوت_ديفوار #الكاميرون'


def tags_block():
    st = 'direction:rtl;text-align:right;font-size:14px;color:#1B2A41;font-weight:700'
    se = 'direction:ltr;text-align:left;font-size:14px;color:#E8590C;font-weight:700'
    return ('<!--FRTAGS--><p class="tags" style="%s">%s</p><p class="tags-en" style="%s">%s</p>'
            '<p class="tags-fr" style="%s">%s</p><!--/FRTAGS-->') % (st, TAGS_AR, se, TAGS_EN, se, TAGS_FR)


def switcher(ar, en):
    return ('<p class="langs" style="font-size:14px;line-height:2;margin:8px 0 14px">'
            '<a href="%s" hreflang="ar" lang="ar">العربية</a> · '
            '<a href="%s" hreflang="en" lang="en">English</a> · <b>Français</b></p>') % (ar, en)


def head_from(src, lang_urls, title, desc, canonical, extra_schema=''):
    s = io.open(src, encoding='utf8').read()
    i = s.find('<div class="wb-h">')
    if i < 0:
        i = s.find('<h1')
        i = s.rfind('<', 0, i)
    shell = s[:i]
    # the shell is copied from /en/p/, so every relative link in it must be resolved against that
    # page before it lands under /fr/p/ (otherwise the nav points at files that do not exist there)
    from urllib.parse import urljoin
    _base = 'https://egybasketball.com/en/p/en-wbla-2026.html'
    shell = re.sub(r'''(href|src)=(['"])(?!/|https?:|#|mailto:|tel:|data:)([^'"]+)\2''',
                   lambda mm: '%s=%s%s%s' % (mm.group(1), mm.group(2),
                                             urljoin(_base, mm.group(3)), mm.group(2)), shell)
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
    shell = re.sub(r'<link[^>]*hreflang="[^"]*"[^>]*>', '', shell)
    trio = ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (l, u) for l, u in lang_urls)
    trio += '<link rel="alternate" hreflang="x-default" href="%s"/>' % lang_urls[0][1]
    shell = shell.replace('</head>', trio + extra_schema + '</head>')
    return shell


def write(path, text):
    if not DRY:
        io.open(os.path.join(ROOT, path), 'w', encoding='utf8').write(text)


def match_page(m):
    mid = m['id']
    a, b = m['ia'], m['ib']
    sa, sb = m['score_a'], m['score_b']
    grp = GROUP_FR.get(m['group_id'], '')
    venue = FR_VENUE.get(m['venue'], m['venue'] or '')
    ar = '%s/p/m-%d.html' % (BASE, mid)
    en = '%s/en/p/wbla-match-%d.html' % (BASE, mid)
    fr = '%s/fr/p/wbla-match-%d.html' % (BASE, mid)
    title = '%s %d-%d %s | WBLA 2026, %s' % (name(a), sa, sb, name(b), grp)
    desc = ('%s %d-%d %s — WBLA 2026, %s, %s, %s. Score, quarts-temps et classement du groupe.'
            % (name(a), sa, sb, name(b), grp, fr_date(m['match_date']), htime(m['match_time'])))
    schema = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"SportsEvent",'
              '"name":"%s vs %s","sport":"Basketball","startDate":"%s","eventStatus":"https://schema.org/EventCompleted",'
              '"location":{"@type":"Place","name":"%s","address":{"@type":"PostalAddress","addressLocality":"Le Caire","addressCountry":"EG"}},'
              '"url":"%s","inLanguage":"fr"}</script>'
              % (name(a), name(b), m['match_date'], venue.replace('"', ''), fr))
    shell = head_from(os.path.join(ROOT, 'en/p/en-wbla-2026.html'),
                      [('ar', ar), ('en', en), ('fr', fr)], title, desc, fr, schema)
    aw, bw = sa > sb, sb > sa
    a_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(a)) if aw else name(a)
    b_html = ('<b style="color:#0B7A3B">%s ✓</b>' % name(b)) if bw else name(b)
    body = ['<div class="wb-h"><h1>%s <span style="color:#E8590C">%d-%d</span> %s</h1>'
            '<div class="sub">WBLA 2026 · %s · %s · %s</div></div>'
            % (name(a), sa, sb, name(b), grp, fr_date(m['match_date']), htime(m['match_time'])),
            switcher(ar, en)]
    body.append('<p style="font-size:20px;margin:10px 0"><a href="%s">%s</a> <b>%d</b> – <b>%d</b> <a href="%s">%s</a>%s</p>'
                % (slug(a) or '#', a_html, sa, sb, slug(b) or '#', b_html, ' <i>(forfait)</i>' if m['is_walkover'] else ''))
    off = OFF.get(mid)
    qa = qb = None
    if off and off.get('quarters'):
        qa, qb = off['quarters']['a'], off['quarters']['b']
    else:
        # the FIBA json does not carry every game: fall back to the quarters recorded in the DB
        bq = {r['team_id']: r for r in db.execute(
            "select team_id,q1,q2,q3,q4 from box_team_stats where match_id=?", (mid,))}
        ra, rb = bq.get(m['ia']), bq.get(m['ib'])
        if ra and rb and None not in (ra['q1'], ra['q2'], ra['q3'], ra['q4'],
                                      rb['q1'], rb['q2'], rb['q3'], rb['q4']):
            qa, qb = (ra['q1'], ra['q2'], ra['q3'], ra['q4']), (rb['q1'], rb['q2'], rb['q3'], rb['q4'])
    if qa and qb:
        body.append('<h2>Quarts-temps</h2><table class="wb-t"><thead><tr><th>Quart</th><th>%s</th><th>%s</th></tr></thead><tbody>'
                    % (name(a), name(b)))
        for i in range(4):
            body.append('<tr><td>Q%d</td><td>%d</td><td>%d</td></tr>' % (i + 1, qa[i], qb[i]))
        body.append('<tr><td><b>Total</b></td><td><b>%d</b></td><td><b>%d</b></td></tr></tbody></table>' % (sum(qa), sum(qb)))
    body.append('<h2>Informations sur le match</h2><ul>'
                '<li>Date : %s</li><li>Heure : %s (heure du Caire)</li><li>Salle : %s</li>'
                '<li>Compétition : WBLA 2026, %s</li><li>Statut : %s</li></ul>'
                % (fr_date(m['match_date']), htime(m['match_time']), venue, grp,
                   'Terminé' if m['status'] == 'finished' else ('Annulé' if m['status'] == 'cancelled' else 'À venir')))
    rows = standings(m['group_id'])
    if rows:
        body.append('<h2>Classement du %s</h2><table class="wb-t"><thead><tr><th>#</th><th>Équipe</th><th>J</th><th>G</th><th>P</th>'
                    '<th>Pts pour</th><th>Pts contre</th><th>Diff.</th><th>Pts</th></tr></thead><tbody>' % grp)
        for i, (tid, v) in enumerate(rows, 1):
            body.append('<tr><td>%d</td><td><a href="%s">%s</a></td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'
                        % (i, slug(tid), name(tid), v['j'], v['g'], v['p'], v['pf'], v['pc'], v['pf'] - v['pc'], v['pts']))
        body.append('</tbody></table>')
    body.append('<h2>Autres versions de cette page</h2><p><a href="%s" hreflang="ar" lang="ar">الصفحة بالعربية</a> · '
                '<a href="%s" hreflang="en" lang="en">English version</a> · '
                '<a href="wbla-2026-resultats.html">Tous les résultats</a> · '
                '<a href="wbla-2026.html">La compétition</a></p>' % (ar, en))
    write('fr/p/wbla-match-%d.html' % mid, shell + ''.join(body) + tags_block() + '</body></html>')
    return mid


ids = []
skipped = []
for m in MATCHES:
    if m['score_a'] is None:
        continue
    _is_final = bool(db.execute("select 1 from matches where id=? and notes like 'النهائي —%'",
                                (m['id'],)).fetchone())
    if 'fr' not in langs_for(m) and not _is_final:
        # owner rule: no French page when neither team comes from a French-speaking country.
        # The final is the exception (owner via Main, 21 Dec 2026): the deciding match of the
        # competition gets a French page whatever the two countries are.
        stale = os.path.join(ROOT, 'fr/p/wbla-match-%d.html' % m['id'])
        if os.path.exists(stale) and not DRY:
            os.remove(stale)
        skipped.append(m['id'])
        continue
    ids.append(match_page(m))
print('fr match pages written:', len(ids), ids)
if skipped:
    print('  no French page (neither team French-speaking):', skipped)
