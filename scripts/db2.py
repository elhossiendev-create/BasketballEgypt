import sqlite3
c = sqlite3.connect('/tmp/bk/data/multi_v3.db')
c.row_factory = sqlite3.Row
print('-- regions:')
for r in c.execute('SELECT * FROM regions'):
    print(dict(r))
print('-- age_groups:')
for r in c.execute('SELECT * FROM age_groups'):
    print(dict(r))
print('-- Cairo tournaments:')
for r in c.execute("SELECT * FROM tournaments WHERE name_ar LIKE '%قاهرة%' OR name_en LIKE '%Cairo%' LIMIT 12"):
    print(dict(r))
print('-- seasons:')
for r in c.execute('SELECT * FROM seasons'):
    print(dict(r))
