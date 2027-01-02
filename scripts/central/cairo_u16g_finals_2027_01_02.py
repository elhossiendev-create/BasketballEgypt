# -*- coding: utf-8 -*-
"""القاهرة ناشئات تحت ١٦ — نهائيات دوري السوبر، السبت ٢ يناير ٢٠٢٧ (بوستر المنطقة + كلام المالك).

صالة نادي مصر: ٢:٠٠ م الأهلي × الجزيرة (أ) · ٤:٠٠ م الزهور × الشمس (ب).
المالك عبر Main: مفيش «ب» غير الشمس — الأهلي والزهور فريق واحد، فبنستخدم سجلات الفريق
اللي بيلعب فعلًا في دوري السوبر (الاهلي (أ) ١٠١ والزهور (أ) ١٠٧) من غير أي فريق جديد.
مباريات قادمة بانتظار النتيجة. idempotent.
Usage: cairo_u16g_finals_2027_01_02.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TID, STAGE, DATE = 7, 345, '2027-01-02'
AHLY, GEZIRA, ZOHOUR, SHAMS_B = 101, 102, 107, 124
GAMES = [(AHLY, GEZIRA, '14:00'), (ZOHOUR, SHAMS_B, '16:00')]
VENUE_NAME = 'صالة نادي مصر'
NOTE = 'بوستر نهائيات دوري السوبر — منطقة القاهرة'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
v = c.execute('select id from venues where name_ar=?', (VENUE_NAME,)).fetchone()
if v:
    vid = v['id']
elif APPLY:
    vid = c.execute('insert into venues(name_ar) values(?)', (VENUE_NAME,)).lastrowid
    print('venue created', vid)
else:
    vid = None

added = 0
for a, b, t in GAMES:
    ex = c.execute('select id,match_time from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?',
                   (TID, DATE, a, b)).fetchone()
    if ex:
        print('already there', ex['id'], t)
        continue
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,
                     status,is_walkover,result_missing,notes) values(?,?,?,?,?,?,?,?,0,0,?)''',
                  (TID, STAGE, DATE, t, vid, a, b, 'scheduled', NOTE))
    added += 1
    print('added %s %s %s' % (t, a, b))
if APPLY:
    c.commit()
print('cairo u16g finals 2 Jan: added %d, venue %s' % (added, vid))
