# -*- coding: utf-8 -*-
"""Giza zone U14 finals, Sunday 13/12/2026 — four results read from the Giza Basketball Zone
posters (boys final: نيو جيزة 64-53 6 أكتوبر, صيد الدقي (أ) 71-57 الزمالك at صالة حسن مصطفى الفرعية;
girls final: وادي دجلة 2 62-34 صيد الدقي (أ), نيو جيزة (أ) 63-58 الزمالك at صالة جامعة مصر).
Right-hand team on the poster is team_a. Idempotent (stage+date+teams).
Usage: add_giza_u14_finals_2026_12_13.py [--dry]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
DATE = '2026-12-13'
# (tournament, stage, team_a, team_b, score_a, score_b, venue)
M = [
    (22, 234, 210, 207, 64, 53, 172),   # boys final: نيو جيزة × 6 أكتوبر
    (22, 234, 208, 209, 71, 57, 172),   # boys final: صيد الدقي (أ) × الزمالك
    (26, 271, 219, 208, 62, 34, 176),   # girls final: وادي دجلة 2 × صيد الدقي (أ)
    (26, 271, 238, 209, 63, 58, 176),   # girls final: نيو جيزة (أ) × الزمالك
]
dry = '--dry' in sys.argv
c = sqlite3.connect(DB)
ids, new = [], 0
for tid, sid, a, b, sa, sb, vid in M:
    row = c.execute("""select id from matches where tournament_id=? and stage_id=? and match_date=?
        and team_a_id=? and team_b_id=?""", (tid, sid, DATE, a, b)).fetchone()
    if row:
        ids.append(row[0]); continue
    if dry:
        ids.append('new'); new += 1; continue
    cur = c.execute("""insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,
        team_b_id,score_a,score_b,status) values(?,?,?,?,?,?,?,?,?,'finished')""",
        (tid, sid, DATE, None, vid, a, b, sa, sb))
    ids.append(cur.lastrowid); new += 1
if not dry:
    c.commit()
print('new', new, '| ids', ids)
