import sqlite3
c = sqlite3.connect('/tmp/bk/data/multi_v3.db')
c.row_factory = sqlite3.Row
print('match_history cols:', [r[1] for r in c.execute('PRAGMA table_info(match_history)')])
print('sample history:', [dict(r) for r in c.execute('SELECT * FROM match_history ORDER BY rowid DESC LIMIT 2')])
print('champion rows:', [dict(r) for r in c.execute('SELECT * FROM tournament_champion LIMIT 10')])
print('champion cols:', [r[1] for r in c.execute('PRAGMA table_info(tournament_champion)')])
for mid in (4436, 4437, 4438, 4439):
    r = dict(c.execute('SELECT * FROM matches WHERE id=?', (mid,)).fetchone())
    print(mid, r['match_date'], r['team_a_id'], r['team_b_id'], r['score_a'], r['score_b'], r['status'], r['round_no'], r['match_no'])
