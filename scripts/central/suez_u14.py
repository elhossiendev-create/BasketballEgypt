# -*- coding: utf-8 -*-
# Suez & Ismailia zone, U14 girls league 2026/27, first round only (official zone document sent by owner 2026-12-01). Idempotent. Fixtures only (no results were given).
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db'); c=db.cursor()
NAME='دوري منطقة السويس والإسماعيلية تحت 14 سنة ناشئات'
def club(nm):
    r=c.execute("select id from clubs where name_ar=? and region_id=15",(nm,)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from clubs").fetchone()[0]+1
    c.execute("insert into clubs(id,name_ar,region_id,club_code,governorate,review_note) values(?,?,15,?,?,?)",(n,nm,'CLB-%04d'%n,'السويس','2026-12-01 from official Suez-Ismailia zone document'))
    return n
def team(cid,nm):
    r=c.execute("select id from teams where club_id=? and squad_label='ناشئات تحت 14'",(cid,)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from teams").fetchone()[0]+1
    c.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,cid,'ناشئات تحت 14',nm,'TM-%05d'%n,'tm-%05d'%n)); return n
def venue(nm):
    r=c.execute("select id from venues where name_ar=? and region_id=15",(nm,)).fetchone()
    if r: return r[0]
    c.execute("insert into venues(name_ar,region_id) values(?,15)",(nm,)); return c.lastrowid
T={}
for k,nm in {'sel':'منتخب السويس','sca':'هيئة قناة السويس','ghz':'غزل السويس','slm':'مركز شباب السلام بالسويس'}.items():
    # reuse existing club if the zone already has one (e.g. from First Division women entry)
    T[k]=team(club(nm),nm)
r=c.execute("select id from tournaments where season_id=1 and region_id=15 and age_group_id=2 and name_ar=?",(NAME,)).fetchone()
if r: tid=r[0]
else:
    c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,15,2,1,?,'active')",(NAME,)); tid=c.lastrowid
    c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدور التمهيدي - الدور الأول'))
sid=c.execute("select id from stages where tournament_id=? order by ordinal limit 1",(tid,)).fetchone()[0]
for t in T.values():
    if not c.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,t)).fetchone(): c.execute("insert into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,t))
V={'edu':venue('صالة التربية والتعليم بالمثلث'),'sel':venue('ملعب منتخب السويس'),'sca':venue('نادي هيئة قناة السويس (المفتوح)')}
M=[('2026-10-25','18:00','ghz','slm','edu'),('2026-10-30','16:00','sel','sca','sel'),('2026-11-01','18:00','sel','slm','sel'),('2026-11-06','16:00','sca','ghz','sca'),('2026-11-11','18:00','ghz','sel','edu'),('2026-11-20','16:00','sca','slm','sca')]
n=0
for i,(d,tm,a,b,v) in enumerate(M,1):
    if c.execute("select 1 from matches where tournament_id=? and match_no=?",(tid,i)).fetchone(): continue
    c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'scheduled',1,?,?)",(tid,sid,d,tm,V[v],T[a],T[b],i,'المصدر: جدول منطقة السويس والإسماعيلية الرسمي'))
    n+=1
db.commit(); print('tournament',tid,'teams',T,'matches added',n)
