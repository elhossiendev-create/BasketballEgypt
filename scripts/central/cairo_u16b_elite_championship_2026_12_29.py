# -*- coding: utf-8 -*-
"""Owner's correction (29 Dec 2026): the two «دور النخبة» results belong to the Cairo U16 boys
ELITE championship, not to the regional league (tournament 5).

Creates the elite competition with its «دور النخبة» stage when it is missing, moves matches 5934
(Green Hills 43-42 Wadi Degla El Nakheel) and 5936 (Madinat Nasr B 36-48 Heliopolis B) into it, and
drops the «دور النخبة» stage that was created under tournament 5 once it is empty.
Idempotent. Usage: cairo_u16b_elite_championship_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
NAME = 'بطولة النخبة — ناشئين تحت ١٦ سنة'
NAME_EN = 'Cairo elite championship — U16 boys'
MOVES = (5934, 5936)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
t = c.execute('select id from tournaments where name_ar=?', (NAME,)).fetchone()
if t:
    tid = t['id']
    print('tournament exists', tid)
else:
    print('TOURNAMENT +', NAME)
    tid = None
    if APPLY:
        tid = c.execute("""insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,name_en,status)
                           values(1,2,3,1,?,?,'active')""", (NAME, NAME_EN)).lastrowid
if APPLY and tid:
    c.execute('update tournaments set name_en=coalesce(nullif(name_en,\'\'),?) where id=?', (NAME_EN, tid))
s = c.execute("select id from stages where tournament_id=? and name_ar='دور النخبة'", (tid,)).fetchone() if tid else None
if s:
    sid = s['id']
    print('stage exists', sid)
else:
    print('STAGE + دور النخبة')
    sid = None
    if APPLY:
        sid = c.execute("""insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type)
                           values(?,'دور النخبة',1,0,'knockout')""", (tid,)).lastrowid
for mid in MOVES:
    row = c.execute('select id,tournament_id,stage_id from matches where id=?', (mid,)).fetchone()
    if not row:
        print('missing match', mid)
        continue
    if row['tournament_id'] == tid and row['stage_id'] == sid:
        print('already there', mid)
        continue
    print('MOVE', mid, 'from t%s/s%s to t%s/s%s' % (row['tournament_id'], row['stage_id'], tid, sid))
    if APPLY:
        c.execute('update matches set tournament_id=?, stage_id=? where id=?', (tid, sid, mid))
# drop the now-empty stage under tournament 5
old = c.execute("select id from stages where tournament_id=5 and name_ar='دور النخبة'").fetchone()
if old:
    n = c.execute('select count(*) from matches where stage_id=?', (old['id'],)).fetchone()[0]
    print('old stage', old['id'], 'matches', n)
    if APPLY and n == 0:
        c.execute('delete from stages where id=?', (old['id'],))
        print('old stage deleted')
if APPLY:
    c.commit()
    print('tournament', tid, 'stage', sid)
