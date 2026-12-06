# -*- coding: utf-8 -*-
"""Recompute standings for Qena/Luxor/Red Sea groups from finished matches (win 2 / loss 1 / walkover loss 0; sort pts, diff, pf). Idempotent."""
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db'); now=datetime.datetime.now().isoformat(timespec='seconds')
for (g,) in db.execute("select g.id from groups g join stages s on s.id=g.stage_id join tournaments t on t.id=s.tournament_id where t.region_id=12").fetchall():
    S={}
    for (x,) in db.execute("select team_id from standings where group_id=?",(g,)): S[x]=[0,0,0,0,0,0]
    for a,b in db.execute("select team_a_id,team_b_id from matches where group_id=?",(g,)):
        S.setdefault(a,[0]*6); S.setdefault(b,[0]*6)
    for a,b,sa,sb,wo in db.execute("select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' and score_a is not null",(g,)):
        for x,f,ag in ((a,sa,sb),(b,sb,sa)):
            r=S[x]; r[0]+=1; r[3]+=f; r[4]+=ag
            if f>ag: r[1]+=1; r[5]+=2
            else: r[2]+=1; r[5]+=0 if wo else 1
    rows=sorted(S.items(),key=lambda kv:(-kv[1][5],-(kv[1][3]-kv[1][4]),-kv[1][3]))
    db.execute('delete from standings where group_id=?',(g,))
    for i,(x,r) in enumerate(rows,1):
        db.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) values(?,?,?,?,?,?,?,?,?,?,?)',(g,x,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[5],i,now))
db.commit()
