# Murtabit men's league semi-finals, Nov 2026 (EBF YouTube titles + Ahly/Youm7/Masry Alyoum/Cairo24 reports). Idempotent.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db'); T=53
r=c.execute("select id from stages where tournament_id=? and name_ar='نصف النهائي'",(T,)).fetchone()
S=r[0] if r else c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,3,0,'knockout')",(T,'نصف النهائي')).lastrowid
src='المصدر: عنوان فيديو قناة الاتحاد المصري لكرة السلة على يوتيوب وتقارير صحفية'
n=0
for d,a,b,sa,sb,rd in [('2026-11-17',333,523,76,66,1),('2026-11-18',332,522,78,57,1),('2026-11-19',333,523,71,68,2),('2026-11-20',332,522,84,69,2)]:
    if c.execute("select 1 from matches where tournament_id=? and stage_id=? and match_date=? and team_a_id=?",(T,S,d,a)).fetchone(): continue
    c.execute("insert into matches(tournament_id,stage_id,match_date,venue_id,team_a_id,team_b_id,score_a,score_b,status,round_no,match_no,notes) values(?,?,?,129,?,?,?,?,'finished',?,?,?)",(T,S,d,a,b,sa,sb,rd,n+1,src)); n+=1
for t in (332,333,522,523): c.execute("insert or ignore into tournament_teams(tournament_id,team_id,registered_on,status) values(?,?,?,?)",(T,t,'2026-11-17','participating'))
c.commit(); print('added',n,'stage',S)
