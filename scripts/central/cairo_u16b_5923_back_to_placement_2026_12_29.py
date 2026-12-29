# -*- coding: utf-8 -*-
"""Owner's correction (29 Dec 2026, via Main): الاهلي 90-58 الجزيرة belongs to the first placement
round of the Cairo U16 boys regional league, not to the elite championship.

Moves match 5923 back into tournament 5 «منطقة القاهرة ناشئين تحت 16 سنة», stage 318
«تحديد المراكز من الأول إلى الرابع», group 312 «الترتيب من الأول إلى الرابع».
The elite stage 341 keeps its two other matches. Idempotent.

Usage: cairo_u16b_5923_back_to_placement_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
MID = 5923
TID, SID, GID = 5, 318, 312

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

m = c.execute('select id,tournament_id,stage_id,group_id from matches where id=?', (MID,)).fetchone()
if not m:
    print('match %d missing' % MID)
    sys.exit(1)
if (m['tournament_id'], m['stage_id'], m['group_id']) == (TID, SID, GID):
    print('match %d already in t%d/s%d/g%d' % (MID, TID, SID, GID))
else:
    print('MOVE %d from t%s/s%s/g%s to t%d/s%d/g%d'
          % (MID, m['tournament_id'], m['stage_id'], m['group_id'], TID, SID, GID))
    if APPLY:
        c.execute('update matches set tournament_id=?, stage_id=?, group_id=? where id=?',
                  (TID, SID, GID, MID))

# group 312 must still hold all four teams
n = c.execute('select count(*) from group_teams where group_id=?', (GID,)).fetchone()[0]
print('group %d teams %d' % (GID, n))

left = c.execute('select id from matches where stage_id=341 order by id').fetchall()
print('stage 341 matches:', [r['id'] for r in left])

if APPLY:
    c.commit()
    print('done')
