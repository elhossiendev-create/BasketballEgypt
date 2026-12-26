# -*- coding: utf-8 -*-
"""نهائي دوري السوبر — ١٦ سنة ناشئات، المجموعة الأولى (المراكز ١–٤).

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): بوستر لجنة المسابقات «تعليمات وجداول مسابقة ١٦ سنة ناشئات
٢٠٢٦/٢٠٢٧ — نهائي دوري السوبر، المجموعة الأولى ٨–٠». الفرق: مدينة نصر (أ) · مصر للبترول ·
وادي دجلة المعادي · هليوبوليس (أ). الملعب: ستاد القاهرة الدولي (البوستر مش محدد صالة، فمفيش
venue_id). التواريخ والتوقيت زي البوستر بالحرف، والحالة «لم تُلعب».

ملاحظة: «مدينة نصر (أ)» في القاعدة اسمها «مدينة نصر» (id 516) و«مدينة نصر (ب)» سجل تاني،
فالماتشات بتتحط على 516، ومفيش أي إنشاء فريق جديد.

Usage: cairo_u16g_super_final_group.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR = 7
STAGE_NAME = 'نهائي دوري السوبر — المجموعة الأولى (المراكز ١–٤)'
VENUE_TEXT = 'ستاد القاهرة الدولي'
NOTE = ('بوستر لجنة المسابقات — نهائي دوري السوبر ١٦ سنة ناشئات ٢٠٢٦/٢٠٢٧، المجموعة الأولى ٨–٠. '
        'المصدر: البوستر اللي بعته الحسين ٢٦ ديسمبر ٢٠٢٦.')
MDN, PETROL, DEGLA, HELIO = 516, 17, 21, 103
GAMES = [
    ('2026-12-30', '16:00', MDN, HELIO),
    ('2026-12-30', '18:00', PETROL, DEGLA),
    ('2027-01-01', '16:00', MDN, DEGLA),
    ('2027-01-01', '18:00', HELIO, PETROL),
    ('2027-01-03', '16:00', DEGLA, HELIO),
    ('2027-01-03', '18:00', MDN, PETROL),
]

con = sqlite3.connect(DB)
c = con.cursor()
st = c.execute('SELECT id FROM stages WHERE tournament_id=? AND name_ar=?', (TOUR, STAGE_NAME)).fetchone()
if st:
    stage_id = st[0]
    print('stage exists', stage_id)
elif APPLY:
    ordinal = c.execute('SELECT COALESCE(MAX(ordinal),0)+1 FROM stages WHERE tournament_id=?', (TOUR,)).fetchone()[0]
    c.execute("INSERT INTO stages(tournament_id,name_ar,ordinal,has_standings,stage_type) VALUES(?,?,?,1,'league')",
              (TOUR, STAGE_NAME, ordinal))
    stage_id = c.lastrowid
    print('stage created', stage_id, 'ordinal', ordinal)
else:
    print('would create stage'); stage_id = None

for t in (MDN, PETROL, DEGLA, HELIO):
    if not c.execute('SELECT 1 FROM tournament_teams WHERE tournament_id=? AND team_id=?', (TOUR, t)).fetchone():
        print('team %d missing from tournament_teams -> add' % t)
        if APPLY:
            c.execute("INSERT INTO tournament_teams(tournament_id,team_id,registered_on,status,note,withdrawn) "
                      "VALUES(?,?,NULL,'participating',NULL,0)", (TOUR, t))

for date, time, a, b in GAMES:
    row = c.execute('SELECT id FROM matches WHERE tournament_id=? AND match_date=? AND team_a_id=? AND team_b_id=?',
                    (TOUR, date, a, b)).fetchone()
    if row:
        print('exists', row[0], date, a, b); continue
    print('add', date, time, a, 'x', b)
    if APPLY and stage_id:
        c.execute("INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,"
                  "team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,round_no,match_no,notes) "
                  "VALUES(?,?,NULL,?,?,?,NULL,?,?,NULL,NULL,'scheduled',0,0,NULL,NULL,?)",
                  (TOUR, stage_id, date, time, VENUE_TEXT, a, b, NOTE))
if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry)'))
