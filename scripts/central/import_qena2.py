# -*- coding: utf-8 -*-
"""Qena region addendum: U16 girls Aluminium hall group (29/11-3/12). Idempotent."""
import sqlite3
n=sqlite3.connect('/tmp/central/multi_v3.db')
t=n.execute("select id from tournaments where name_ar='منطقة قنا والأقصر والبحر الأحمر ناشئات تحت 16 سنة'").fetchone()[0]
s=n.execute('select id from stages where tournament_id=?',(t,)).fetchone()[0]
rid=n.execute('select region_id from tournaments where id=?',(t,)).fetchone()[0]
if n.execute("select count(*) from groups where stage_id=? and name_ar like 'المجموعة الأولى%'",(s,)).fetchone()[0]: print('done'); raise SystemExit
n.execute("update groups set name_ar='مجموعة م ش محافظة قنا (27 نوفمبر)',ordinal=1 where stage_id=? and name_ar='مجموعة قنا'",(s,))
n.execute("update groups set ordinal=3 where stage_id=? and name_ar='مجموعة الغردقة'",(s,))
g=n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,2,1)",(s,'المجموعة الأولى (صالة الألومنيوم)')).lastrowid
def team(nm): return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label is null",('r%d:%s'%(rid,nm),)).fetchone()[0]
v=n.execute("select id from venues where name_ar='صالة الألومنيوم' and region_id=?",(rid,)).fetchone()
v=v[0] if v else n.execute("insert into venues(name_ar,region_id) values('صالة الألومنيوم',?)",(rid,)).lastrowid
AL,QG,LX,SD,MD='الألومنيوم','م ش محافظة قنا','م ش الأقصر','م ش سيدي عبد الرحيم','المدينة المنورة'
for x in (AL,QG,LX,SD,MD): n.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(g,team(x)))
D=[('2026-11-29','16:00',AL,MD,None),('2026-11-29','18:00',SD,QG,None),('2026-11-30','16:00',MD,SD,None),('2026-11-30','18:00',LX,QG,None),
('2026-12-01','16:00',AL,QG,None),('2026-12-01','18:00',QG,MD,None),('2026-12-02','16:00',QG,MD,'مكرر في الإعلان (نفس الماتش يوم 1/12)؛ مسجل كما نُشر'),('2026-12-02','18:00',AL,LX,None),
('2026-12-03','16:00',QG,AL,'مكرر في الإعلان (نفس الفريقين يوم 1/12)؛ مسجل كما نُشر'),('2026-12-03','18:00',SD,LX,None)]
for d,tm,a,b,nt in D:
    n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,notes) values(?,?,?,?,?,?,?,?,'scheduled',1,?)",(t,s,g,d,tm,v,team(a),team(b),nt))
n.commit(); print('ok')
