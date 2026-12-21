# -*- coding: utf-8 -*-
"""WBLA 2026 champion line on the hub, the standings page and the results page, from the database.

The final is the tournament's last finished match; the winner is the champion and the loser the
runner-up. Nothing is written until that match has a score, so the line can never name a champion
the database does not support. Quarters come from box_team_stats when they are recorded.
Idempotent via <!--WBCH-->. Usage: wbla_champion.py ROOT
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
AR = '٠١٢٣٤٥٦٧٨٩'
ar = lambda n: ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
START, END = '<!--WBCH-->', '<!--/WBCH-->'
TID = 115

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
fin = db.execute("""select m.id, m.match_date, m.score_a, m.score_b, m.team_a_id ia, m.team_b_id ib,
                           ta.name_ar a, tb.name_ar b, v.name_ar vn
                    from matches m join stages s on s.id = m.stage_id
                    left join teams ta on ta.id = m.team_a_id left join teams tb on tb.id = m.team_b_id
                    left join venues v on v.id = m.venue_id
                    where s.tournament_id = ? and m.status = 'finished' and m.score_a is not null
                      and m.notes like 'النهائي —%'
                    order by m.match_date desc, m.match_time desc limit 1""", (TID,)).fetchone()
if not fin:
    print('wbla_champion: no finished final yet — nothing written')
    sys.exit(0)

a_won = fin['score_a'] > fin['score_b']
champ, champ_id = (fin['a'], fin['ia']) if a_won else (fin['b'], fin['ib'])
runner = fin['b'] if a_won else fin['a']
cs, rs = (fin['score_a'], fin['score_b']) if a_won else (fin['score_b'], fin['score_a'])

qs = {}
for r in db.execute("select team_id, q1, q2, q3, q4 from box_team_stats where match_id=?", (fin['id'],)):
    if None not in (r['q1'], r['q2'], r['q3'], r['q4']):
        qs[r['team_id']] = (r['q1'], r['q2'], r['q3'], r['q4'])
quarters = ''
if len(qs) == 2:
    cq, rq = qs.get(champ_id), qs.get(fin['ia'] if champ_id == fin['ib'] else fin['ib'])
    if cq and rq:
        quarters = ' · الأرباع: ' + '، '.join('%s–%s' % (ar(x), ar(y)) for x, y in zip(cq, rq))

def short(n):
    """«Al Ahly Sporting Club (الأهلي)» -> «الأهلي»: the line reads in Arabic like the rest of the page."""
    m = re.search(r'\(([^)]+)\)\s*$', n or '')
    return m.group(1) if m else (n or '')

line = ('<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
        'font-size:16px;text-align:center;margin:0 0 12px">🏆 البطل: %s — نهائي WBLA 2026: '
        '<a href="m-%d.html" style="color:#fff;text-decoration:underline">%s %s – %s %s</a> · '
        'الوصيف: %s%s</p>'
        % (E(short(champ)), fin['id'], E(short(champ)), ar(cs), ar(rs), E(short(runner)), E(short(runner)), E(quarters)))

# English and French versions of the same line (owner via Main, 21 Dec 2026): the standings and
# the tournament hub must name the champion in every language the site publishes.
lat = lambda n: re.sub(r'\s*\([^)]*\)\s*$', '', n or '').strip()
q_en = ''
if len(qs) == 2:
    cq, rq = qs.get(champ_id), qs.get(fin['ia'] if champ_id == fin['ib'] else fin['ib'])
    if cq and rq:
        q_en = ' · Quarters: ' + ', '.join('%d–%d' % (x, y) for x, y in zip(cq, rq))
line_en = ('<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
           'font-size:16px;text-align:center;margin:0 0 12px">🏆 Champion: %s — WBLA 2026 final: '
           '<a href="wbla-match-%d.html" style="color:#fff;text-decoration:underline">%s %d – %d %s</a> · '
           'Runner-up: %s%s</p>'
           % (E(lat(champ)), fin['id'], E(lat(champ)), cs, rs, E(lat(runner)), E(lat(runner)), q_en))
line_fr = ('<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
           'font-size:16px;text-align:center;margin:0 0 12px">🏆 Champion : %s — finale WBLA 2026 : '
           '<a href="wbla-match-%d.html" style="color:#fff;text-decoration:underline">%s %d – %d %s</a> · '
           'Vice-champion : %s%s</p>'
           % (E(lat(champ)), fin['id'], E(lat(champ)), cs, rs, E(lat(runner)), E(lat(runner)),
              q_en.replace(' · Quarters: ', ' · Quart-temps : ')))

for rel in ('p/wbla-2026.html', 'p/wbla-2026-standings.html', 'p/wbla-2026-results.html',
            'en/p/en-wbla-2026.html', 'en/p/en-wbla-2026-standings.html', 'en/p/en-wbla-2026-results.html',
            'fr/p/wbla-2026.html', 'fr/p/wbla-2026-classement.html', 'fr/p/wbla-2026-resultats.html'):
    line = line_fr if rel.startswith('fr/') else (line_en if rel.startswith('en/') else globals()['line'])
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('%s: missing' % rel); continue
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    i = s.find('<div class="wb-h">')
    at = -1
    if i >= 0:
        # the header box is <h1>…</h1><div class="sub2">…</div><div class="sub">…</div></div>
        j = i
        for _ in range(3):
            j = s.find('</div>', j)
            if j < 0:
                break
            j += len('</div>')
        at = j if j > 0 else -1
    if at < 0:
        at = s.find('</h1>')
        at = s.find('</div>', at) + len('</div>') if at >= 0 else -1
    if at < 0:
        print('%s: no anchor' % rel); continue
    io.open(p, 'w', encoding='utf8').write(s[:at] + START + line + END + s[at:])
    print('%s: champion = %s' % (rel, champ))
