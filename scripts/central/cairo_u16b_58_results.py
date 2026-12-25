# -*- coding: utf-8 -*-
"""Cairo region U16 boys (tournament 5), stage 317 «تحديد المراكز من الخامس إلى الثامن».

The stage was created with its two fixtures but no group, so no table was ever built. This gives the
stage its 5-8 group, puts both fixtures in it, records the results the owner's posters give (nothing
else), and recomputes the table from the finished matches. Idempotent.

Usage: cairo_u16b_58_results.py [ROOT]
"""
import sqlite3
import subprocess
import sys

DB = '/tmp/central/multi_v3.db'
STAGE = 317
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
GROUP_NAME = 'الترتيب من الخامس إلى الثامن'

# (match id, home score, away score) - only what the poster shows; a match with no result stays as is
RESULTS = {
    5787: (64, 51),   # المصرية للاتصالات (أ) - طلائع الجيش (أ)
    5788: (61, 66),   # وادي دجلة المعادي - هليوبوليس (أ): poster prints هليوبوليس 66 - 61 وادي دجلة
    5832: (67, 53),   # طلائع الجيش (أ) - وادي دجلة المعادي: poster prints وادي دجلة 53 - 67 طلائع الجيش (25/12)
}


def main():
    c = sqlite3.connect(DB)
    gid = c.execute("select id from groups where stage_id=? and name_ar=?", (STAGE, GROUP_NAME)).fetchone()
    if gid:
        gid = gid[0]
    else:
        gid = c.execute("insert into groups(stage_id,name_ar,ordinal) values(?,?,1)", (STAGE, GROUP_NAME)).lastrowid
    c.execute("update matches set group_id=? where stage_id=?", (gid, STAGE))
    for mid, (sa, sb) in RESULTS.items():
        c.execute("update matches set score_a=?, score_b=?, status='finished' where id=?", (sa, sb, mid))
    # every team of the stage keeps a row in the table, even before it plays
    for (tid,) in c.execute("select distinct team_a_id from matches where stage_id=? union select distinct team_b_id from matches where stage_id=?", (STAGE, STAGE)):
        c.execute("insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) "
                  "select ?,?,0,0,0,0,0,0,0,999,datetime('now') where not exists "
                  "(select 1 from standings where group_id=? and team_id=?)", (gid, tid, gid, tid))
    c.commit()
    subprocess.run([sys.executable, '/tmp/central/recompute_group_standings.py', str(gid)], check=False)
    # teams that have not played yet keep a zero row after the recompute
    for (tid,) in c.execute("select distinct team_a_id from matches where stage_id=? union select distinct team_b_id from matches where stage_id=?", (STAGE, STAGE)):
        c.execute("insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) "
                  "select ?,?,0,0,0,0,0,0,0,999,datetime('now') where not exists "
                  "(select 1 from standings where group_id=? and team_id=?)", (gid, tid, gid, tid))
    c.commit()
    # ranks 1..N by points, difference, points for (teams that have not played sort last)
    rows = list(c.execute("select team_id from standings where group_id=? order by pts desc, diff desc, pf desc, team_id", (gid,)))
    for i, (tid,) in enumerate(rows, 1):
        c.execute("update standings set rank=? where group_id=? and team_id=?", (i, gid, tid))
    c.commit()
    # pages that show this group/table must be rebuilt from the DB (owner rule: a manual fix becomes a script)
    subprocess.run([sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(gid)], check=False)
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(STAGE)], check=False)
    subprocess.run([sys.executable, '/tmp/central/cairo_comp_stage.py', 'p/c-u16-boys.html', str(STAGE)], check=False, cwd=ROOT)
    subprocess.run(['bash', '/tmp/central/after_result.sh', ROOT], check=False)
    print('u16 boys 5-8: group %d, results %s' % (gid, sorted(RESULTS)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
