# -*- coding: utf-8 -*-
"""Gharbia zone official page (via Main, 29 Dec 2026 8 PM): U18 boys final round —
بلدية المحلة 44-59 طنطا.

Recorded in tournament 112 «منطقة الغربية ناشئين تحت 18 سنة», stage 222 «الدور النهائي»,
group 299. The source gives no hall, so venue_id stays empty. Idempotent.

Usage: gharbia_u18_final_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TID, SID, GID = 112, 222, 299
DATE, TIME = '2026-12-29', '20:00'
A, B = 338, 336          # بلدية المحلة , طنطا أ
SA, SB = 44, 59
NOTE = ('صفحة منطقة الغربية الرسمية لكرة السلة (٢٩ ديسمبر ٢٠٢٦، ٨ م): الدور النهائي تحت ١٨ سنة '
        'أولاد — بلدية المحلة ٤٤ – ٥٩ طنطا.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

row = c.execute("""select id,score_a,score_b from matches
                   where match_date=? and team_a_id=? and team_b_id=?""", (DATE, A, B)).fetchone()
if row:
    print('already stored as match %d (%s-%s)' % (row['id'], row['score_a'], row['score_b']))
    if (row['score_a'], row['score_b']) != (SA, SB) and APPLY:
        c.execute('update matches set score_a=?,score_b=?,status=\'finished\' where id=?', (SA, SB, row['id']))
        c.commit()
        print('score corrected to %d-%d' % (SA, SB))
else:
    print('ADD %s %s بلدية المحلة %d-%d طنطا' % (DATE, TIME, SA, SB))
    if APPLY:
        mid = c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                            team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,notes,sheet_verified)
                           values(?,?,?,?,?,NULL,?,?,?,?,'finished',0,0,1,?,0)""",
                        (TID, SID, GID, DATE, TIME, A, B, SA, SB, NOTE)).lastrowid
        c.commit()
        print('new match', mid)

for r in c.execute("""select m.id,m.match_date,m.match_time,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      where m.tournament_id=? order by m.match_date,m.match_time,m.id""", (TID,)):
    print(' ', r['id'], r['match_date'], r['match_time'], r['a'], r['score_a'], '-', r['score_b'], r['b'])
