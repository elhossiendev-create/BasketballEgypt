import sqlite3
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT m.id,m.match_date,m.match_time,m.notes,m.score_a,m.score_b,m.status,m.is_walkover,
       ta.name_ar a, tb.name_ar b
       FROM matches m JOIN stages s ON s.id=m.stage_id
       JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
       WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id=1
       ORDER BY m.match_date, m.match_no""").fetchall()
print('total matches in stage:', len(rows))
for r in rows:
    br = '1-4' if ('الأول' in (r['notes'] or '') and 'الرابع' in (r['notes'] or '')) else ('5-8' if 'الخامس' in (r['notes'] or '') else '?')
    print(r['id'], r['match_date'], br, '|', r['a'], r['score_a'], '-', r['score_b'], r['b'], '|', r['status'])
