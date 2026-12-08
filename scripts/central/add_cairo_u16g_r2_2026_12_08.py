# -*- coding: utf-8 -*-
"""Cairo region U16 girls, stage الدور الثاني (228): add the 8 fixtures of Tuesday 08/12/2026
read from the two official Cairo zone posters. Idempotent (keyed on stage+date+teams).
Usage: add_cairo_u16g_r2_2026_12_08.py [--dry]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TID, SID, DATE = 7, 228, '2026-12-08'
# (group_id, time, team_a_id, team_b_id, venue_id)   team_a = right-hand team on the poster
M = [
    (273, '18:00', 17, 133, 16),   # المجموعة ج: مصر للبترول × م.ش.التجمع الاول (أ)
    (273, '19:30', 101, 94, 16),   # المجموعة ج: الاهلي (أ) × السكة الحديد أ
    (274, '18:00', 124, 98, 17),   # المجموعة د: الشمس (ب) × الزهور (ب)
    (274, '19:30', 516, 5, 17),    # المجموعة د: مدينة نصر × مصر للتامين
    (271, '18:00', 140, 96, 13),   # المجموعة أ: النصر (أ) × الجزيرة (ب)
    (271, '19:30', 103, 102, 13),  # المجموعة أ: هليوبوليس (أ) × الجزيرة (أ)
    (272, '18:00', 526, 129, 32),  # المجموعة ب: وادي دجلة × القاهرة الجديدة (أ)
    (272, '19:30', 107, 89, 32),   # المجموعة ب: الزهور (أ) × الشمس (أ)
]

dry = '--dry' in sys.argv
c = sqlite3.connect(DB)
ins = 0
ids = []
for gid, tm, a, b, vid in M:
    row = c.execute("""select id from matches where tournament_id=? and stage_id=? and match_date=?
        and team_a_id=? and team_b_id=?""", (TID, SID, DATE, a, b)).fetchone()
    if row:
        ids.append(row[0]); continue
    if dry:
        ids.append('new'); continue
    cur = c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
        team_a_id,team_b_id,status,round_no) values(?,?,?,?,?,?,?,?,'scheduled',2)""",
        (TID, SID, gid, DATE, tm, vid, a, b))
    ids.append(cur.lastrowid); ins += 1
if not dry:
    c.commit()
print('inserted', ins, '| ids', ids)
