# -*- coding: utf-8 -*-
"""Refresh DB standings of Alexandria (region 3) groups whose stored table is behind the recorded results (finished matches carrying group_id).
Points: win 2, loss 1, walkover loss 0. Order: points, point difference, points for. Groups already up to date are left untouched. Idempotent."""
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db')
now=datetime.datetime.now().isoformat(timespec='seconds')
n=0
for g,tid in db.execute("select g.id,st.tournament_id from groups g join stages st on st.id=g.stage_id join tournaments t on t.id=st.tournament_id where t.region_id=3").fetchall():
    ms=db.execute("select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' and score_a is not null and score_b is not null",(g,)).fetchall()
    if not ms: continue
    stored=db.execute("select coalesce(sum(played),0) from standings where group_id=?",(g,)).fetchone()[0]
    if stored>=2*len(ms): continue
    T={}
    for a,b,x,y,wo in ms:
        if x==y: continue
        for t in (a,b): T.setdefault(t,[0,0,0,0,0,0])
        for t,f,ag in ((a,x,y),(b,y,x)):
            r=T[t]; r[0]+=1; r[3]+=f; r[4]+=ag
        w,l=(a,b) if x>y else (b,a)
        T[w][1]+=1; T[w][5]+=2; T[l][2]+=1; T[l][5]+=0 if wo else 1
    for t in [r[0] for r in db.execute("select team_id from group_teams where group_id=?",(g,))]: T.setdefault(t,[0,0,0,0,0,0])
    order=sorted(T.items(),key=lambda kv:(-kv[1][5],-(kv[1][3]-kv[1][4]),-kv[1][3]))
    db.execute('delete from standings where group_id=?',(g,))
    for i,(t,r) in enumerate(order,1):
        db.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) values(?,?,?,?,?,?,?,?,?,?,?)',(g,t,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[5],i,now))
    n+=1
db.commit(); print('alexandria standings refreshed',n)
