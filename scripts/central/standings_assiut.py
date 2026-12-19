# -*- coding: utf-8 -*-
"""Recompute standings for Assiut tournaments (72-77) from finished matches. Win 2 / loss 1. Idempotent."""
import sqlite3,datetime
n=sqlite3.connect('/tmp/central/multi_v3.db')
for (gid,) in n.execute("select g.id from groups g join stages s on s.id=g.stage_id where s.tournament_id in (select id from tournaments where region_id in (11,12,13) or id=77)").fetchall():
    T={r[0]:[0,0,0,0,0] for r in n.execute('select team_id from group_teams where group_id=?',(gid,))}
    for a,b,x,y in n.execute("select team_a_id,team_b_id,score_a,score_b from matches where group_id=? and status='finished' and team_a_id is not null and team_b_id is not null",(gid,)):
        if x is None or y is None: continue   # a finished row with no score never counts
        for t,f,ag in ((a,x,y),(b,y,x)):
            r=T[t]; r[0]+=1; r[3]+=(f or 0); r[4]+=(ag or 0)
            if f>ag: r[1]+=1
            else: r[2]+=1
    rows=sorted(T.items(),key=lambda kv:(-(kv[1][1]*2+kv[1][2]),-(kv[1][3]-kv[1][4]),-kv[1][3]))
    n.execute('delete from standings where group_id=?',(gid,))
    for i,(t,r) in enumerate(rows,1):
        n.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) values(?,?,?,?,?,?,?,?,?,?,?)',(gid,t,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[1]*2+r[2],i,datetime.datetime.now().isoformat(timespec='seconds')))
n.commit(); print('ok')
