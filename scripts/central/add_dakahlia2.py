# -*- coding: utf-8 -*-
"""Dakahlia & Damietta region (14): U14/U16/U18/U20 schedules 2026/2027 from official schedule images (Dec 2026). Idempotent.
Venue rule per user: the printed venue column applies to BOTH legs as printed. Return leg = same fixture, teams swapped, same venue.
U18/U20 tables print no return match numbers -> return match_no = None."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.execute('pragma foreign_keys=on')
rid=db.execute("select id from regions where name_ar='الدقهلية ودمياط'").fetchone()[0]
def club(n):
    r=db.execute("select id from clubs where region_id=? and name_ar=?",(rid,n)).fetchone()
    if r: return r[0]
    db.execute("insert or ignore into clubs(name_ar,slug,region_id,governorate) values(?,?,?,?)",(n,'r%d:%s'%(rid,n),rid,None)); return db.execute("select id from clubs where slug=?",('r%d:%s'%(rid,n),)).fetchone()[0]
def team(cn,label=None):
    c=club(cn); nm=cn if not label else '%s %s'%(cn,label)
    r=db.execute("select id from teams where club_id=? and name_ar=?",(c,nm)).fetchone()
    if r: return r[0]
    n=db.execute("select max(id) from teams").fetchone()[0]+1
    db.execute("insert or ignore into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,c,label,nm,'TM-%05d'%n,'tm-%05d'%n))
    # the row may already exist for this club+squad (unique pair): always return the real id
    r=db.execute("select id from teams where club_id=? and squad_label is ?",(c,label)).fetchone()
    return r[0] if r else n
def venue(n):
    r=db.execute("select id from venues where region_id=? and name_ar=?",(rid,n)).fetchone()
    if r: return r[0]
    db.execute("insert into venues(name_ar,region_id) values(?,?)",(n,rid)); return db.execute("select id from venues where region_id=? and name_ar=?",(rid,n)).fetchone()[0]
def tourn(name,ag,stages):
    r=db.execute("select id from tournaments where region_id=? and name_ar=?",(rid,name)).fetchone()
    if r: t=r[0]
    else:
        db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,ag,name))
        t=db.execute("select id from tournaments where region_id=? and name_ar=?",(rid,name)).fetchone()[0]
    out={}
    for i,(sn,hs,ty) in enumerate(stages,1):
        r=db.execute("select id from stages where tournament_id=? and name_ar=?",(t,sn)).fetchone()
        if r: out[sn]=r[0]
        else:
            db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)",(t,sn,i,hs,ty))
            out[sn]=db.execute("select id from stages where tournament_id=? and name_ar=?",(t,sn)).fetchone()[0]
    return t,out
def tm(x): return team(x[0],x[1]) if isinstance(x,tuple) else team(x)
ins=0
def match(t,st,d,tt,v,a,b,rn,mn):
    global ins
    ta,tb=tm(a),tm(b); vid=venue(v) if v else None
    for x in (ta,tb): db.execute("insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)",(t,x))
    if mn is not None and db.execute("select 1 from matches where tournament_id=? and stage_id=? and match_no=?",(t,st,mn)).fetchone(): return
    if db.execute("select 1 from matches where tournament_id=? and stage_id=? and match_date=? and team_a_id=? and team_b_id=?",(t,st,d,ta,tb)).fetchone(): return
    _f=lambda x:('%s %s'%(x[0],x[1])) if isinstance(x,tuple) else x
    _na,_nb=_f(a),_f(b)
    _n=lambda x:' '.join((x or '').replace('ى','ي').replace('أ','ا').replace('إ','ا').split())
    for _x,_y in db.execute("select ta2.name_ar,tb2.name_ar from matches m left join teams ta2 on ta2.id=m.team_a_id left join teams tb2 on tb2.id=m.team_b_id where m.tournament_id=? and m.stage_id=? and m.match_date=?",(t,st,d)):
        if _n(_x)==_n(_na) and _n(_y)==_n(_nb): return
    db.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no) values(?,?,?,?,?,?,?,'scheduled',?,?)",(t,st,d,tt,vid,ta,tb,rn,mn)); ins+=1
def tbd(t,st,sa,sb,d=None,tt=None,mn=None):
    global ins
    if db.execute("select 1 from matches where tournament_id=? and stage_id=? and slot_a=? and slot_b=?",(t,st,sa,sb)).fetchone(): return
    db.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,match_no,slot_a,slot_b) values(?,?,?,?,NULL,NULL,NULL,'scheduled',?,?,?)",(t,st,d,tt,mn,sa,sb)); ins+=1
def league(t,st1,st2,rounds):
    for rn,(d1,d2,rows) in enumerate(rounds,1):
        for a,b,tt,v,mn,rn2 in rows:
            match(t,st1,d1,tt,v,a,b,rn,mn)
            match(t,st2,d2,tt,v,b,a,rn,rn2)
# canonical venue names used below:
JW='جزيرة الورد'; HW='نادي الحوار'; ST='ستاد المنصورة'; SH='نادي شباب بلقاس'; MG='ميت غمر'
Y25='ملعب ٢٥ يناير - دمياط القديمة'; PO='نادي الشرطة بالمشاية'; RB='نادي رأس البر'
WD='نادي وادي دجلة بدمياط الجديدة'; GU='صالة جامعة المنصورة المغطاة'; SHB='نادي الشعب'; EM='ملعب الإمارات'
# teams
J='جزيرة الورد'; H='الحوار'; S='م ش ستاد المنصورة'; B='شباب بلقاس'; M='ميت غمر'; F='أكاديمية فيبا ستارز'
MD='م ش دمياط'; ND='نادي دمياط'; W='وادي دجلة'; NM='نادي المنصورة'; G='جامعة المنصورة'; P='نادي الصيد'; MH='موهوبين الدقهلية'
JA=(J,'أ'); JB=(J,'ب'); HA=(H,'أ'); HB=(H,'ب'); SA=(S,'أ'); SB=(S,'ب')
# ---------- U14 boys ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 14 (بنين)',1,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('قبل النهائي',0,'knockout'),('النهائي',0,'knockout')])
DD=[('2026-09-25','2026-11-13'),('2026-10-02','2026-11-20'),('2026-10-09','2026-11-27'),('2026-10-16','2026-12-04'),('2026-10-23','2026-12-11'),('2026-10-30','2026-12-18'),('2026-11-06','2026-12-25')]
R=[[(H,MD,'18:00',HW,1,22),(F,S,'18:00',PO,2,23),(B,M,'18:00',SH,3,24)],
[(MD,J,'18:00',Y25,4,25),(M,H,'18:00',MG,5,26),(S,B,'18:00',ST,6,27)],
[(J,F,'18:00',JW,7,28),(M,MD,'18:00',MG,8,29),(H,S,'18:00',HW,9,30)],
[(J,M,'18:00',JW,10,31),(B,F,'18:00',SH,11,32),(MD,S,'18:00',Y25,12,33)],
[(B,J,'18:00',SH,13,34),(S,M,'18:00',ST,14,35),(F,H,'18:00',PO,15,36)],
[(S,J,'18:00',ST,16,37),(H,B,'18:00',HW,17,38),(F,MD,'18:00',PO,18,39)],
[(J,H,'18:00',JW,19,40),(MD,B,'18:00',Y25,20,41),(M,F,'18:00',MG,21,42)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['قبل النهائي'],'الأول','الرابع',mn=1); tbd(t,st['قبل النهائي'],'الثاني','الثالث',mn=2)
tbd(t,st['قبل النهائي'],'الرابع','الأول',mn=3); tbd(t,st['قبل النهائي'],'الثالث','الثاني',mn=4)
tbd(t,st['النهائي'],'فائز مباراة ١','فائز مباراة ٢',mn=1); tbd(t,st['النهائي'],'خاسر مباراة ١','خاسر مباراة ٢',mn=2)
tbd(t,st['النهائي'],'فائز مباراة ٢','فائز مباراة ١',mn=3); tbd(t,st['النهائي'],'خاسر مباراة ٢','خاسر مباراة ١',mn=4)
# ---------- U14 girls ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 14 (بنات)',2,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('قبل النهائي',0,'knockout'),('النهائي',0,'knockout')])
R=[[(J,ND,'16:00',JW,1,29),(H,MD,'16:00',HW,2,30),(F,S,'16:00',PO,3,31),(B,M,'16:00',SH,4,32)],
[(MD,J,'16:00',Y25,5,33),(F,ND,'16:00',PO,6,34),(M,H,'16:00',MG,7,35),(S,B,'16:00',ST,8,36)],
[(J,F,'16:00',JW,9,37),(M,MD,'16:00',MG,10,38),(ND,B,'16:00',RB,11,39),(H,S,'16:00',HW,12,40)],
[(J,M,'16:00',JW,13,41),(B,F,'16:00',SH,14,42),(MD,S,'16:00',Y25,15,43),(H,ND,'16:00',HW,16,44)],
[(J,B,'16:00',SH,17,45),(S,M,'16:00',ST,18,46),(F,H,'16:00',PO,19,47),(ND,MD,'16:00',RB,20,48)],
[(S,J,'16:00',ST,21,49),(H,B,'16:00',HW,22,50),(F,MD,'16:00',PO,23,51),(M,ND,'16:00',MG,24,52)],
[(J,H,'16:00',JW,25,53),(ND,S,'16:00',RB,26,54),(M,F,'16:00',MG,27,55),(MD,B,'16:00',Y25,28,56)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['قبل النهائي'],'الأول','الرابع',mn=1); tbd(t,st['قبل النهائي'],'الثاني','الثالث',mn=2)
tbd(t,st['قبل النهائي'],'الرابع','الأول',mn=3); tbd(t,st['قبل النهائي'],'الثالث','الثاني',mn=4)
tbd(t,st['النهائي'],'فائز مباراة ١','فائز مباراة ٢',tt='17:00',mn=1); tbd(t,st['النهائي'],'خاسر مباراة ١','خاسر مباراة ٢',tt='17:00',mn=2)
tbd(t,st['النهائي'],'فائز مباراة ٢','فائز مباراة ١',tt='17:00',mn=3); tbd(t,st['النهائي'],'خاسر مباراة ٢','خاسر مباراة ١',tt='17:00',mn=4)
# ---------- U16 boys ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 16 (بنين)',3,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('قبل النهائي',0,'knockout'),('النهائي',0,'knockout')])
DD=[('2026-09-23','2026-11-11'),('2026-09-30','2026-11-18'),('2026-10-07','2026-11-25'),('2026-10-14','2026-12-02'),('2026-10-21','2026-12-09'),('2026-10-28','2026-12-16'),('2026-11-04','2026-12-23')]
R=[[(JA,HB,'17:00',JW,1,29),(HA,JB,'19:00',HW,2,30),(S,W,'19:00',ST,3,31),(B,MD,'17:00',SH,4,32)],
[(JB,HB,'19:30',JW,5,33),(W,JA,'17:00',WD,6,34),(MD,HA,'19:00',Y25,7,35),(B,S,'19:00',SH,8,36)],
[(HB,W,'20:00',PO,9,37),(JB,MD,'17:00',JW,10,38),(JA,B,'19:00',JW,11,39),(HA,S,'19:00',HW,12,40)],
[(MD,HB,'17:00',Y25,13,41),(B,W,'19:00',SH,14,42),(S,JB,'19:00',ST,15,43),(HA,JA,'19:00',HW,16,44)],
[(HB,B,'17:00',PO,17,45),(MD,S,'19:00',Y25,18,46),(W,HA,'17:00',WD,19,47),(JB,JA,'20:00',JW,20,48)],
[(S,HB,'19:30',ST,21,49),(HA,B,'19:00',HW,22,50),(JB,W,'20:00',JW,23,51),(MD,JA,'19:30',JW,24,52)],
[(HB,HA,'17:00',HW,25,53),(S,JA,'19:00',ST,26,54),(B,JB,'19:00',SH,27,55),(MD,W,'19:00',Y25,28,56)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['قبل النهائي'],'الأول','الرابع',mn=1); tbd(t,st['قبل النهائي'],'الثاني','الثالث',mn=2)
tbd(t,st['قبل النهائي'],'الرابع','الأول',mn=3); tbd(t,st['قبل النهائي'],'الثالث','الثاني',mn=4)
tbd(t,st['النهائي'],'فائز مباراة ١','فائز مباراة ٢',mn=1); tbd(t,st['النهائي'],'فائز مباراة ٢','فائز مباراة ١',mn=2)
tbd(t,st['النهائي'],'خاسر مباراة ١','خاسر مباراة ٢',mn=3)
# ---------- U16 girls (single leg) ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 16 (بنات)',4,[('الدور التمهيدي',1,'league'),('دور الـ8',0,'knockout'),('دور الـ4',0,'knockout'),('النهائي',0,'knockout')])
st1=st['الدور التمهيدي']
D=['2026-09-24','2026-10-01','2026-10-08','2026-10-15','2026-10-22','2026-10-29','2026-11-05','2026-11-12','2026-11-19','2026-11-26','2026-12-03']
R=[[(W,M,'17:00',WD,1),(ND,NM,'19:30',RB,2),(JA,SB,'17:00',JW,3),(HA,HB,'19:30',HW,4),(SA,JB,'19:30',ST,5),(G,B,'16:00',GU,6)],
[(SA,W,'19:30',ST,7),(B,ND,'17:00',SH,8),(HB,JA,'17:00',PO,9),(JB,SB,'19:30',JW,10),(G,HA,'16:00',GU,11),(NM,M,'17:00',SHB,12)],
[(W,SB,'17:00',WD,13),(ND,HA,'19:30',RB,14),(JA,JB,'19:30',JW,15),(HB,G,'19:30',PO,16),(NM,SA,'17:00',SHB,17),(M,B,'17:00',MG,18)],
[(JB,W,'19:30',JW,19),(HB,ND,'17:00',PO,20),(G,JA,'16:00',GU,21),(SB,NM,'19:30',ST,22),(M,HA,'17:00',MG,23),(B,SA,'17:00',SH,24)],
[(W,JA,'17:00',WD,25),(ND,G,'19:30',RB,26),(JB,NM,'19:30',JW,27),(HB,M,'17:00',MG,28),(SB,B,'17:00',ST,29),(HA,SA,'19:30',HW,30)],
[(JA,ND,'17:00',JW,31),(NM,W,'17:00',SHB,32),(G,M,'16:00',GU,33),(B,JB,'17:00',SH,34),(SA,HB,'19:30',ST,35),(HA,SB,'19:30',HW,36)],
[(ND,M,'19:30',RB,37),(W,B,'17:00',WD,38),(JA,NM,'17:00',JW,39),(G,SA,'16:00',GU,40),(JB,HA,'19:30',JW,41),(HB,SB,'19:30',ST,42)],
[(SA,ND,'17:00',ST,43),(HA,W,'19:30',HW,44),(M,JA,'17:00',MG,45),(NM,B,'17:00',SHB,46),(SB,G,'19:30',ST,47),(HB,JB,'17:00',PO,48)],
[(ND,SB,'19:30',RB,49),(W,HB,'17:00',WD,50),(JA,B,'19:30',JW,51),(M,SA,'17:00',MG,52),(NM,HA,'17:00',SHB,53),(G,JB,'16:00',GU,54)],
[(JB,ND,'17:00',JW,55),(G,W,'16:00',GU,56),(SA,JA,'19:30',ST,57),(HA,B,'19:30',HW,58),(SB,M,'17:00',ST,59),(HB,NM,'19:30',PO,60)],
[(JA,HA,'19:30',JW,61),(SA,SB,'19:30',ST,62),(B,HB,'17:00',SH,63),(JB,M,'17:00',JW,64),(NM,G,'17:00',SHB,65),(W,ND,'17:00',WD,66)]]
for rn,(d,rows) in enumerate(zip(D,R),1):
    for a,b,tt,v,mn in rows: match(t,st1,d,tt,v,a,b,rn,mn)
for sa,sb,mn in [('الأول','الثامن',1),('الثاني','السابع',2),('الثالث','السادس',3),('الرابع','الخامس',4)]:
    tbd(t,st['دور الـ8'],sa,sb,d='2026-12-10',mn=mn)
tbd(t,st['دور الـ4'],'فائز مباراة ١','فائز مباراة ٤',mn=1); tbd(t,st['دور الـ4'],'فائز مباراة ٢','فائز مباراة ٣',mn=2)
tbd(t,st['دور الـ4'],'فائز مباراة ٤','فائز مباراة ١',mn=3); tbd(t,st['دور الـ4'],'فائز مباراة ٣','فائز مباراة ٢',mn=4)
tbd(t,st['النهائي'],'فائز مباراة ١','فائز مباراة ٢',mn=5); tbd(t,st['النهائي'],'فائز مباراة ٢','فائز مباراة ١',mn=6)
tbd(t,st['النهائي'],'خاسر مباراة ١','خاسر مباراة ٢',mn=17)
# ---------- U18 boys ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 18 (بنين)',5,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('النهائي',0,'knockout')])
DD=[('2026-09-28','2026-11-02'),('2026-10-05','2026-11-09'),('2026-10-12','2026-11-16')]
R=[[(B,J,'19:00',SH,1,None),(S,H,'19:00',ST,2,None)],
[(J,S,'19:00',JW,3,None),(H,B,'19:00',HW,4,None)],
[(S,B,'19:00',ST,5,None),(J,H,'19:30',JW,6,None)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['النهائي'],'الأول','الثاني',mn=1); tbd(t,st['النهائي'],'الثالث','الأول',mn=2); tbd(t,st['النهائي'],'الثاني','الثالث',mn=3)
# ---------- U18 girls ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 18 (بنات)',6,[('الدور الأول',1,'league'),('الدور الثاني',1,'league')])
DD=[('2026-09-27','2026-11-15'),('2026-10-04','2026-11-22'),('2026-10-11','2026-11-29'),('2026-10-18','2026-12-06'),('2026-10-25','2026-12-13'),('2026-11-01','2026-12-15'),('2026-11-08','2026-12-20')]
R=[[(B,MD,'17:00',SH,1,None),(S,G,'17:00',ST,2,None),(P,H,'17:00',HW,3,None)],
[(G,J,'16:00',GU,4,None),(MD,H,'17:00',Y25,5,None),(B,S,'17:00',SH,6,None)],
[(P,MD,'17:00',EM,7,None),(J,B,'19:30',JW,8,None),(H,S,'17:00',HW,9,None)],
[(H,J,'17:00',HW,10,None),(B,G,'17:00',SH,11,None),(S,P,'17:00',ST,12,None)],
[(G,H,'16:00',GU,13,None),(P,J,'19:30',EM,14,None),(MD,S,'17:00',Y25,15,None)],
[(P,G,'17:00',EM,16,None),(H,B,'17:00',HW,17,None),(J,MD,'17:00',JW,18,None)],
[(S,J,'17:00',ST,19,None),(B,P,'17:00',SH,20,None),(MD,G,'17:00',Y25,21,None)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
# ---------- U20 boys ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 20 (بنين)',7,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('النهائي',0,'knockout')])
DD=[('2026-09-29','2026-11-03'),('2026-10-06','2026-11-10'),('2026-10-13','2026-11-17'),('2026-10-20','2026-11-24'),('2026-10-27','2026-12-01')]
R=[[(J,B,'20:00',JW,1,None),(H,S,'18:00',PO,2,None)],
[(S,MH,'18:00',ST,3,None),(J,H,'20:00',JW,4,None)],
[(H,B,'18:00',PO,5,None),(MH,J,'18:00',ST,6,None)],
[(B,MH,'18:00',SH,7,None),(S,J,'18:00',JW,8,None)],
[(MH,H,'20:00',ST,9,None),(S,B,'18:00',ST,10,None)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['النهائي'],'الأول','الثاني',mn=1); tbd(t,st['النهائي'],'الثالث','الأول',mn=2); tbd(t,st['النهائي'],'الثاني','الثالث',mn=3)
# ---------- U20 girls ----------
t,st=tourn('بطولة الدقهلية ودمياط تحت 20 (إناث)',8,[('الدور الأول',1,'league'),('الدور الثاني',1,'league'),('النهائي',0,'knockout')])
DD=[('2026-09-28','2026-11-02'),('2026-10-05','2026-11-09'),('2026-10-12','2026-11-16'),('2026-10-19','2026-11-23'),('2026-10-26','2026-11-30')]
R=[[(B,J,'17:00',SH,1,None),(S,H,'17:00',ST,2,None)],
[(J,P,'17:00',JW,3,None),(H,B,'17:00',HW,4,None)],
[(P,H,'17:00',EM,5,None),(S,B,'17:00',ST,6,None)],
[(H,J,'17:00',HW,7,None),(P,S,'17:00',EM,8,None)],
[(B,P,'17:00',SH,9,None),(S,J,'17:00',JW,10,None)]]
league(t,st['الدور الأول'],st['الدور الثاني'],[list(d)+[r] for d,r in zip(DD,R)])
tbd(t,st['النهائي'],'الأول','الثاني',mn=1); tbd(t,st['النهائي'],'الثالث','الأول',mn=2); tbd(t,st['النهائي'],'الثاني','الثالث',mn=3)
db.commit()
print('inserted',ins)
for ag in range(1,9):
    r=db.execute("select t.name_ar,count(m.id) from tournaments t left join matches m on m.tournament_id=t.id where t.region_id=? and t.age_group_id=? group by t.id",(rid,ag)).fetchone()
    if r: print(ag,r[0],r[1])
