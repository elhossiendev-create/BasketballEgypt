# Cairo U14 boys Super final round, poster 2026-12-01. Fixtures only. Idempotent.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
T=1
r=c.execute("select id from venues where name_ar='صالة 3 باستاد القاهرة الدولي'").fetchone()
V=r[0] if r else c.execute("insert into venues(name_ar,region_id) values('صالة 3 باستاد القاهرة الدولي',2)").lastrowid
r=c.execute("select id from stages where tournament_id=? and name_ar='نهائي السوبر'",(T,)).fetchone()
S=r[0] if r else c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,6,0,'league')",(T,'نهائي السوبر')).lastrowid
Z,H,G,W,A,P,SH,TL=26,11,6,32,1,25,16,31
low='الترتيب من الخامس إلى الثامن';top='الترتيب من الأول إلى الرابع'
src='المصدر: بوستر نهائيات منطقة القاهرة (نهائي دوري السوبر)، '
D=[('2026-12-02',[(Z,H,'14:00',low),(G,W,'16:00',low),(A,P,'18:00',top),(SH,TL,'20:00',top)]),
('2026-12-04',[(Z,W,'14:00',low),(H,G,'16:00',low),(A,TL,'18:00',top),(P,SH,'20:00',top)]),
('2026-12-06',[(W,H,'14:00',low),(Z,G,'16:00',low),(TL,P,'18:00',top),(A,SH,'20:00',top)])]
n=0
for rd,(d,ms) in enumerate(D,1):
  for i,(a,b,t,note) in enumerate(ms,1):
    if c.execute("select 1 from matches where tournament_id=? and stage_id=? and match_date=? and team_a_id=? and team_b_id=?",(T,S,d,a,b)).fetchone():continue
    c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'scheduled',?,?,?)",(T,S,d,t,V,a,b,rd,i,src+note));n+=1
c.commit();print('added',n,'venue',V,'stage',S)
