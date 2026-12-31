# -*- coding: utf-8 -*-
"""Kafr El Sheikh region, season 2026/27: published standings only (federation posts, latest versions). Idempotent."""
import sqlite3,re,os
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
R=n.execute("select id from regions where name_ar='كفرالشيخ'").fetchone()
rid=R[0] if R else n.execute("insert into regions(name_ar,name_en) values('كفرالشيخ','Kafr El Sheikh')").lastrowid
SRC='z-kfs-2026-27-federation-posts'
D={
'u18-girls':[('نادي سيتي',2,2,0,19,4),('نادي دسوق',2,1,1,3,3),('مركز التنمية الشبابية بدسوق',2,0,2,-24,2)],
'u20-boys':[('مركز التنمية الشبابية بدسوق',3,3,0,33,6),('نادي كفر الشيخ',4,2,2,34,6),('المشروع القومي',3,0,3,-67,3)],
'u14-boys':[('مركز التنمية الشبابية بدسوق',8,6,2,115,14),('نادي كفر الشيخ',8,5,3,3,13),('مركز شباب الشمارقة',8,5,3,42,13),('نادي دسوق',8,3,5,31,11),('أكاديمية زون',8,1,7,-191,9)],
'u16-girls':[('نادي بيلا',9,9,0,172,18),('نادي دسوق',9,7,2,47,16),('مركز التنمية الشبابية بدسوق',10,5,5,-2,15),('أكاديمية زون',10,4,6,-25,13),('اتحاد دسوق',10,4,6,-34,13),('نادي ميت علوان',10,0,10,-158,7)],
'u16-boys':[('نادي كفر الشيخ',8,7,1,146,15),('مركز التنمية الشبابية بدسوق',7,6,1,103,13),('نادي ميت علوان',8,6,2,63,13),('المشروع القومي',8,2,6,-28,10),('نادي دسوق (أ)',8,2,6,-52,10),('نادي دسوق (ب)',7,0,7,-175,7)],
'u14-girls':[('مركز شباب الشمارقة',9,9,0,338,18),('نادي سيتي',9,6,3,-41,15),('نادي بيلا',8,6,2,28,14),('مركز التنمية الشبابية بدسوق',9,3,6,-44,12),('أكاديمية زون',8,2,6,-35,10),('نادي دسوق',9,0,9,-250,8)],
}
GC={};GT={}
def team(tid,name):
    if name not in GT:
        m=re.match(r'^(.*?)\s*\(([أب])\)$',name); c,sq=(m.group(1).strip(),m.group(2)) if m else (name,None)
        if c not in GC:
            r=n.execute('select id from clubs where slug=?',('r%d:%s'%(rid,c),)).fetchone()
            GC[c]=r[0] if r else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(c,'r%d:%s'%(rid,c),rid)).lastrowid
        r=n.execute('select id from teams where club_id=? and squad_label is ?',(GC[c],sq)).fetchone()
        GT[name]=r[0] if r else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(GC[c],sq,name)).lastrowid
    n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,GT[name]))
for code,rows in D.items():
    ag=n.execute('select id,name_ar from age_groups where code=?',(code,)).fetchone()
    nm='منطقة كفرالشيخ '+ag[1]
    r=n.execute('select id from tournaments where region_id=? and age_group_id=? and season_id=1',(rid,ag[0])).fetchone()
    tid=r[0] if r else n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,ag[0],nm)).lastrowid
    n.execute('delete from imported_standings where tournament_id=?',(tid,))
    for i,(t,p,w,l,d,pts) in enumerate(rows,1):
        n.execute('insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,escalation_pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(tid,None,i,t,p,w,l,None,None,d,pts,None,SRC,'جدول ترتيب منشور فقط (آخر نسخة)؛ لا توجد قائمة مباريات في المصدر'))
        team(tid,t)
    print(code,tid,len(rows))
n.commit(); print('region',rid,'clubs',len(GC),'teams',len(GT))
