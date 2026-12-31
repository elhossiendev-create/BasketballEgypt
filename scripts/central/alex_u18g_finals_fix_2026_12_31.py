# -*- coding: utf-8 -*-
"""Alexandria U18 girls final round (الدور النهائي): the four-team double round robin, from the
region's own sheet «18بنات.xlsx» tab «النهائيات» (owner via Main, 31 Dec 2026).

The sheet has six first-leg matches (5–7 Dec) and, in the return leg, four played (27–28 Dec) plus two
on Friday 1 Jan. Our database was missing two return-leg matches, had the other two a day late, kept
one first-leg match in a separate one-match stage (st-319), and had no table for the round.

Idempotent. Usage: alex_u18g_finals_fix_2026_12_31.py [--apply]
"""
import io, sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
STAGE, OLD_STAGE = 236, 319
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
# team ids of THIS competition's final round (names repeat in other age groups)
T = {r['name_ar']: r['id'] for r in c.execute("""select distinct t.id,t.name_ar from teams t
        join matches m on (m.team_a_id=t.id or m.team_b_id=t.id)
        where m.stage_id in (236,319)""")}
SMOUHA, SPORTING, OLYMPI, ITTIHAD = T['سموحة'], T['سبورتنج'], T['الأوليمبي'], T['الاتحاد السكندري أ']
V_SPORTING, V_SMOUHA2 = 159, 163

# 1) one group for the final round
g = c.execute("select id from groups where stage_id=?", (STAGE,)).fetchone()
if g:
    gid = g['id']
else:
    gid = (c.execute("select max(id) from groups").fetchone()[0] or 0) + 1
    print('create group', gid)
    if APPLY:
        c.execute("insert into groups(id,stage_id,name_ar,ordinal,is_official) values(?,?,?,?,1)",
                  (gid, STAGE, 'الدور النهائي', 1))
if APPLY:
    c.execute("update matches set group_id=? where stage_id=? and (group_id is null or group_id<>?)", (gid, STAGE, gid))

# 2) the two return-leg matches the sheet has and we did not
NEW = [('2026-12-27', SPORTING, 58, SMOUHA, 74),
       ('2026-12-28', SMOUHA, 71, ITTIHAD, 60)]
for d, a, sa, b, sb in NEW:
    have = c.execute("""select id from matches where stage_id=? and match_date=? and
        ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                     (STAGE, d, a, b, b, a)).fetchone()
    if have:
        print('exists', d, a, sa, sb, b, '->', have['id'])
        continue
    print('add', d, a, sa, '-', sb, b)
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,
                     score_a,score_b,status,is_walkover,result_missing) values(12,?,?,?,?,?,?,?,'finished',0,0)""",
                  (STAGE, gid, d, a, b, sa, sb))

# 3) the sheet's dates for the two matches we had a day late
for mid, d in ((5948, '2026-12-27'), (5960, '2026-12-28')):
    cur = c.execute("select match_date from matches where id=?", (mid,)).fetchone()
    if cur and cur['match_date'] != d:
        print('date', mid, cur['match_date'], '->', d)
        if APPLY:
            c.execute("update matches set match_date=? where id=?", (d, mid))

# 4) the first-leg match kept in its own stage belongs to the final round
mv = c.execute("select stage_id,group_id from matches where id=4694").fetchone()
if mv and (mv['stage_id'] != STAGE or mv['group_id'] != gid):
    print('move 4694 from stage', mv['stage_id'], 'to', STAGE)
    if APPLY:
        c.execute("update matches set stage_id=?, group_id=? where id=4694", (STAGE, gid))

# 5) tomorrow's fixtures — dates and halls only, no result
FIX = [('2027-01-01', '21:00', SPORTING, ITTIHAD, V_SPORTING),
       ('2027-01-01', '21:00', OLYMPI, SMOUHA, V_SMOUHA2)]
for d, t, a, b, v in FIX:
    have = c.execute("""select id from matches where stage_id=? and match_date=? and
        ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""", (STAGE, d, a, b, b, a)).fetchone()
    if have:
        print('fixture exists', d, a, b, '->', have['id'])
        continue
    print('add fixture', d, t, a, 'x', b, 'venue', v)
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                     team_a_id,team_b_id,status,is_walkover,result_missing) values(12,?,?,?,?,?,?,?,'scheduled',0,0)""",
                  (STAGE, gid, d, t, v, a, b))

# 6) the separate one-match stage goes away once it is empty
left = c.execute("select count(*) from matches where stage_id=?", (OLD_STAGE,)).fetchone()[0]
if left == 0:
    ex = c.execute("select id from stages where id=?", (OLD_STAGE,)).fetchone()
    if ex:
        print('delete empty stage', OLD_STAGE)
        if APPLY:
            c.execute("delete from groups where stage_id=?", (OLD_STAGE,))
            c.execute("delete from stages where id=?", (OLD_STAGE,))
else:
    print('stage', OLD_STAGE, 'still has', left, 'matches — kept')

if APPLY:
    c.commit()

# 7) the removed stage's links point at the final round, and its page goes
import glob, os
gone = c.execute("select id from stages where id=?", (OLD_STAGE,)).fetchone() is None
if gone:
    n = 0
    for f in glob.glob('/tmp/gm/p/*.html') + glob.glob('/tmp/gm/alex/p/*.html') + glob.glob('/tmp/gm/en/p/*.html'):
        t = io.open(f, encoding='utf8').read()
        if 'st-%d.html' % OLD_STAGE not in t:
            continue
        n += 1
        if APPLY:
            io.open(f, 'w', encoding='utf8').write(t.replace('st-%d.html' % OLD_STAGE, 'st-%d.html' % STAGE))
    print('pages repointed to st-%d:' % STAGE, n)
    for f in ('/tmp/gm/p/st-%d.html' % OLD_STAGE, '/tmp/gm/en/p/en-st-%d.html' % OLD_STAGE):
        if os.path.exists(f):
            print('remove page', f)
            if APPLY:
                os.remove(f)
print('group', gid, '| applied' if APPLY else '| dry run')
