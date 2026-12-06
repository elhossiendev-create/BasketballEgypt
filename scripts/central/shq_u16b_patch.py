# -*- coding: utf-8 -*-
"""Rebuild the Sharqia U16 boys competition page fixtures table from the central DB.
Idempotent: the teams line and the fixtures tbody are regenerated from the DB each run.
Refuses to touch a page that holds any score (this page's table has no score column).
Usage: shq_u16b_patch.py [ROOT] [--dry]
"""
import sqlite3, sys, os, html, re, datetime

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
P = ROOT + '/p/z-shq-u16-boys.html'
TID = 31
E = html.escape

WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']  # Monday=0
CELL = 'border:1px solid #bbb;padding:4px;background:#FFF3EA'
HEAD = 'border:1px solid #bbb;padding:5px 8px;background:#FFD9BF;color:#1B2A41;font-weight:800'

db = sqlite3.connect('/tmp/central/multi_v3.db')
teams = db.execute("""select t.id,t.name_ar from teams t join tournament_teams tt on tt.team_id=t.id
  where tt.tournament_id=? order by t.id""", (TID,)).fetchall()
ms = db.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,
  ta.id,ta.name_ar,tb.id,tb.name_ar,v.name_ar
  from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
  left join venues v on v.id=m.venue_id
  where m.tournament_id=? order by m.match_date,m.match_time,m.id""", (TID,)).fetchall()

scored = [m for m in ms if m[4] is not None or m[5] is not None]
if scored:
    sys.exit('STOP: %d matches carry scores; this table has no score column - handle manually' % len(scored))

# team name -> page slug, from the h1 of existing t-shq-*-u16-boys pages only (never invented)
TP = {}
for f in os.listdir(ROOT + '/p'):
    if f.startswith('t-shq-') and f.endswith('-u16-boys.html'):
        s = open(ROOT + '/p/' + f, encoding='utf8').read()
        m = re.search(r"<h1 class=\"pt\">([^<]*)</h1>", s)
        if m:
            TP.setdefault(html.unescape(m.group(1)).strip(), f)

def team_cell(tid, nm):
    f = TP.get(nm)
    if f:
        return '<a class="tl" href="%s">%s</a>' % (f, E(nm))
    return E(nm)

teams_html = '، '.join(team_cell(tid, nm) for tid, nm in teams)

def time_ar(t):
    if not t:
        return ''
    h, mi = t.split(':')[:2]
    h = int(h)
    ap = 'م' if h >= 12 else 'ص'
    h12 = h % 12 or 12
    return '%02d:%s %s' % (h12, mi, ap)

rows = []
cur = None
for mid, d, tm, st, sa, sb, ia, na, ib, nb, vn in ms:
    if d != cur:
        cur = d
        dt = datetime.date.fromisoformat(d)
        rows.append('<tr><td colspan="4" style="%s">%s %02d/%02d | لم تُضف النتيجة بعد</td></tr>'
                    % (HEAD, WD[dt.weekday()], dt.day, dt.month))
    rows.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td></tr>'
                % (CELL, time_ar(tm), CELL, team_cell(ia, na), CELL, team_cell(ib, nb), CELL, E(vn) if vn else 'يُعلن لاحقاً'))
tbody = ''.join(rows)

s = open(P, encoding='utf8').read()
o = s

# 1) teams line
m = re.search(r'<p>الفرق: (.*?)</p>', s, re.S)
if not m:
    sys.exit('STOP: teams paragraph not found')
s = s[:m.start(1)] + teams_html + s[m.end(1):]

# 2) fixtures tbody (first tbody after the tournament details block)
k = s.find('id="g-6130dc"')
if k < 0:
    sys.exit('STOP: tournament details block not found')
i = s.find('<tbody>', k)
j = s.find('</tbody>', i)
if i < 0 or j < 0:
    sys.exit('STOP: tbody not found')
s = s[:i + len('<tbody>')] + tbody + s[j:]

print('teams:', len(teams), 'matches:', len(ms), 'rows:', len(rows), 'changed:', s != o)
if DRY:
    print('dry run, not written')
else:
    if s != o:
        open(P, 'w', encoding='utf8').write(s)
        print('written', P)
    else:
        print('no change')
