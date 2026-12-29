# -*- coding: utf-8 -*-
"""Owner's decision (29 Dec 2026): a «دور النخبة» stage under Cairo U16 boys (tournament 5) holding
Green Hills 43-42 Wadi Degla El Nakheel, from the official Cairo-finals poster of 29 Dec.

Idempotent: the stage is reused when it already exists, and the fixture is inserted only when no match
between the same two teams on that date is stored. Usage: cairo_u16b_elite_round_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOURN = 5
DATE = '2026-12-29'
A, B = 73, 14          # جرين هيلز (أ) × وادي دجلة النخيل
SA, SB = 43, 42
NOTE = ('نتيجة من بوستر رسمي لنهائيات منطقة القاهرة ٢٩ ديسمبر ٢٠٢٦ (مرحلة تحت ١٦ ناشئين)، أرسله المالك')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
r = c.execute("select id from stages where tournament_id=? and name_ar='دور النخبة'", (TOURN,)).fetchone()
if r:
    sid = r['id']
    print('stage exists', sid)
else:
    print('STAGE + دور النخبة (tournament %d)' % TOURN)
    sid = None
    if APPLY:
        sid = c.execute("""insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type)
                           values(?,'دور النخبة',10,0,'knockout')""", (TOURN,)).lastrowid
if APPLY and not c.execute('select name_en from tournaments where id=?', (TOURN,)).fetchone()['name_en']:
    c.execute("update tournaments set name_en=? where id=?", ('Cairo region — U16 boys', TOURN))
row = c.execute('select id from matches where match_date=? and team_a_id=? and team_b_id=?', (DATE, A, B)).fetchone()
if row:
    print('EXISTS', row['id'])
else:
    print('ADD', DATE, A, B, SA, SB)
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes,sheet_verified)
                     values(?,?,?,?,?,?,?,'finished',0,0,1,?,1)""", (TOURN, sid, DATE, A, B, SA, SB, NOTE))
if APPLY:
    c.commit()
    print('stage', sid)
