# Cairo U14 GIRLS Super placement round, posters of 2026-12-01 (3, 5, 7 Dec 2026). Fixtures only. Idempotent.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
T=3
V=c.execute("select id from venues where name_ar='صالة 3 باستاد القاهرة الدولي'").fetchone()[0]
r=c.execute("select id from stages where tournament_id=? and name_ar='مرحلة تحديد المراكز (السوبر)'",(T,)).fetchone()
S=r[0] if r else c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,7,0,'league')",(T,'مرحلة تحديد المراكز (السوبر)')).lastrowid
# team ids (tournament 3): Ahly 1, Madinet Nasr 3, Gezira 6, Heliopolis 11, Shams 16, Zohour 26, Wadi Degla Maadi 32, Green Hills (A) 73
A,N,G,H,SH,Z,W,GH=1,3,6,11,16,26,32,73
low='الترتيب من الخامس إلى الثامن';top='الترتيب من الأول إلى الرابع'
src='المصدر: جداول اتحاد كرة السلة – منطقة القاهرة (نهائي دوري السوبر، ناشئات تحت 14 سنة)، '
D=[('2026-12-03',[(H,N,'14:00',low),(SH,GH,'16:00',low),(A,Z,'18:00',top),(G,W,'20:00',top)]),
('2026-12-05',[(H,GH,'14:00',low),(N,SH,'16:00',low),(A,W,'18:00',top),(Z,G,'20:00',top)]),
('2026-12-07',[(GH,N,'14:00',low),(H,SH,'16:00',low),(W,Z,'18:00',top),(A,G,'20:00',top)])]
n=0
for rd,(d,ms) in enumerate(D,1):
  for i,(a,b,t,note) in enumerate(ms,1):
    if c.execute("select 1 from matches where tournament_id=? and stage_id=? and match_date=? and team_a_id=? and team_b_id=?",(T,S,d,a,b)).fetchone():continue
    c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'scheduled',?,?,?)",(T,S,d,t,V,a,b,rd,i,src+note));n+=1
c.commit();print('added',n,'stage',S)
