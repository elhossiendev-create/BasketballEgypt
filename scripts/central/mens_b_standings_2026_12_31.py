# -*- coding: utf-8 -*-
"""Owner's printed table via Main (31 Dec 2026): دوري الممتاز ب رجال 2026/2027, both groups.

The site tables are written from the federation's printed standings, verbatim — never recomputed
from our database (our DB is missing most of these matches). Idempotent.
Usage: mens_b_standings_2026_12_31.py [--apply]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
# group -> [(rank, team name in our DB, played, wins, losses, pts, pf, pa)]
G304 = [(1,'العبور',15,11,4,26,1078,934),(2,'اتحاد الشرطة',14,10,4,24,960,839),
        (3,'الشمس',13,11,2,24,991,730),(4,'مدينة نصر',14,9,5,23,977,915),
        (5,'سان مارك',13,8,5,21,864,846),(6,'الترسانة',15,6,9,21,939,1011),
        (7,'6 أكتوبر',14,5,9,19,813,923),(8,'الترام السكندري',14,2,12,16,821,1004),
        (9,'طنطا',14,1,13,15,736,977)]
G305 = [(1,'مصر للتأمين',14,14,0,28,1017,743),(2,'السكة الحديد',15,11,4,26,968,883),
        (3,'راية',14,11,3,25,840,741),(4,'مصر للبترول',14,9,5,23,888,838),
        (5,'جزيرة الورد',15,5,10,20,917,955),(6,'الداخلية',14,6,8,20,838,902),
        (7,'الطيران',14,5,9,19,828,858),(8,'بنها',14,3,11,17,908,1035),
        (9,'الكهرباء',14,0,14,14,733,982)]
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
changed = 0
for gid, rows in ((304, G304), (305, G305)):
    for rank, name, p, w, l, pts, pf, pa in rows:
        t = c.execute("select id from teams where name_ar=?", (name,)).fetchone()
        if not t:
            print('  !! team not found:', name); continue
        tid = t['id']
        row = c.execute("select * from standings where group_id=? and team_id=?", (gid, tid)).fetchone()
        vals = (p, w, l, pts, pf, pa, pf - pa, rank)
        if not row:
            print('  + g-%d %s' % (gid, name))
            if APPLY:
                c.execute("""insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at,withdrawn)
                             values(?,?,?,?,?,?,?,?,?,?,datetime('now'),0)""",
                          (gid, tid, p, w, l, pf, pa, pf - pa, pts, rank))
            changed += 1
        elif (row['played'], row['wins'], row['losses'], row['pts'], row['pf'], row['pa'], row['diff'], row['rank']) != vals:
            print('  ~ g-%d %-16s %s -> %s' % (gid, name, (row['played'],row['wins'],row['losses'],row['pts'],row['pf'],row['pa'],row['diff'],row['rank']), vals))
            if APPLY:
                c.execute("""update standings set played=?,wins=?,losses=?,pts=?,pf=?,pa=?,diff=?,rank=?,
                             computed_at=datetime('now') where group_id=? and team_id=?""",
                          (p, w, l, pts, pf, pa, pf - pa, rank, gid, tid))
            changed += 1
if APPLY:
    c.commit()
print('changed', changed, '| applied' if APPLY else '| dry run')
