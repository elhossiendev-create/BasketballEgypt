# -*- coding: utf-8 -*-
"""Build the three missing French WBLA pages (matchs, calendrier, classement) from the DB,
using the French results page as the site shell. No invented data: statuses and scores come
from matches; the hall name is left out (venue unconfirmed in Latin form).
Usage: gen_wbla_fr_pages.py ROOT
"""
import html, io, os, re, sqlite3, sys, json
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld


R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/') + '/'
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
TID = 115
SHELL = clean_shell(io.open(R + 'fr/p/wbla-2026-resultats.html', encoding='utf-8').read())

teams = {r['id']: r['name_en'] for r in db.execute(
    "select id, name_en from teams where id in (select team_a_id from matches where tournament_id=? union select team_b_id from matches where tournament_id=?)", (TID, TID))}
groups = {}
for r in db.execute("select g.id, g.ordinal from groups g join stages s on s.id=g.stage_id where s.tournament_id=?", (TID,)):
    groups[r['id']] = 'ABC'[r['ordinal'] - 1] if r['ordinal'] <= 3 else str(r['ordinal'])
rows = db.execute("""select m.id,m.match_date,m.match_time,m.group_id,m.team_a_id,m.team_b_id,m.status,
                     m.score_a,m.score_b,m.is_walkover from matches m where m.tournament_id=?
                     order by m.match_date,m.match_time,m.id""", (TID,)).fetchall()

FR_M = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
def frdate(d):
    y, m, dd = d.split('-')
    return '%d %s %s' % (int(dd), FR_M[int(m) - 1], y)

def status(r):
    if r['status'] == 'finished':
        return 'Forfait' if r['is_walkover'] else 'Terminé'
    if r['status'] == 'cancelled': return 'Annulé'
    if r['status'] == 'postponed': return 'Reporté'
    return 'À venir'

def score(r):
    if r['status'] == 'finished' and r['score_a'] is not None:
        return '%d-%d' % (r['score_a'], r['score_b'])
    return '—'

def match_name(r):
    return '%s – %s' % (E(teams.get(r['team_a_id'], '?')), E(teams.get(r['team_b_id'], '?')))

def head_block(title, sub):
    return ('<div class="wb-h"><h1>%s</h1><div class="sub2">FIBA Women\'s Basketball League Africa 2026</div>'
            '<div class="sub">Le Caire, Égypte · 11-20 décembre 2026 · 12 équipes</div></div>' % E(title))

def table(headers, body_rows):
    th = ''.join('<th>%s</th>' % h for h in headers)
    tr = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in row) for row in body_rows)
    return '<div class="tw"><table class="wb-t"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, tr)

NAV = ('<p style="font-size:14px;line-height:2">'
       '<a class="wb-a" href="wbla-2026.html">Tournoi</a> · '
       '<a class="wb-a" href="wbla-2026-matchs.html">Tous les matchs</a> · '
       '<a class="wb-a" href="wbla-2026-calendrier.html">Calendrier</a> · '
       '<a class="wb-a" href="wbla-2026-classement.html">Classement</a> · '
       '<a class="wb-a" href="wbla-2026-resultats.html">Résultats</a></p>')

def content_matchs():
    body = [[frdate(r['match_date']), r['match_time'] or '—', groups.get(r['group_id'], ''),
             '<a class="wb-a" href="wbla-match-%d.html">%s</a>' % (r['id'], match_name(r)), score(r), status(r)] for r in rows]
    return (head_block('Tous les matchs de la WBLA 2026', '')
            + NAV +
            '<p>Les 18 matchs de la phase de groupes, du 11 au 16 décembre 2026. Les scores ne figurent que pour les matchs terminés.</p>'
            + table(['Date', 'Heure', 'Groupe', 'Match', 'Score', 'Statut'], body)
            + '<p style="font-size:13px;color:#555">Heures locales du Caire. Source : programme officiel de la FIBA pour la WBLA 2026.</p>')

def content_calendrier():
    out = [head_block('Calendrier de la WBLA 2026', ''), NAV]
    days = {}
    for r in rows: days.setdefault(r['match_date'], []).append(r)
    for d in sorted(days):
        out.append('<h2>%s</h2>' % E(frdate(d)))
        out.append(table(['Heure', 'Groupe', 'Match', 'Statut'],
                         [[r['match_time'] or '—', groups.get(r['group_id'], ''),
                           '<a class="wb-a" href="wbla-match-%d.html">%s</a>' % (r['id'], match_name(r)), status(r)]
                          for r in days[d]]))
    out.append('<p style="font-size:13px;color:#555">Phase de groupes : 11-16 décembre 2026. Les phases finales se jouent du 17 au 20 décembre 2026.</p>')
    return ''.join(out)

def content_classement():
    out = [head_block('Classement de la WBLA 2026', ''), NAV,
           '<p>Classement des groupes après les matchs joués. Une victoire vaut 2 points, une défaite 1 point.</p>']
    wd = {r[0] for r in db.execute("select s.team_id from standings s where s.group_id in "
          "(select g.id from groups g join stages st on st.id=g.stage_id where st.tournament_id=?) "
          "and coalesce(s.withdrawn,0)=1", (TID,))}
    for gid in sorted(groups):
        st = {}
        for r in rows:
            if r['group_id'] != gid or r['status'] != 'finished' or r['score_a'] is None: continue
            if r['team_a_id'] in wd or r['team_b_id'] in wd: continue
            for tid in (r['team_a_id'], r['team_b_id']):
                st.setdefault(tid, dict(p=0, w=0, l=0, pts=0, pf=0, pa=0))
            a, b = st[r['team_a_id']], st[r['team_b_id']]
            a['p'] += 1; b['p'] += 1
            a['pf'] += r['score_a']; a['pa'] += r['score_b']; b['pf'] += r['score_b']; b['pa'] += r['score_a']
            if r['score_a'] > r['score_b']: a['w'] += 1; a['pts'] += 2; b['l'] += 1; b['pts'] += 1
            else: b['w'] += 1; b['pts'] += 2; a['l'] += 1; a['pts'] += 1
        order = sorted(st.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
        body = [[str(i + 1), E(teams.get(tid, '?')), str(v['p']), str(v['w']), str(v['l']),
                 '%d (%+d)' % (v['pts'], v['pf'] - v['pa'])] for i, (tid, v) in enumerate(order)]
        out.append('<h2>Groupe %s</h2>' % groups[gid])
        out.append(table(['#', 'Équipe', 'J', 'G', 'P', 'Pts (diff.)'], body))
    out.append('<p style="font-size:13px;color:#555">Classement calculé uniquement à partir des matchs terminés enregistrés. '
               'Bravehearts s\'est retiré : ses matchs restants sont annulés et l\'équipe ne prend pas de place au classement.</p>')
    return ''.join(out)

def build(path, title, desc, content, alt_ar, alt_en):
    s = SHELL
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://egybasketball.com/fr/p/' + path + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="alternate" hreflang="ar" href=")[^"]*(")', lambda m: m.group(1) + 'https://egybasketball.com/' + alt_ar + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="alternate" hreflang="en" href=")[^"]*(")', lambda m: m.group(1) + 'https://egybasketball.com/' + alt_en + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="alternate" hreflang="fr" href=")[^"]*(")', lambda m: m.group(1) + 'https://egybasketball.com/fr/p/' + path + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(")', lambda m: m.group(1) + 'https://egybasketball.com/' + alt_ar + m.group(2), s, count=1)
    i = s.find('<div class="wb-h"'); j = s.find('<!--WFAQ-->')
    if i < 0 or j < 0: raise SystemExit('shell anchors missing for ' + path)
    s = s[:i] + content + s[j:]
    io.open(R + 'fr/p/' + path, 'w', encoding='utf-8').write(s)
    print('built', path, len(s))

build('wbla-2026-matchs.html', 'WBLA 2026 — tous les matchs (Le Caire, 11-20 décembre)',
      'Tous les matchs de la WBLA 2026 au Caire : dates, heures, groupes et scores des 24 rencontres de la phase de groupes.',
      content_matchs(), 'p/wbla-2026-matches.html', 'en/p/wbla-2026-matches.html')
build('wbla-2026-calendrier.html', 'WBLA 2026 — calendrier des matchs (Le Caire)',
      'Calendrier jour par jour de la WBLA 2026 au Caire, du 11 au 16 décembre 2026, avec heures et statut de chaque match.',
      content_calendrier(), 'p/wbla-2026-schedule.html', 'en/p/en-wbla-2026-schedule.html')
build('wbla-2026-classement.html', 'WBLA 2026 — classement des groupes',
      'Classement des trois groupes de la WBLA 2026 au Caire, calculé à partir des matchs terminés.',
      content_classement(), 'p/wbla-2026-standings.html', 'en/p/en-wbla-2026-standings.html')
