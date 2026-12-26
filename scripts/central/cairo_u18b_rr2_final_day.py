# -*- coding: utf-8 -*-
"""اليوم الأخير من الدورة المجمعة الثانية — منطقة القاهرة ناشئين تحت ١٨ سنة (٢٦/١٢/٢٠٢٦).

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): «الزهور × المصرية للاتصالات ١:٠٠ م» و«الأهلي × الجزيرة
٣:٠٠ م — صالة ٤ استاد القاهرة»، و«تحديد البطل بين الأهلي والجزيرة». الماتشين بيتسجلوا
«لم تُلعب» من غير أي نتيجة، ومفيش أي إعلان بطل أو بادج.

Usage: cairo_u18b_rr2_final_day.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 9, 314
DATE = '2026-12-26'
NOTE = ('كلمة المالك عبر Main ٢٦ ديسمبر ٢٠٢٦ — اليوم الأخير من الدورة المجمعة الثانية. '
        'مفيش إعلان بطل قبل نتيجته.')
GAMES = [('13:00', 'الزهور', 'المصرية للاتصالات', None),
         ('15:00', 'الاهلي', 'الجزيرة', 162)]   # 162 = صالة 4 باستاد القاهرة الدولي

con = sqlite3.connect(DB)
c = con.cursor()
for time, na, nb, vid in GAMES:
    a = c.execute('SELECT id FROM teams WHERE name_ar=?', (na,)).fetchone()
    b = c.execute('SELECT id FROM teams WHERE name_ar=?', (nb,)).fetchone()
    if not a or not b:
        print('MISSING TEAM', na, nb); continue
    row = c.execute('SELECT id FROM matches WHERE tournament_id=? AND match_date=? AND team_a_id=? AND team_b_id=?',
                    (TOUR, DATE, a[0], b[0])).fetchone()
    if row:
        print('exists', row[0], na, 'x', nb); continue
    print('add', DATE, time, na, 'x', nb, 'venue', vid)
    if APPLY:
        c.execute("INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,"
                  "team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,round_no,match_no,notes) "
                  "VALUES(?,?,NULL,?,?,NULL,?,?,?,NULL,NULL,'scheduled',0,0,NULL,NULL,?)",
                  (TOUR, STAGE, DATE, time, vid, a[0], b[0], NOTE))
if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry)'))
