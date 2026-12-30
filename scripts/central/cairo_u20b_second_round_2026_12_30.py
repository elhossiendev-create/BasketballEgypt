# -*- coding: utf-8 -*-
"""Owner's correction (30 Dec 2026, via Main): the two 29 Dec results of the Cairo U20 boys finals
(الجزيرة 48-70 المصرية للاتصالات, الاهلي 84-67 مصر للتأمين) are the first day of the SECOND
round-robin, not of the first one.

Creates the stage «الدورة المجمعة الثانية» under tournament 13 «منطقة القاهرة شباب تحت 20 سنة»
with its «المراكز 1-4» group (the four teams of the 1-4 group of stage 259), and moves matches
5920 and 5921 into it. Stage 259 keeps the first round-robin (15-19 Dec). Idempotent.

Usage: cairo_u20b_second_round_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR = 13
STAGE_NAME = 'الدورة المجمعة الثانية'
GROUP_NAME = 'المراكز 1-4'
MOVES = (5920, 5921)
SRC_GROUP = 289          # the 1-4 group of the first round-robin (stage 259)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

st = c.execute('select id from stages where tournament_id=? and name_ar=?', (TOUR, STAGE_NAME)).fetchone()
if st:
    sid = st['id']
    print('stage exists', sid)
else:
    sid = None
    print('STAGE +', STAGE_NAME)
    if APPLY:
        ordinal = (c.execute('select max(ordinal) from stages where tournament_id=?', (TOUR,)).fetchone()[0] or 0) + 1
        sid = c.execute("""insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type)
                           values(?,?,?,1,'league')""", (TOUR, STAGE_NAME, ordinal)).lastrowid

g = c.execute('select id from groups where stage_id=? and name_ar=?', (sid, GROUP_NAME)).fetchone() if sid else None
if g:
    gid = g['id']
    print('group exists', gid)
else:
    gid = None
    print('GROUP +', GROUP_NAME)
    if APPLY and sid:
        gid = c.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,0)',
                        (sid, GROUP_NAME)).lastrowid
        for r in c.execute('select team_id from group_teams where group_id=?', (SRC_GROUP,)).fetchall():
            c.execute('insert or ignore into group_teams(group_id,team_id) values(?,?)', (gid, r['team_id']))
        print('  teams copied from group', SRC_GROUP)

for mid in MOVES:
    r = c.execute('select id,tournament_id,stage_id,group_id from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing match', mid)
        continue
    if (r['stage_id'], r['group_id']) == (sid, gid):
        print('already there', mid)
        continue
    print('MOVE %d from t%s/s%s/g%s to t%s/s%s/g%s' % (mid, r['tournament_id'], r['stage_id'], r['group_id'], TOUR, sid, gid))
    if APPLY:
        c.execute('update matches set tournament_id=?, stage_id=?, group_id=? where id=?', (TOUR, sid, gid, mid))

if APPLY:
    c.commit()
    print('stage', sid, 'group', gid)
