# -*- coding: utf-8 -*-
"""Cairo region finals, Tuesday 29 Dec 2026 — the matches the owner's four «مباريات اليوم» posters add.

Sources (official Cairo-region posters, sent by the owner via Main, 29 Dec 2026):
  1) U20 boys only, hall 4 of the Cairo International Stadium sports complex.
The owner corrected the posters on 29 Dec: only the four U20 matches were played that day, the hall is
number 4 (not 3), and the U16 fixtures on the other posters are NOT on 29 Dec — so they were removed
from that date and no time was touched until he sends the right dates.

Idempotent: a fixture already stored on that stage+date for the same two teams is left alone (only its
time/venue are corrected when the poster disagrees). Nothing is invented — a pairing that is not on a
poster is never touched.
Usage: cairo_finals_2026_12_29_posters.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
DATE = '2026-12-29'
HALL4 = 162          # الصالة المغطاة رقم ٤ — مجمع الصالات باستاد القاهرة
PETROL = 16          # مصر للبترول

# (tournament, stage, group, time, team_a, team_b)
NEW = [
    (13, 259, 290, '14:00', 25, 2, HALL4),     # بتروجيت × طلائع الجيش  (5–8)
    (13, 259, 290, '16:00', 26, 16, HALL4),    # الزهور × الشمس         (5–8)
    (13, 259, 289, '18:00', 6, 22, HALL4),     # الجزيرة × المصرية للاتصالات (1–4)
    (13, 259, 289, '20:00', 1, 5, HALL4),      # الأهلي × مصر للتأمين   (1–4)
]
# time corrections on fixtures that already exist
FIX_TIME = {}

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
added = fixed = 0
for tid, sid, gid, tm, a, b, ven in NEW:
    row = c.execute("""select id, match_time, venue_id from matches
                       where stage_id=? and match_date=? and team_a_id=? and team_b_id=?""",
                    (sid, DATE, a, b)).fetchone()
    if row:
        if row['match_time'] != tm or row['venue_id'] != ven:
            print('exists, correcting %d -> %s hall %d' % (row['id'], tm, ven))
            fixed += 1
            if APPLY:
                c.execute("update matches set match_time=?, venue_id=? where id=?", (tm, ven, row['id']))
        continue
    print('ADD %s %s %s × %s (stage %d, group %d, hall %d)' % (DATE, tm, a, b, sid, gid, ven))
    added += 1
    if APPLY:
        c.execute("""insert into matches(match_date, match_time, tournament_id, stage_id, group_id,
                     team_a_id, team_b_id, venue_id, status, is_walkover, result_missing)
                     values (?,?,?,?,?,?,?,?,'scheduled',0,0)""",
                  (DATE, tm, tid, sid, gid, a, b, ven))
for mid, (tm, ven) in FIX_TIME.items():
    row = c.execute("select match_time, venue_id from matches where id=?", (mid,)).fetchone()
    if row and (row['match_time'] != tm or row['venue_id'] != ven):
        print('TIME %d: %s/%s -> %s/%s' % (mid, row['match_time'], row['venue_id'], tm, ven))
        fixed += 1
        if APPLY:
            c.execute("update matches set match_time=?, venue_id=? where id=?", (tm, ven, mid))
if APPLY:
    c.commit()
print('cairo 29/12 posters: %d added, %d corrected%s' % (added, fixed, '' if APPLY else ' (dry run)'))
