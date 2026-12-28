# -*- coding: utf-8 -*-
"""Women's team rows for Damanhour and Ittihad, then the two remaining Egypt Cup quarter-finals.

Owner's word (28 Dec 2026): the federation's official cup bracket has a women's team for both clubs, so
a «سيدات» team row is created for each (source: that official bracket), and their round-of-8 ties are
written with the same date, time and venue as the sheet.

Idempotent: a team row is only created when the club has none, and a match only when it is missing.

Usage: egypt_cup_women_teams_2026_27.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
WOMEN_TOUR = 139
DATE, TIME = '2027-01-03', '18:00'
NOTE = ('من جدول الاتحاد المصري الرسمي لكأس مصر سيدات ٢٦/٢٧ (دور الـ٨، الأحد ٣/١/٢٠٢٧، ٦:٠٠ م) — '
        'أرسله المالك ٢٨ ديسمبر ٢٠٢٦. الملعب مكتوب باسم النادي صاحب الأرض.')

# (club id, team name, team code)
NEW = [(378, 'ألعاب دمنهور', 'TM-00657'), (35, 'الاتحاد السكندري', 'TM-00658')]
VENUES = {'دمنهور': 180, 'هليوبوليس': 183}
MATCHES = [('ألعاب دمنهور', 'سموحة', 'دمنهور'), ('هليوبوليس', 'الاتحاد السكندري', 'هليوبوليس')]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
ids = {}
for club, name, code in NEW:
    row = db.execute("select id from teams where club_id=? and squad_label='سيدات'", (club,)).fetchone()
    if row:
        ids[name] = row['id']
        print('women team exists: %s (%d)' % (name, row['id']))
        continue
    if not APPLY:
        print('would create women team %s (club %d)' % (name, club))
        continue
    tid = db.execute('insert into teams(club_id,squad_label,name_ar,name_en,team_code,slug) values(?,?,?,?,?,?)',
                     (club, 'سيدات', name, None, code, code.lower().replace('tm-', 'tm-'))).lastrowid
    ids[name] = tid
    print('women team created: %s (%d)' % (name, tid))

# the other three clubs already have a women's row
for nm, cid in (('سموحة', 36), ('هليوبوليس', 11), ('الجزيرة', 6), ('الزمالك', 127),
                ('الأهلي', 1), ('مصر للتأمين', 5)):
    row = db.execute("select id from teams where club_id=? and squad_label='سيدات'", (cid,)).fetchone()
    if row:
        ids.setdefault(nm, row['id'])

if APPLY:
    st = db.execute("select id from stages where tournament_id=? and name_ar='دور الـ٨'", (WOMEN_TOUR,)).fetchone()
    sid = st['id'] if st else db.execute(
        'insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,?,2,0)',
        (WOMEN_TOUR,)).lastrowid
    for home, away, ven in MATCHES:
        if home not in ids or away not in ids:
            print('skip %s × %s (team id missing)' % (home, away))
            continue
        a, b = ids[home], ids[away]
        row = db.execute('select id from matches where tournament_id=? and match_date=? and '
                         '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                         (WOMEN_TOUR, DATE, a, b, b, a)).fetchone()
        if row:
            print('m-%d exists' % row['id'])
            continue
        mid = db.execute('insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,'
                         'venue_id,status,notes) values(?,?,?,?,?,?,?,?,?)',
                         (WOMEN_TOUR, sid, DATE, TIME, a, b, VENUES[ven], 'scheduled', NOTE)).lastrowid
        print('m-%d added %s × %s' % (mid, home, away))
    db.commit()
print('applied' if APPLY else 'dry-run (pass --apply to write)')
