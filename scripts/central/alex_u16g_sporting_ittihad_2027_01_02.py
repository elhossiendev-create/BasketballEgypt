# -*- coding: utf-8 -*-
"""إسكندرية ناشئات ١٦: سبورتنج ٦٨–٦٦ الاتحاد (بعد وقت إضافي) — ٢ يناير ٢٠٢٧، صالة نادي سبورتنج.

من بث قناة منطقة الإسكندرية (سكور بورد، نهاية الوقت الإضافي؛ آخر الربع الرابع ٥٧–٥٧).
المرحلة: «مرحلة ١٦ سنة ناشئات» (281) — نفس مرحلة ماتشات الفرق الأربعة (مفيش مرحلة «دور نهائي» في t8).
الميعاد مش مذكور في المصدر فمش مكتوب. idempotent.
Usage: alex_u16g_sporting_ittihad_2027_01_02.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TID, STAGE, DATE, VENUE = 8, 281, '2027-01-02', 159
SPORTING, ITTIHAD = 33, 44
NOTE = 'بث قناة منطقة الإسكندرية الرسمية — سكور بورد نهاية الوقت الإضافي'

c = sqlite3.connect(DB)
row = c.execute('select id from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?',
                (TID, DATE, SPORTING, ITTIHAD)).fetchone()
if row:
    print('already there', row[0])
elif APPLY:
    cur = c.execute('''insert into matches(tournament_id,stage_id,match_date,venue_id,team_a_id,team_b_id,
        score_a,score_b,status,is_walkover,result_missing,notes) values(?,?,?,?,?,?,?,?,?,0,0,?)''',
        (TID, STAGE, DATE, VENUE, SPORTING, ITTIHAD, 68, 66, 'finished', NOTE))
    c.commit()
    print('added match', cur.lastrowid)
else:
    print('would add')
