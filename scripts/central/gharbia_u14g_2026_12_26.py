# -*- coding: utf-8 -*-
"""مباراتا الجولة الأخيرة — منطقة الغربية تحت ١٤ سنة بنات، السبت ٢٦/١٢/٢٠٢٦.

المالك عبر Main (٢٦ ديسمبر): «كفر الزيات × ماتريكس (ملعب م.ش. كفر الزيات)، بلدية المحلة × سيتي
كلوب (ملعب بلدية المحلة)، السبت ٢٦/١٢ الساعة ٨:٠٠ م». مفيش نتايج هنا: الماتشين بيتسجلوا موعد
ومكان بس، والنتيجة تتحط لما تيجي من المصدر. السكربت idempotent.

Usage: gharbia_u14g_2026_12_26.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 125, 251
DATE, TIME = '2026-12-26', '20:00'
GAMES = [(606, 337, 167, 'ملعب م.ش. كفر الزيات'),      # كفر الزيات × ماتريكس
         (293, 612, 98, 'ملعب بلدية المحلة')]           # بلدية المحلة × سيتي كلوب طنطا
NOTE = ('بوستر لجنة مسابقة منطقة الغربية — الجولة الأخيرة تحت ١٤ سنة بنات، السبت ٢٦ ديسمبر ٢٠٢٦. '
        'المصدر: منشور منطقة الغربية اللي بعته الحسين.')

con = sqlite3.connect(DB)
c = con.cursor()
for a, b, vid, court in GAMES:
    row = c.execute('SELECT id FROM matches WHERE tournament_id=? AND match_date=? AND team_a_id=? AND team_b_id=?',
                    (TOUR, DATE, a, b)).fetchone()
    if row:
        print('exists', row[0])
        continue
    if APPLY:
        c.execute('INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,'
                  'team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,round_no,match_no,notes) '
                  "VALUES(?,?,NULL,?,?,?,?,?,?,NULL,NULL,'scheduled',0,0,NULL,NULL,?)",
                  (TOUR, STAGE, DATE, TIME, court, vid, a, b, NOTE))
        print('added', c.lastrowid, a, 'x', b)
    else:
        print('would add', a, 'x', b, '|', court)
if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry)'))
