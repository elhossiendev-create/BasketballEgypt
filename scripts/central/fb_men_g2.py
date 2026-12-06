# -*- coding: utf-8 -*-
# EBF First Division B men 2026/27, group 2 preliminary, REVISED schedule after Damietta withdrawal (official document, owner 2026-12-01). Idempotent.
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db');c=db.cursor()
NAME='الدرجة الأولى ب رجال - الدور التمهيدي - المجموعة الثانية'
def club(nm,rg):
    r=c.execute("select id from clubs where name_ar=? and region_id=?",(nm,rg)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from clubs").fetchone()[0]+1
    c.execute("insert into clubs(id,name_ar,region_id,club_code,review_note) values(?,?,?,?,?)",(n,nm,rg,'CLB-%04d'%n,'created 2026-12-01 from EBF First Division B men document; zone to confirm'));return n
def team(cid,nm):
    r=c.execute("select id from teams where club_id=? and squad_label is null",(cid,)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from teams").fetchone()[0]+1
    c.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,NULL,?,?,?)",(n,cid,nm,'TM-%05d'%n,'tm-%05d'%n));return n
T={'كابسي':231,'الحوار':527,'المنتصر':159,'التوفيق':team(club('م ش التوفيق',14),'م ش التوفيق'),'التنمية':team(club('م ش التنمية بالمنصورة',14),'م ش التنمية بالمنصورة')}
DAM=541
r=c.execute("select id from tournaments where name_ar=?",(NAME,)).fetchone()
if r: tid=r[0]
else:
    c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,8,14,1,?,'active')",(NAME,));tid=c.lastrowid
    c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدور التمهيدي'))
sid=c.execute("select id from stages where tournament_id=?",(tid,)).fetchone()[0]
g=c.execute("select id from groups where stage_id=?",(sid,)).fetchone()
if g: gid=g[0]
else: c.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)",(sid,'المجموعة الثانية'));gid=c.lastrowid
for t in T.values():
    if not c.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,t)).fetchone(): c.execute("insert into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,t))
if not c.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,DAM)).fetchone(): c.execute("insert into tournament_teams(tournament_id,team_id,status,note,withdrawn) values(?,?,'withdrawn','انسحاب نادي دمياط حسب تعديل لجنة المسابقات',1)",(tid,DAM))
L1=[('2026-10-30','الحوار','التنمية'),('2026-10-30','التوفيق','المنتصر'),('2026-11-06','التنمية','كابسي'),('2026-11-06','المنتصر','الحوار'),('2026-11-13','كابسي','التوفيق'),('2026-11-13','التنمية','المنتصر'),('2026-11-20','المنتصر','كابسي'),('2026-11-20','الحوار','التوفيق'),('2026-11-27','التوفيق','التنمية'),('2026-11-27','كابسي','الحوار')]
L2=['2026-12-04','2026-12-04','2026-12-11','2026-12-11','2026-12-18','2026-12-18','2026-12-25','2026-12-25','2027-01-01','2027-01-01']
n=0
for i,((d,a,b),d2) in enumerate(zip(L1,L2),1):
    for no,dd,x,y,rd in ((i,d,a,b,1),(i+10,d2,b,a,2)):
        assert datetime.date.fromisoformat(dd).weekday()==4
        if c.execute("select 1 from matches where group_id=? and match_no=?",(gid,no)).fetchone(): continue
        c.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,'17:00',?,?,'scheduled',?,?,?)",(tid,sid,gid,dd,T[x],T[y],rd,no,'المصدر: جدول بطولة الدرجة الأولى ب رجال الرسمي بعد تعديل اعتذار نادي دمياط'));n+=1
db.commit();print(tid,n)
