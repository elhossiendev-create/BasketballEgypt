# -*- coding: utf-8 -*-
"""Murtabit league (tournaments 87 women / 88 U16 girls), round of 8 -> semifinal. Source: EBF Facebook images sent 30/11/2026:
group tables (women, total points only; ranks) + semifinal schedule at Burj El Arab hall (gold times = Murtabit U16, white = women).
Idempotent. No scores invented."""
import sqlite3,os
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
n.execute("create table if not exists group_points(group_id integer not null, team_id integer not null, rank integer not null, total_pts integer not null, source text, primary key(group_id,team_id))")
def tid(name,label):
    return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label=?",('r8:'+name,label)).fetchone()[0]
T={'سيدات':[('المجموعة الأولى',[('سبورتنج',23),('هليوبوليس',19),('الصيد',16),('البنك الأهلي',14)]),
 ('المجموعة الثانية',[('الأهلي',22),('سموحة',21),('مصر للتأمين',15),('الجزيرة',14)]),
 ('المجموعة الثالثة',[('نيوجيزة',23),('مدينة نصر',20),('السكة الحديد',15),('جزيرة الورد',14)]),
 ('المجموعة الرابعة',[('الزهور',22),('الأوليمبي',20),('الشمس',15),('الزمالك',15)])]}
for gname,rows in T['سيدات']:
    g=n.execute("select g.id from groups g join stages s on s.id=g.stage_id where s.tournament_id=87 and g.name_ar like ?",(gname+'%',)).fetchone()[0]
    for r,(nm,p) in enumerate(rows,1):
        n.execute("insert or replace into group_points values(?,?,?,?,?)",(g,tid(nm,'سيدات'),r,p,'EBF image 30/11/2026'))
v=n.execute("select id from venues where name_ar='صالة برج العرب'").fetchone()
vid=v[0] if v else n.execute("insert into venues(name_ar,region_id) values('صالة برج العرب',8)").lastrowid
LEG=[('2026-11-24',[('سبورتنج','سموحة',0),('الأهلي','هليوبوليس',1)]),('2026-11-26',[('هليوبوليس','الأهلي',0),('سموحة','سبورتنج',1)])]
# time pairs per slot: (murtabit U16 girls, women)
TM=[('14:00','18:00'),('16:00','20:00')]
for t,label,k in ((87,'سيدات',1),(88,'تحت 16 بنات',0)):
    if n.execute("select 1 from stages where tournament_id=? and name_ar='نصف النهائي (ذهاب وإياب)'",(t,)).fetchone(): continue
    s=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,2,0,'knockout')",(t,'نصف النهائي (ذهاب وإياب)')).lastrowid
    for d,ms in LEG:
        for a,b,slot in ms:
            ta,tb=tid(a,label),tid(b,label)
            for x in (ta,tb): n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(t,x))
            n.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no) values(?,?,?,?,?,?,?,'scheduled',2)",(t,s,d,TM[slot][k],vid,ta,tb))
# women's round-of-8 league matches are all played (the group tables cover 6 games each): show as ended, no score
n.execute("update matches set result_missing=1 where tournament_id=87 and group_id is not null and score_a is null")
n.commit(); print('ok')
