# -*- coding: utf-8 -*-
"""Alexandria U18 boys final round, first cluster (3-5 Dec 2026), from the official Alexandria zone poster the user sent 2/12/2026. Fixtures only. Idempotent; poster overrides older data."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db')
T=10; SN='الدور النهائي - الدورة المجمعة الأولى'
NOTE='المصدر: بوستر منطقة الإسكندرية لكرة السلة - جدول مباريات الدور النهائي تحت 18 سنة، الدورة المجمعة الأولى'
r=db.execute("select id from stages where tournament_id=? and name_ar=?",(T,SN)).fetchone()
if not r:
    o=db.execute("select max(ordinal) from stages where tournament_id=?",(T,)).fetchone()[0]+1
    db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,1,'league')",(T,SN,o))
    r=db.execute("select max(id) from stages").fetchone()
S=r[0]
g=db.execute("select id from groups where stage_id=?",(S,)).fetchone()
if not g:
    db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)",(S,'المجموعة 1')); g=db.execute("select max(id) from groups").fetchone()
G=g[0]
def venue(n):
    v=db.execute("select id from venues where region_id=3 and name_ar=?",(n,)).fetchone()
    if not v:
        db.execute("insert into venues(name_ar,region_id) values(?,3)",(n,)); v=db.execute("select max(id) from venues").fetchone()
    vid=v[0]
    if not db.execute("select 1 from venue_alias where venue_id=? and place_id is not null",(vid,)).fetchone():
        k='الإسكندرية|'+n
        pl=db.execute("select id from venue_places where key=?",(k,)).fetchone()
        if not pl:
            db.execute("insert into venue_places(key,name_ar,gov,kind,location_source,notes,updated_at,loc_status) values(?,?,'الإسكندرية','venue',?,?,datetime('now'),'unverified')",(k,n,'بوستر منطقة الإسكندرية لكرة السلة (2/12/2026): اسم القاعة فقط','أضيف من بوستر الدور النهائي تحت 18؛ لا يوجد رابط خريطة موثق'))
            pl=db.execute("select max(id) from venue_places").fetchone()
        db.execute("insert into venue_alias(alias,place_id,venue_id,source) values(?,?,?,'DB venues')",(n,pl[0],vid))
    return vid
ITT,GEY,SMO,SPO=161,49,158,33
rows=[('2026-12-03','18:00',ITT,GEY,'صالة الاتحاد'),('2026-12-03','16:00',SMO,SPO,'صالة سموحة'),
('2026-12-04','18:00',GEY,SMO,'المدينة الجامعية'),('2026-12-04','16:00',SPO,ITT,'صالة سبورتنج'),
('2026-12-05','16:00',SPO,GEY,'صالة سبورتنج'),('2026-12-05','16:00',ITT,SMO,'صالة الاتحاد')]
for i,(d,t,a,b,vn) in enumerate(rows,1):
    v=venue(vn)
    m=db.execute("select id from matches where tournament_id=? and stage_id=? and team_a_id=? and team_b_id=?",(T,S,a,b)).fetchone()
    if m: db.execute("update matches set match_date=?,match_time=?,venue_id=?,group_id=?,notes=? where id=?",(d,t,v,G,NOTE,m[0]))
    else: db.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,notes,match_no) values(?,?,?,?,?,?,?,?,'scheduled',?,?)",(T,S,G,d,t,v,a,b,NOTE,i))
db.commit(); print('alex u18 boys final cluster ok stage',S)
