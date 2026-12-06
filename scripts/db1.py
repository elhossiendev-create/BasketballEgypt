import sqlite3, json
c = sqlite3.connect('/tmp/bk/data/multi_v3.db')
c.row_factory = sqlite3.Row


def cols(t):
    return [r[1] for r in c.execute('PRAGMA table_info(%s)' % t)]


for t in ('tournaments', 'stages', 'groups', 'matches', 'teams', 'clubs', 'standings', 'tournament_champion'):
    print('==', t, cols(t))

print('\n-- Cairo tournaments:')
for r in c.execute("SELECT * FROM tournaments WHERE name LIKE '%قاهرة%' OR name LIKE '%Cairo%' LIMIT 10"):
    print(dict(r))
