# -*- coding: utf-8 -*-
"""Cairo region finals, Tuesday 29 Dec 2026 — every fixture on the owner's four «مباريات اليوم» posters.

Sources (official Cairo-region posters, sent by the owner via Main, 29 Dec 2026; the owner confirmed the
same day that all four posters are for 29 Dec and the poster is the reference):
  1) U20 boys — الصالة المغطاة رقم ٤ — مجمع الصالات باستاد القاهرة:
       14:00 بتروجيت × طلائع الجيش (5–8) · 16:00 الزهور × الشمس (5–8)
       18:00 الجزيرة × المصرية للاتصالات (1–4) · 20:00 الأهلي × مصر للتأمين (1–4)
  2) U16 boys — صالة نادي مصر للبترول: 14:00 الزهور (أ) × بتروجيت (أ) (1–4) · 16:00 الأهلي (أ) × الجزيرة (أ) (1–4)
  3) U16 girls, نهائي دوري النخبة — صالة جامعة العاصمة:
       14:00 وادي دجلة النخيل × جرين هيلز (أ) · 16:00 هليوبوليس الشروق × مدينة نصر (ب)
     (both fixtures already exist in stage 332; the poster fixes their day, time and hall)
  4) U16 boys, نهائي دوري النخبة — صالة جامعة العاصمة:
       18:00 م.ش الجزيرة × طلائع الجيش (ب) · 20:00 هليوبوليس × الزهور (ب)

Idempotent: a fixture already stored on that stage+date for the same two teams is left alone, and only
its time/venue are corrected when the poster disagrees. A pairing that is not on a poster is never touched.
Usage: cairo_finals_2026_12_29_posters.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
DATE = '2026-12-29'
HALL4 = 162          # الصالة المغطاة رقم ٤ — مجمع الصالات باستاد القاهرة
PETROL = 16          # صالة نادي مصر للبترول
CAPITAL = 166        # صالة جامعة العاصمة

# (tournament, stage, group, time, team_a, team_b, venue)
NEW = [
    (13, 259, 290, '14:00', 25, 2, HALL4),     # بتروجيت × طلائع الجيش        (5–8)
    (13, 259, 290, '16:00', 26, 16, HALL4),    # الزهور × الشمس               (5–8)
    (13, 259, 289, '18:00', 6, 22, HALL4),     # الجزيرة × المصرية للاتصالات  (1–4)
    (13, 259, 289, '20:00', 1, 5, HALL4),      # الأهلي × مصر للتأمين         (1–4)
    (5, 318, 312, '14:00', 107, 106, PETROL),  # الزهور (أ) × بتروجيت (أ)     (1–4)
    (5, 318, 312, '16:00', 101, 102, PETROL),  # الأهلي (أ) × الجزيرة (أ)     (1–4)
    (5, 333, None, '18:00', 29, 97, CAPITAL),  # م.ش الجزيرة × طلائع الجيش (ب) — نهائي النخبة
    (5, 333, None, '20:00', 58, 98, CAPITAL),  # هليوبوليس × الزهور (ب)        — نهائي النخبة
]
# fixtures that already exist and only need the poster's day / time / hall
FIX = {
    5890: (DATE, '16:00', CAPITAL),   # هليوبوليس الشروق × مدينة نصر (ب)
    5893: (DATE, '14:00', CAPITAL),   # وادي دجلة النخيل × جرين هيلز (أ)
}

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
    print('ADD %s %s %s × %s (stage %d, group %s, hall %d)' % (DATE, tm, a, b, sid, gid, ven))
    added += 1
    if APPLY:
        c.execute("""insert into matches(match_date, match_time, tournament_id, stage_id, group_id,
                     team_a_id, team_b_id, venue_id, status, is_walkover, result_missing)
                     values (?,?,?,?,?,?,?,?,'scheduled',0,0)""",
                  (DATE, tm, tid, sid, gid, a, b, ven))
for mid, (d, tm, ven) in FIX.items():
    row = c.execute('select match_date, match_time, venue_id from matches where id=?', (mid,)).fetchone()
    if row and (row['match_date'] != d or row['match_time'] != tm or row['venue_id'] != ven):
        print('fix %d: %s %s hall %d -> %s %s hall %d' % (mid, row['match_date'], row['match_time'],
                                                          row['venue_id'], d, tm, ven))
        fixed += 1
        if APPLY:
            c.execute('update matches set match_date=?, match_time=?, venue_id=? where id=?', (d, tm, ven, mid))
if APPLY:
    c.commit()
print('added %d, fixed %d%s' % (added, fixed, '' if APPLY else '  (dry run, pass --apply)'))
