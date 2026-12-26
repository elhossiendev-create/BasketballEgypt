# -*- coding: utf-8 -*-
"""كأس مصر سيدات — دور الـ١٦، السبت ٢٦/١٢/٢٠٢٦.

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): بوستر رسمي لصفحة الاتحاد:
  مصر للتأمين × نيو جيزة — ٤:٠٠ م — صالة مركز شباب الجزيرة
  الزمالك × الصيد — ٨:٠٠ م — صالة نادي الزمالك
مفيش نتايج على البوستر (مكتوب LIVE)، فالماتشين بيتسجلوا «لم تُلعب» من غير أي نتيجة.
البطولة «كأس مصر سيدات» مكانتش موجودة في القاعدة، فبتتعمل مرة واحدة (زي كأس مصر رجال 131).
السكربت idempotent.

Usage: egypt_cup_women_r16_2026_12_26.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
NAME = 'كأس مصر سيدات'
STAGE_NAME = 'دور الـ16'
DATE = '2026-12-26'
NOTE = ('بوستر الاتحاد المصري لكرة السلة — كأس مصر سيدات، دور الـ١٦، السبت ٢٦ ديسمبر ٢٠٢٦. '
        'المصدر: البوستر اللي بعته الحسين ٢٦ ديسمبر ٢٠٢٦. مفيش نتيجة معلنة وقت الإدخال.')
GAMES = [('16:00', 495, 498, 26),    # مصر للتأمين × نيو جيزة — صالة مركز شباب الجزيرة
         ('20:00', 505, 490, 177)]   # الزمالك × الصيد — صالة نادي الزمالك

con = sqlite3.connect(DB)
c = con.cursor()
row = c.execute('SELECT id FROM tournaments WHERE name_ar=?', (NAME,)).fetchone()
if row:
    tid = row[0]
    print('tournament exists', tid)
elif APPLY:
    c.execute("INSERT INTO tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,name_en,"
              "starts_on,ends_on,status) VALUES(1,8,15,1,?,NULL,NULL,NULL,'active')", (NAME,))
    tid = c.lastrowid
    print('tournament created', tid)
else:
    tid = None
    print('would create tournament')

if tid:
    st = c.execute('SELECT id FROM stages WHERE tournament_id=? AND name_ar=?', (tid, STAGE_NAME)).fetchone()
    if st:
        stage_id = st[0]
        print('stage exists', stage_id)
    elif APPLY:
        c.execute("INSERT INTO stages(tournament_id,name_ar,ordinal,has_standings,stage_type) "
                  "VALUES(?,?,1,0,'knockout')", (tid, STAGE_NAME))
        stage_id = c.lastrowid
        print('stage created', stage_id)
    else:
        stage_id = None
        print('would create stage')

    for a, b in ((495, 498), (505, 490)):
        for t in (a, b):
            if not c.execute('SELECT 1 FROM tournament_teams WHERE tournament_id=? AND team_id=?', (tid, t)).fetchone():
                if APPLY:
                    c.execute("INSERT INTO tournament_teams(tournament_id,team_id,registered_on,status,note,withdrawn) "
                              "VALUES(?,?,NULL,'participating',NULL,0)", (tid, t))
                print('register team', t)

    for time, a, b, vid in GAMES:
        row = c.execute('SELECT id FROM matches WHERE tournament_id=? AND match_date=? AND team_a_id=? AND team_b_id=?',
                        (tid, DATE, a, b)).fetchone()
        if row:
            print('exists', row[0]); continue
        print('add', DATE, time, a, 'x', b, 'venue', vid)
        if APPLY and stage_id:
            c.execute("INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,"
                      "team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,round_no,match_no,notes) "
                      "VALUES(?,?,NULL,?,?,NULL,?,?,?,NULL,NULL,'scheduled',0,0,NULL,NULL,?)",
                      (tid, stage_id, DATE, time, vid, a, b, NOTE))
if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry)'))
