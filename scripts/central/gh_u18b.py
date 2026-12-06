# -*- coding: utf-8 -*-
"""Gharbia U18 boys final round fixture from the official GHARBIYA EBF poster (1/12/2026 8:00 PM, Kafr El Zayat hall). Fixture only, no result. Idempotent."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db')
N='منطقة الغربية ناشئين تحت 18 سنة'
if not db.execute("select 1 from tournaments where region_id=9 and name_ar=?",(N,)).fetchone():
    db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,9,5,1,?,'active')",(N,))
    t=db.execute("select id from tournaments where region_id=9 and name_ar=?",(N,)).fetchone()[0]
    db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,0,'knockout')",(t,'الدور النهائي'))
    s=db.execute("select max(id) from stages").fetchone()[0]
    r=db.execute("select id from clubs where region_id=9 and name_ar='كفر الزيات'").fetchone()
    if not r:
        n=db.execute("select max(id) from clubs").fetchone()[0]+1
        db.execute("insert into clubs(id,name_ar,slug,region_id,club_code,verification_status,verification_source,last_verified) values(?,?,?,?,?,?,?,?)",(n,'كفر الزيات','sr:wb:كفر الزيات',9,'CLB-%04d'%n,'يحتاج مراجعة','بوستر منطقة الغربية لكرة السلة (GHARBIYA EBF) 2026-12-01','2026-12-01'))
        r=(n,)
    tn=db.execute("select max(id) from teams").fetchone()[0]+1
    db.execute("insert into teams(id,club_id,name_ar,team_code,slug) values(?,?,?,?,?)",(tn,r[0],'كفر الزيات','TM-%05d'%tn,'tm-%05d'%tn))
    v=db.execute("select id from venues where region_id=9 and name_ar='كفر الزيات'").fetchone()
    if not v:
        db.execute("insert into venues(name_ar,region_id) values('كفر الزيات',9)"); v=db.execute("select max(id) from venues").fetchone()
    db.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,notes) values(?,?,?,?,?,?,?,?,?)",
      (t,s,'2026-12-01','20:00',v[0],338,tn,'scheduled','المصدر: بوستر منطقة الغربية لكرة السلة (GHARBIYA EBF) - الدور النهائي تحت 18 أولاد، 1/12/2026 الساعة 8:00 م، ملعب كفر الزيات (خانات النتيجة فارغة)'))
    db.commit()
