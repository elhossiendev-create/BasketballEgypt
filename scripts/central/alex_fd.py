# -*- coding: utf-8 -*-
"""Alexandria First Division men+women (official Drive xlsx, Sep-Nov 2026). Idempotent."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.execute('pragma foreign_keys=on')
TM=dict(tram=42,mark=166,mont=159,har=37,raya=167,itt=161,gyad=163)
D=lambda d:'2026-%s'%d
# (date, a, b, sa, sb) ; sa None = not played
M=[('09-30','tram','mont',None,None),('09-30','mark','har',50,20),('10-02','mont','mark',0,20),('10-02','tram','har',0,20),('10-04','mont','har',0,20),('10-04','tram','mark',0,20)]
W=[('09-29','raya','gyad',None,None),('09-29','itt','mont',0,20),('09-29','tram','har',0,20),('10-03','raya','tram',20,0),('10-03','itt','har',0,20),('10-03','gyad','mont',None,None),
('10-20','gyad','har',None,None),('10-20','raya','mont',None,None),('10-20','itt','tram',None,None),
('10-27','mont','har',None,None),('10-27','tram','gyad',None,None),('10-27','raya','itt',None,None),
('11-03','gyad','itt',None,None),('11-03','tram','mont',None,None),('11-03','raya','har',None,None)]
def run(name,ag,rows):
    r=db.execute("select id from tournaments where season_id=1 and region_id=3 and age_group_id=? and name_ar=?",(ag,name)).fetchone()
    if r: return
    db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,3,?,1,?,'active')",(ag,name))
    t=db.execute("select id from tournaments where region_id=3 and name_ar=?",(name,)).fetchone()[0]
    db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(t,'الدور التمهيدي الأول'))
    s=db.execute("select max(id) from stages").fetchone()[0]
    db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)",(s,'المجموعة الأولى'))
    g=db.execute("select max(id) from groups").fetchone()[0]
    for k in sorted({x for r in rows for x in r[1:3]}): db.execute("insert into group_teams values(?,?)",(g,TM[k]))
    for d,a,b,sa,sb in rows:
        pl=sa is not None
        db.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,score_a,score_b,status,is_walkover) values(?,?,?,?,?,?,?,?,?,?)",
         (t,s,g,D(d),TM[a],TM[b],sa,sb,'finished' if pl else 'scheduled',1 if pl and {sa,sb}=={0,20} else 0))
run('بطولة الإسكندرية الدرجة الأولى رجال',14,M)
run('بطولة الإسكندرية الدرجة الأولى سيدات',15,W)
db.commit()
# standings recompute (win 2 / loss 1 / walkover loss 0; sort pts, diff, pf)
import datetime
now=datetime.datetime.now().isoformat(timespec='seconds')
for (t,) in db.execute("select id from tournaments where region_id=3 and age_group_id in (14,15)").fetchall():
    for (g,) in db.execute("select g.id from groups g join stages s on s.id=g.stage_id where s.tournament_id=?",(t,)).fetchall():
        S={x:[0,0,0,0,0,0] for (x,) in db.execute("select team_id from group_teams where group_id=?",(g,))}  # p w l pf pa pts
        for a,b,sa,sb,wo in db.execute("select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished'",(g,)):
            if sa is None or sb is None: continue   # a finished row with no score never counts
            for x,y,f,ag in ((a,b,sa,sb),(b,a,sb,sa)):
                r=S[x]; r[0]+=1; r[3]+=(f or 0); r[4]+=(ag or 0)
                if f>ag: r[1]+=1; r[5]+=2
                else:
                    r[2]+=1; r[5]+=0 if wo else 1
        rows=sorted(S.items(),key=lambda kv:(-kv[1][5],-(kv[1][3]-kv[1][4]),-kv[1][3]))
        db.execute('delete from standings where group_id=?',(g,))
        for i,(x,r) in enumerate(rows,1):
            db.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) values(?,?,?,?,?,?,?,?,?,?,?)',(g,x,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[5],i,now))
db.commit()
