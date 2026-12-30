# -*- coding: utf-8 -*-
"""Cairo U20 girls (tournament 15): the poster of Wednesday 30 Dec 2026 (Al-Hussein, via Main)
opens the SECOND round-robin of the placement groups, so this creates the stage
«الدورة المجمعة الثانية» with the two placement groups (المراكز 1-4 / المراكز 5-8) and the
four fixtures of the day at صالة 3 باستاد القاهرة الدولي (venue 153).

Also links the 8 matches of stage 89 that were stored without their group, so the first
round-robin table on the stage page counts all 7 games per team instead of 5.
Idempotent. Usage: cairo_u20g_r2_2026_12_30.py [--dry]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TID = 15
STAGE_NAME = 'الدورة المجمعة الثانية'
G14, G58 = 'المراكز 1-4', 'المراكز 5-8'
T14 = [6, 1, 11, 3]        # الجزيرة، الأهلي، هليوبوليس، مدينة نصر
T58 = [16, 13, 21, 17]     # الشمس، القاهرة، وادي دجلة، مصر للبترول
DATE, VENUE = '2026-12-30', 153
M = [('14:00', 16, 13, G58), ('16:00', 21, 17, G58),
     ('18:00', 6, 11, G14), ('20:00', 1, 3, G14)]
SRC_STAGE_FIRST = 89       # الدور قبل النهائي = the first round-robin (8 teams, 7 games)
dry = '--dry' in sys.argv
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

st = c.execute('select id from stages where tournament_id=? and name_ar=?', (TID, STAGE_NAME)).fetchone()
if st:
    sid = st['id']
else:
    sid = None
    if not dry:
        ordn = (c.execute('select max(ordinal) from stages where tournament_id=?', (TID,)).fetchone()[0] or 0) + 1
        sid = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,1,'league')",
                        (TID, STAGE_NAME, ordn)).lastrowid
print('stage', sid)

gid = {}
for i, (gname, teams) in enumerate(((G14, T14), (G58, T58)), 1):
    g = c.execute('select id from groups where stage_id=? and name_ar=?', (sid, gname)).fetchone() if sid else None
    if g:
        gid[gname] = g['id']
    elif not dry:
        gid[gname] = c.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,0)',
                               (sid, gname, i)).lastrowid
        for t in teams:
            c.execute('insert or ignore into group_teams(group_id,team_id) values(?,?)', (gid[gname], t))
print('groups', gid)

ids = []
for tm, a, b, gname in M:
    row = c.execute('select id from matches where stage_id=? and match_date=? and team_a_id=? and team_b_id=?',
                    (sid, DATE, a, b)).fetchone() if sid else None
    if row:
        ids.append(row[0]); continue
    if dry:
        ids.append('new'); continue
    ids.append(c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
        team_a_id,team_b_id,status,round_no) values(?,?,?,?,?,?,?,?,'scheduled',1)""",
        (TID, sid, gid.get(gname), DATE, tm, VENUE, a, b)).lastrowid)
print('matches', ids)

nulls = [r[0] for r in c.execute('select id from matches where stage_id=? and group_id is null', (SRC_STAGE_FIRST,))]
print('stage89 null-group matches', len(nulls))
if nulls and not dry:
    c.execute('update matches set group_id=193 where stage_id=? and group_id is null', (SRC_STAGE_FIRST,))
if not dry:
    c.commit()
print('done')
