# -*- coding: utf-8 -*-
"""Egypt Cup — WOMEN (2026/27): the round of 8, and the removal of the men's cup I built by mistake.

The owner corrected the sheet's reading on 28 Dec 2026: the bracket he sent («بطولة كاس مصر سيدات
٢٠٢٦/٢٠٢٧», دور الـ٨, الأحد ٣/١/٢٠٢٧, ٦:٠٠ م) is the WOMEN's cup, not the men's. So:

  * the men's tournament created earlier (id 141), its stage, its three matches and its page are removed;
  * the round of 8 goes into the existing «كأس مصر سيدات» (tournament 139, stage «دور الـ16» already
    holds the previous round).

Of the four ties, two can be written now — الزمالك × الجزيرة and الأهلي × مصر للتأمين — because both
clubs have a women's team row. دمنهور and الاتحاد السكندري have no women's team row in the database,
and a new team needs the owner's word, so those two ties are held back.

Idempotent. Usage: egypt_cup_women_2026_27.py [--apply]
"""
import os
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/gm'
APPLY = '--apply' in sys.argv
MEN_TOUR, MEN_STAGE = 141, 336
WOMEN_TOUR = 139
STAGE = 'دور الـ٨'
DATE, TIME = '2027-01-03', '18:00'
NOTE = ('من جدول الاتحاد المصري الرسمي لكأس مصر سيدات ٢٦/٢٧ (دور الـ٨، الأحد ٣/١/٢٠٢٧، ٦:٠٠ م) — '
        'أرسله المالك ٢٨ ديسمبر ٢٠٢٦. الملعب مكتوب باسم النادي صاحب الأرض.')
TEAMS = {'الزمالك': 505, 'الجزيرة': 496, 'الأهلي': 494, 'مصر للتأمين': 495}
VENUES = {'الترسانة': 80, 'الأهلي': 182}
MATCHES = [('الزمالك', 'الجزيرة', 'الترسانة'), ('الأهلي', 'مصر للتأمين', 'الأهلي')]
HELD = [('دمنهور', 'سموحة', 'دمنهور'), ('هليوبوليس', 'الاتحاد', 'هليوبوليس')]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row

# 1) remove the men's cup built by mistake
if APPLY:
    db.execute('delete from matches where tournament_id=?', (MEN_TOUR,))
    db.execute('delete from stages where tournament_id=?', (MEN_TOUR,))
    db.execute('delete from tournaments where id=?', (MEN_TOUR,))
    db.commit()
    print('men cup removed (tournament %d)' % MEN_TOUR)
    page = os.path.join(ROOT, 'p/c-cup-men.html')
    if os.path.exists(page):
        os.remove(page)
        print('page c-cup-men.html removed')
else:
    print('would remove the men cup (tournament %d) and its page' % MEN_TOUR)

# 2) the women's round of 8
st = db.execute('select id from stages where tournament_id=? and name_ar=?', (WOMEN_TOUR, STAGE)).fetchone()
if st:
    sid = st['id']
else:
    sid = None if not APPLY else db.execute(
        'insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,?,2,0)',
        (WOMEN_TOUR, STAGE)).lastrowid
    print('stage %s created' % sid)

for home, away, ven in MATCHES:
    a, b, v = TEAMS[home], TEAMS[away], VENUES[ven]
    row = db.execute('select id from matches where tournament_id=? and match_date=? and '
                     '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                     (WOMEN_TOUR, DATE, a, b, b, a)).fetchone()
    if row:
        print('m-%d exists' % row['id'])
        continue
    if not APPLY:
        print('would add %s × %s' % (home, away))
        continue
    mid = db.execute('insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,'
                     'venue_id,status,notes) values(?,?,?,?,?,?,?,?,?)',
                     (WOMEN_TOUR, sid, DATE, TIME, a, b, v, 'scheduled', NOTE)).lastrowid
    print('m-%d added %s × %s' % (mid, home, away))
if APPLY:
    db.commit()
for home, away, ven in HELD:
    print('held: %s × %s (no women team row)' % (home, away))
print('applied' if APPLY else 'dry-run (pass --apply to write)')
