# Giza U14 girls: Bank Ahly 30-28 6 October, Fri 2026-12-04 (user-confirmed date via Main 11:23).
# Stage "الدور النهائي" is the round after "الدور قبل النهائي" (finished 2026-12-01); the post did not name the round.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db'); T=26
r=c.execute("select id from stages where tournament_id=? and name_ar='الدور النهائي'",(T,)).fetchone()
S=r[0] if r else c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,3,0,'knockout')",(T,'الدور النهائي')).lastrowid
D='2026-12-04'; A,B=221,207  # البنك الأهلي ، 6 أكتوبر
ex=c.execute("select id from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?",(T,D,A,B)).fetchone()
if ex:
    print('exists',ex[0])
else:
    c.execute("insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,score_a,score_b,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'finished',1,1,?)",
      (T,S,D,A,B,30,28,'المصدر: منشور نادي البنك الأهلي 4 ديسمبر 2026 (الملعب غير مذكور)'))
    print('added match',c.execute("select last_insert_rowid()").fetchone()[0],'stage',S)
for t in (A,B): c.execute("insert or ignore into tournament_teams(tournament_id,team_id,registered_on,status) values(?,?,?,?)",(T,t,D,'participating'))
c.commit()
for row in c.execute("select m.id,m.match_date,s.name_ar,ta.name_ar,m.score_a,m.score_b,tb.name_ar,m.status from matches m join stages s on s.id=m.stage_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.tournament_id=? and m.stage_id=?",(T,S)):
    print(row)
