import sqlite3
c = sqlite3.connect('/tmp/bk/data/multi_v3.db')
c.row_factory = sqlite3.Row
print('-- stages of tournament 1:')
for r in c.execute('SELECT * FROM stages WHERE tournament_id=1'):
    print(dict(r))
print('-- groups:')
for r in c.execute('SELECT * FROM groups WHERE stage_id IN (SELECT id FROM stages WHERE tournament_id=1)'):
    print(dict(r))
print('-- recent matches in tournament 1 (last 12 by date):')
for r in c.execute('''SELECT m.id,m.match_date,m.score_a,m.score_b,m.status,m.stage_id,m.group_id,
       ta.name_ar ta,tb.name_ar tb,m.notes
       FROM matches m LEFT JOIN teams ta ON ta.id=m.team_a_id LEFT JOIN teams tb ON tb.id=m.team_b_id
       WHERE m.tournament_id=1 ORDER BY m.match_date DESC, m.id DESC LIMIT 12'''):
    print(dict(r))
print('-- count matches t1:', c.execute('SELECT count(*) FROM matches WHERE tournament_id=1').fetchone()[0])
print('-- teams named Ahly/Shams:')
for r in c.execute("SELECT t.id,t.club_id,t.name_ar,t.name_en,t.squad_label FROM teams t WHERE t.name_ar LIKE '%الأهلي%' OR t.name_ar LIKE '%الشمس%' OR t.name_ar LIKE '%شمس%' LIMIT 20"):
    print(dict(r))
