# -*- coding: utf-8 -*-
"""Qena branch U20 boys final (29 Dec 2026): Madinat Qena 55-27 Muslimeen Armant, plus the podium.

Source: the owner via Main, 29 Dec 2026 (official result), hall: Qena stadium.
Idempotent. Usage: qena_u20_final_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOURN, STAGE = 141, 337
DATE = '2026-12-29'
A, B, SA, SB = 667, 385, 55, 27      # م ش مدينة قنا × مسلمين ارمنت
VENUE = 198                          # ملعب استاد قنا
NOTE = 'نهائي بطولة منطقة قنا ناشئين ٢٠ سنة — استاد قنا — نتيجة رسمية أرسلها المالك ٢٩ ديسمبر ٢٠٢٦'
PODIUM = [(1, 667, 'م ش مدينة قنا'), (2, 385, 'مسلمين ارمنت'), (3, 394, 'الألومنيوم')]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
row = c.execute('select id from matches where match_date=? and team_a_id=? and team_b_id=?', (DATE, A, B)).fetchone()
if row:
    print('EXISTS', row['id'])
else:
    print('ADD', DATE, A, B, SA, SB)
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,match_date,venue_id,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes,sheet_verified)
                     values(?,?,?,?,?,?,?,?,'finished',0,0,1,?,1)""", (TOURN, STAGE, DATE, VENUE, A, B, SA, SB, NOTE))
for rank, tid, name in PODIUM:
    ex = c.execute('select 1 from podium where tournament_id=? and rank=?', (TOURN, rank)).fetchone()
    if ex:
        print('podium rank', rank, 'exists')
        continue
    print('PODIUM', rank, name)
    if APPLY:
        c.execute('insert into podium(tournament_id,stage_id,rank,team_id,team_name,note) values(?,?,?,?,?,?)',
                  (TOURN, STAGE, rank, tid, name, 'نهائيات منطقة قنا ناشئين ٢٠ سنة ٢٠٢٦/٢٠٢٧'))
if APPLY:
    c.commit()
