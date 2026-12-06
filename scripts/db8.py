import sqlite3
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
print('-- imported_standings cols:', [r[1] for r in c.execute('PRAGMA table_info(imported_standings)')])
print('-- imported_standings for group 218 teams:')
for r in c.execute('SELECT * FROM imported_standings LIMIT 3'):
    print(dict(r))
print('-- legacy_rows sample cols:', [r[1] for r in c.execute('PRAGMA table_info(legacy_rows)')])
print('-- extra_fixtures cols:', [r[1] for r in c.execute('PRAGMA table_info(extra_fixtures)')])
for r in c.execute("SELECT * FROM extra_fixtures LIMIT 5"):
    print(dict(r))
print('-- standings rows for this stage groups:')
for r in c.execute("""SELECT st.*, t.name_ar FROM standings st JOIN teams t ON t.id=st.team_id
   WHERE st.group_id IN (SELECT id FROM groups WHERE stage_id=218)"""):
    print(dict(r))
