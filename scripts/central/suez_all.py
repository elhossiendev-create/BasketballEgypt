# -*- coding: utf-8 -*-
# Suez & Ismailia zone, 2026/27 leagues from official zone documents (owner, 2026-12-01). Fixtures only (no results given). Idempotent by (tournament, match_no).
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db'); c=db.cursor()
WD={'R':3,'S':6,'F':4,'W':2}  # Sun, Fri, Wed (python weekday)
def club(nm):
    r=c.execute("select id from clubs where name_ar=? and region_id=15",(nm,)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from clubs").fetchone()[0]+1
    c.execute("insert into clubs(id,name_ar,region_id,club_code,governorate,review_note) values(?,?,15,?,?,?)",(n,nm,'CLB-%04d'%n,'السويس','2026-12-01 from official Suez-Ismailia zone document')); return n
def team(nm,lab):
    cid=club(nm); r=c.execute("select id from teams where club_id=? and squad_label=?",(cid,lab)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from teams").fetchone()[0]+1
    c.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,cid,lab,nm,'TM-%05d'%n,'tm-%05d'%n)); return n
def venue(nm):
    r=c.execute("select id from venues where name_ar=? and region_id=15",(nm,)).fetchone()
    if r: return r[0]
    c.execute("insert into venues(name_ar,region_id) values(?,15)",(nm,)); return c.lastrowid
SEL,SCA,GHZ,SLM,TRS,MDN='منتخب السويس','هيئة قناة السويس','غزل السويس','مركز شباب السلام بالسويس','ترسانة السويس البحرية','مركز المدينة للتنمية الشبابية'
VE={'edu':'صالة التربية والتعليم بالمثلث','sel':'ملعب منتخب السويس','sca':'نادي هيئة قناة السويس (المفتوح)','slm':'مركز شباب السلام','mth':'مركز شباب المثلث','mdn':'مركز المدينة للتنمية الشبابية'}
# league: (age code, lab, tournament name, teams, fixtures[(round,no,date,time,wd,A,B,venue)])
L=[
 ('u14-girls','ناشئات تحت 14','دوري منطقة السويس والإسماعيلية تحت 14 سنة ناشئات',[SEL,SCA,GHZ,SLM],[
  (1,1,'2026-10-25','18:00','S',GHZ,SLM,'edu'),(1,2,'2026-10-30','16:00','F',SEL,SCA,'sel'),(1,3,'2026-11-01','18:00','S',SEL,SLM,'sel'),(1,4,'2026-11-06','16:00','F',SCA,GHZ,'sca'),(1,5,'2026-11-11','18:00','W',GHZ,SEL,'edu'),(1,6,'2026-11-20','16:00','F',SCA,SLM,'sca'),
  (2,7,'2026-11-22','18:00','S',SLM,GHZ,'slm'),(2,8,'2026-11-27','16:00','F',SCA,SEL,'sca'),(2,9,'2026-11-29','18:00','S',SLM,SEL,'slm'),(2,10,'2026-12-04','16:00','F',GHZ,SCA,'edu'),(2,11,'2026-12-09','18:00','W',SEL,GHZ,'sel'),(2,12,'2026-12-18','16:00','F',SLM,SCA,'slm')]),
 ('u14-boys','ناشئين تحت 14','دوري منطقة السويس والإسماعيلية تحت 14 سنة ناشئين',[SCA,GHZ,TRS],[
  (1,1,'2026-11-06','18:00','F',SCA,GHZ,'sca'),(1,2,'2026-11-13','16:00','F',TRS,SCA,'mth'),(1,3,'2026-11-19','18:00','R',GHZ,TRS,'edu'),
  (2,4,'2026-12-04','18:00','F',GHZ,SCA,'edu'),(2,5,'2026-12-11','16:00','F',SCA,TRS,'sca'),(2,6,'2026-12-16','18:00','W',TRS,GHZ,'mth')]),
 ('u16-girls','ناشئات تحت 16','دوري منطقة السويس والإسماعيلية تحت 16 سنة ناشئات',[SCA,MDN],[
  (1,1,'2026-11-20','18:00','F',SCA,MDN,'sca'),(2,2,'2026-12-18','18:00','F',MDN,SCA,'mdn')]),
 ('u16-boys','ناشئين تحت 16','دوري منطقة السويس والإسماعيلية تحت 16 سنة ناشئين',[SCA,GHZ],[
  (1,1,'2026-11-06','20:00','F',SCA,GHZ,'sca'),(2,2,'2026-12-04','20:00','F',GHZ,SCA,'edu')]),
 ('u18-girls','ناشئات تحت 18','دوري منطقة السويس والإسماعيلية تحت 18 سنة ناشئات',[SEL,SCA,MDN,TRS,SLM],[
  (1,1,'2026-10-28','18:00','W',TRS,MDN,'mth'),(1,2,'2026-10-30','18:00','F',SEL,SCA,'sel'),(1,3,'2026-11-04','18:00','W',MDN,SEL,'mdn'),(1,4,'2026-11-08','18:00','S',SEL,TRS,'sel'),(1,5,'2026-11-13','18:00','F',TRS,SCA,'mth'),(1,6,'2026-11-20','18:00','F',SCA,MDN,'sca'),
  (2,7,'2026-11-25','18:00','W',MDN,TRS,'mdn'),(2,8,'2026-11-27','18:00','F',SCA,SEL,'sca'),(2,9,'2026-12-02','18:00','W',SEL,MDN,'sel'),(2,10,'2026-12-06','18:00','S',TRS,SEL,'mth'),(2,11,'2026-12-11','18:00','F',SCA,TRS,'sca'),(2,12,'2026-12-18','18:00','F',MDN,SCA,'mdn'),(0,13,'2026-11-26','18:00','R',SLM,TRS,'mth')]),
 ('u20-boys','شباب تحت 20','دوري منطقة السويس والإسماعيلية تحت 20 سنة رجال',[SCA,TRS],[]),
]
out=[]
for code,lab,name,teams,fx in L:
    ag=c.execute("select id from age_groups where code=?",(code,)).fetchone()[0]
    r=c.execute("select id from tournaments where season_id=1 and region_id=15 and age_group_id=? and name_ar=?",(ag,name)).fetchone()
    if r: tid=r[0]
    else:
        c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,15,?,1,?,'active')",(ag,name)); tid=c.lastrowid
        c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدور التمهيدي'))
    sid=c.execute("select id from stages where tournament_id=? order by ordinal limit 1",(tid,)).fetchone()[0]
    T={nm:team(nm,lab) for nm in teams}
    for t in T.values():
        if not c.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,t)).fetchone(): c.execute("insert into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,t))
    n=0
    for rd,no,d,tm,wd,a,b,v in fx:
        assert datetime.date.fromisoformat(d).weekday()==WD[wd],(code,no,d)
        if c.execute("select 1 from matches where tournament_id=? and match_no=?",(tid,no)).fetchone(): continue
        c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'scheduled',?,?,?)",(tid,sid,d,tm,venue(VE[v]),T[a],T[b],rd,no,('المصدر: إعلان منطقة السويس والإسماعيلية (يعدل الجدول)' if no>12 else 'المصدر: جدول منطقة السويس والإسماعيلية الرسمي'))); n+=1
    out.append((tid,code,len(T),n))
db.commit(); print(out)
