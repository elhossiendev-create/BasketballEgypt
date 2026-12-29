# -*- coding: utf-8 -*-
"""Cairo region finals, Tuesday 29 Dec 2026 — the matches the owner's four «مباريات اليوم» posters add.

Sources (official Cairo-region posters, sent by the owner via Main, 29 Dec 2026):
  1) U20 boys, صالة (٣) استاد القاهرة — 14:00 بتروجيت × طلائع الجيش (5–8), 16:00 الزهور × الشمس (5–8),
     18:00 الجزيرة × المصرية للاتصالات (1–4), 20:00 الأهلي × مصر للتأمين (1–4).
  4) U16 boys, صالة نادي مصر للبترول — 14:00 الزهور × بتروجيت (1–4), 16:00 الأهلي × الجزيرة (1–4).
  3) U16 girls elite, صالة جامعة العاصمة — 14:00 وادي دجلة النخيل × جرين هيلز (a time correction on an
     existing fixture: match 5893 was stored at 16:00, the poster says 14:00).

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
HALL3 = 153          # صالة 3 باستاد القاهرة الدولي
PETROL = 16          # مصر للبترول

# (tournament, stage, group, time, team_a, team_b)
NEW = [
    (13, 259, 290, '14:00', 25, 2, HALL3),     # بتروجيت × طلائع الجيش  (5–8)
    (13, 259, 290, '16:00', 26, 16, HALL3),    # الزهور × الشمس         (5–8)
    (13, 259, 289, '18:00', 6, 22, HALL3),     # الجزيرة × المصرية للاتصالات (1–4)
    (13, 259, 289, '20:00', 1, 5, HALL3),      # الأهلي × مصر للتأمين   (1–4)
    (5, 318, 312, '14:00', 107, 106, PETROL),  # الزهور (أ) × بتروجيت (أ) (1–4)
    (5, 318, 312, '16:00', 101, 102, PETROL),  # الأهلي (أ) × الجزيرة (أ) (1–4)
]
# time corrections on fixtures that already exist
FIX_TIME = {5893: ('14:00', 194)}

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
