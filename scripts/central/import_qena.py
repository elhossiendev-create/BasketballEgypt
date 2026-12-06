# -*- coding: utf-8 -*-
"""Qena/Luxor/Red Sea region (id new), season 2026/27: official announcements (U16 boys 2 groups, U16 girls 2 groups, U18 boys). Idempotent."""
import sqlite3,os
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
NAME='قنا والأقصر والبحر الأحمر'
r=n.execute("select id from regions where name_ar=?",(NAME,)).fetchone()
rid=r[0] if r else n.execute("insert into regions(name_ar,name_en) values(?,?)",(NAME,'Qena, Luxor and Red Sea')).lastrowid
if n.execute("select count(*) from tournaments where region_id=?",(rid,)).fetchone()[0]:
    print('already imported',rid); raise SystemExit
def club(name):
    s='r%d:%s'%(rid,name); x=n.execute('select id from clubs where slug=?',(s,)).fetchone()
    return x[0] if x else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(name,s,rid)).lastrowid
TM={}
def team(name):
    if name not in TM:
        c=club(name); x=n.execute('select id from teams where club_id=? and squad_label is null',(c,)).fetchone()
        TM[name]=x[0] if x else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(c,None,name)).lastrowid
    return TM[name]
VN={}
def venue(v):
    if v not in VN:
        x=n.execute('select id from venues where name_ar=? and region_id=?',(v,rid)).fetchone()
        VN[v]=x[0] if x else n.execute('insert into venues(name_ar,region_id) values(?,?)',(v,rid)).lastrowid
    return VN[v]
def tourn(code,name):
    ag=n.execute('select id from age_groups where code=?',(code,)).fetchone()[0]
    return n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,ag,name)).lastrowid
def stage(tid):
    return n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدوري')).lastrowid
def group(sid,gname,ordn,teams):
    g=n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(sid,gname,ordn)).lastrowid
    for t in teams:
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values((select tournament_id from stages where id=?),?,'participating')",(sid,team(t)))
        n.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(g,team(t)))
    return g
CNT={}
def add(tid,sid,gid,date,time,a,b,ven,sc=None,note=None):
    n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,score_a,score_b,status,round_no,notes) values(?,?,?,?,?,?,?,?,?,?,?,1,?)",
      (tid,sid,gid,date,time,venue(ven),team(a),team(b),sc[0] if sc else None,sc[1] if sc else None,'finished' if sc else 'scheduled',note)); CNT[tid]=CNT.get(tid,0)+1
# U16 boys: two groups
t=tourn('u16-boys','منطقة قنا والأقصر والبحر الأحمر ناشئين تحت 16 سنة'); s=stage(t)
A,B,C,D='ش م قنا','ش م أرمنت','م ش الأقصر','م ش محافظة قنا'
g=group(s,'المجموعة الأولى',1,[A,B,C,D]); V='م ش مدينة العمال بقنا'
add(t,s,g,'2026-11-14','16:00',A,B,V); add(t,s,g,'2026-11-14','18:00',C,D,V)
add(t,s,g,'2026-11-15','16:00',D,A,V); add(t,s,g,'2026-11-15','18:00',B,C,V)
add(t,s,g,'2026-11-16','16:00',D,B,V,note='الإعلان كتب "م ش قنا وش قنا"؛ قُرئ مؤقتاً م ش محافظة قنا × ش م أرمنت'); add(t,s,g,'2026-11-16','18:00',A,C,V)
E,F,G,Hh='سكر قوص','موهوبين البحر الأحمر','الألومنيوم','الغردقة'
g=group(s,'المجموعة الثانية',2,[E,F,G,Hh]); V='ملعب سكر قوص'
add(t,s,g,'2026-11-15','16:00',F,Hh,V); add(t,s,g,'2026-11-15','18:00',E,G,V)
add(t,s,g,'2026-11-16','16:00',G,F,V); add(t,s,g,'2026-11-16','18:00',Hh,E,V)
add(t,s,g,'2026-11-17','16:00',G,Hh,V); add(t,s,g,'2026-11-17','18:00',E,F,V)
# U16 girls: Qena group (only the 2 confirmed matches) + Hurghada group
t=tourn('u16-girls','منطقة قنا والأقصر والبحر الأحمر ناشئات تحت 16 سنة'); s=stage(t)
g=group(s,'مجموعة قنا',1,['م ش الأقصر','م ش سيدي عبد الرحيم','م ش محافظة قنا','الألومنيوم','المدينة المنورة'])
add(t,s,g,'2026-11-27',None,'م ش الأقصر','م ش سيدي عبد الرحيم','م ش محافظة قنا',(30,16)); add(t,s,g,'2026-11-27',None,'م ش الأقصر','م ش محافظة قنا','م ش محافظة قنا',(19,9))
P,Q,R,S='الرياضات البحرية','نادي شدوان','ش م الغردقة','نادي الغردقة الرياضي'
g=group(s,'مجموعة الغردقة',2,[P,Q,R,S]); V='نادي الغردقة الرياضي'
add(t,s,g,'2026-11-29','16:00',Q,S,V); add(t,s,g,'2026-11-29','18:00',R,P,V)
add(t,s,g,'2026-11-30','16:00',P,Q,V); add(t,s,g,'2026-11-30','18:00',S,R,V)
add(t,s,g,'2026-12-01','16:00',Q,R,V); add(t,s,g,'2026-12-01','18:00',P,S,V)
# U18 boys
t=tourn('u18-boys','منطقة قنا والأقصر والبحر الأحمر ناشئين تحت 18 سنة'); s=stage(t)
g=group(s,'المجموعة 1',1,['م ش محافظة قنا','سكر قوص','م ش الأقصر','الرياضات البحرية']); V='م ش محافظة قنا'
add(t,s,g,'2026-11-24','16:00','م ش محافظة قنا','الرياضات البحرية',V); add(t,s,g,'2026-11-24','18:00','م ش الأقصر','سكر قوص',V)
add(t,s,g,'2026-11-25','16:00','الرياضات البحرية','م ش الأقصر',V,note='إعلان آخر ذكر ملعب استاد قنا'); add(t,s,g,'2026-11-25','18:00','م ش محافظة قنا','سكر قوص',V)
add(t,s,g,'2026-11-26','16:00','سكر قوص','الرياضات البحرية',V); add(t,s,g,'2026-11-26','18:00','م ش الأقصر','م ش محافظة قنا',V)
n.commit(); print('region',rid,CNT)
