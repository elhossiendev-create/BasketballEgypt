# -*- coding: utf-8 -*-
"""Assiut region, season 2026/27: official EBF Assiut schedules + 9 confirmed results. Idempotent (skips if region tournaments have matches)."""
import sqlite3,os
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
r=n.execute("select id from regions where name_ar='أسيوط'").fetchone()
rid=r[0] if r else n.execute("insert into regions(name_ar,name_en) values('أسيوط','Assiut')").lastrowid
if n.execute("select count(*) from matches m join tournaments t on t.id=m.tournament_id where t.region_id=?",(rid,)).fetchone()[0]:
    print('already imported'); raise SystemExit
def club(name,reg):
    s='r%d:%s'%(reg,name); x=n.execute('select id from clubs where slug=?',(s,)).fetchone()
    return x[0] if x else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(name,s,reg)).lastrowid
def team(cname,reg,sq=None,nm=None):
    c=club(cname,reg); x=n.execute('select id from teams where club_id=? and squad_label is ?',(c,sq)).fetchone()
    return x[0] if x else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(c,sq,nm or cname)).lastrowid
RY=team('أسيوط الرياضي',rid); CH=team('مسيحية أسيوط',rid); MU=team('مسلمين أسيوط',rid); MW=team('الموهوبين أسيوط',rid)
CA=team('مسيحية أسيوط',rid,'أ','مسيحية أسيوط أ'); CB=team('مسيحية أسيوط',rid,'ب','مسيحية أسيوط ب')
def tourn(reg,agcode,name,rule=1):
    ag=n.execute('select id from age_groups where code=?',(agcode,)).fetchone()[0]
    x=n.execute('select id from tournaments where season_id=1 and region_id=? and age_group_id=? and name_ar=?',(reg,ag,name)).fetchone()
    return x[0] if x else n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(reg,ag,name)).lastrowid
def setup(tid,stage,grp,teams):
    sid=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,stage)).lastrowid
    gid=n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)",(sid,grp)).lastrowid
    for t in teams:
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,t))
        n.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(gid,t))
    return sid,gid
CNT={}
def add(tid,sid,gid,rnd,date,time,a,b,sc=None):
    sa=sb=None; ta=tb=a,b
    ta,tb=(a,b)
    ka={'team_a_id':None,'slot_a':None,'team_b_id':None,'slot_b':None}
    if a=='?': ka['slot_a']='يُعلن لاحقاً'
    else: ka['team_a_id']=a
    if b=='?': ka['slot_b']='يُعلن لاحقاً'
    else: ka['team_b_id']=b
    st='finished' if sc else 'scheduled'
    n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,team_a_id,team_b_id,slot_a,slot_b,score_a,score_b,status,round_no) values(?,?,?,?,?,?,?,?,?,?,?,?,?)",
      (tid,sid,gid,date,time,ka['team_a_id'],ka['team_b_id'],ka['slot_a'],ka['slot_b'],sc[0] if sc else None,sc[1] if sc else None,st,rnd))
    CNT[tid]=CNT.get(tid,0)+1
# U14 boys
t=tourn(rid,'u14-boys','منطقة أسيوط ناشئين تحت 14 سنة'); s,g=setup(t,'الدوري','المجموعة 1',[RY,CH]); T='16:00'
add(t,s,g,1,'2026-11-20',T,RY,CH,(57,18)); add(t,s,g,1,'2026-12-04',T,RY,CH)
add(t,s,g,2,'2026-11-27',T,CH,RY,(21,36)); add(t,s,g,2,'2026-12-11',T,CH,RY)
# U14 girls
t=tourn(rid,'u14-girls','منطقة أسيوط ناشئات تحت 14 سنة'); s,g=setup(t,'الدوري','المجموعة 1',[RY,CH]); T='17:00'
add(t,s,g,1,'2026-11-20',T,RY,CH,(32,21)); add(t,s,g,1,'2026-11-30',T,RY,CH)
add(t,s,g,2,'2026-12-07',T,CH,RY); add(t,s,g,2,'2026-12-14',T,CH,RY)
# U16 girls
t=tourn(rid,'u16-girls','منطقة أسيوط ناشئات تحت 16 سنة'); s,g=setup(t,'الدوري','المجموعة 1',[CA,CB,RY]); T='17:00'
add(t,s,g,1,'2026-11-24',T,CA,CB,(44,6)); add(t,s,g,1,'2026-12-01',T,RY,CB); add(t,s,g,1,'2026-12-08',T,CA,RY)
for d in ('2026-12-15','2026-12-22','2026-12-29'): add(t,s,g,2,d,T,'?','?')
# U18 boys
t=tourn(rid,'u18-boys','منطقة أسيوط ناشئين تحت 18 سنة'); s,g=setup(t,'الدوري','المجموعة 1',[RY,CH,MU]); T='17:00'
add(t,s,g,1,'2026-11-22',T,RY,MU,(71,62)); add(t,s,g,1,'2026-11-29',T,MU,CH); add(t,s,g,1,'2026-12-06',T,CH,RY)
for d in ('2026-12-13','2026-12-20','2026-12-27'): add(t,s,g,2,d,T,'?','?')
# U16 boys (no official schedule: only the 4 played matches + the 2 remaining pairs, undated)
t=tourn(rid,'u16-boys','منطقة أسيوط ناشئين تحت 16 سنة'); s,g=setup(t,'الدوري','المجموعة 1',[RY,MW,CH,MU])
add(t,s,g,1,'2026-11-20',None,CH,MU,(40,37)); add(t,s,g,1,'2026-11-20',None,RY,MW,(76,53))
add(t,s,g,1,'2026-11-28',None,MW,CH,(76,42)); add(t,s,g,1,'2026-11-28',None,MU,RY,(29,53))
add(t,s,g,1,None,None,RY,CH); add(t,s,g,1,None,None,MU,MW)
# Men first division B, preliminary round, group 3 (region 8, next to national leagues)
QN=team('م ش قنا',8); AR=team('مسلمين ارمنت',8); QA=team('قارون',8); GH=team('الغردقة',8)
t=tourn(8,'men-senior','الدرجة الأولى ب رجال - الدور التمهيدي - المجموعة الثالثة'); s,g=setup(t,'الدور التمهيدي','المجموعة الثالثة',[QN,AR,QA,GH,MW])
G1=[('2026-11-13',QN,AR),('2026-11-13',QA,GH),('2026-11-20',AR,MW),('2026-11-20',GH,QN),('2026-11-24',MW,QA),('2026-11-24',AR,GH),('2026-11-27',GH,MW),('2026-11-27',QN,QA),('2026-12-04',QA,AR),('2026-12-04',MW,QN)]
G2=[('2026-12-11',AR,QN),('2026-12-11',GH,QA),('2026-12-18',MW,AR),('2026-12-18',QN,GH),('2026-12-22',QA,MW),('2026-12-22',GH,AR),('2026-12-25',MW,GH),('2026-12-25',QA,QN),('2027-01-01',QA,AR),('2027-01-01',QN,MW)]
G2[8]=('2027-01-01',AR,QA)
for d,a,b in G1: add(t,s,g,1,d,'17:00',a,b)
for d,a,b in G2: add(t,s,g,2,d,'17:00',a,b)
n.commit(); print('region',rid,CNT)
