# -*- coding: utf-8 -*-
"""Alianz Super League round of 28 Dec 2026 — final scores and quarter splits.

Source: the Egyptian Basketball Federation platform (Genius Sports competition 50668) and the FIBA
LiveStats game pages it links to, read live 28 Dec 2026 ~19:54 EET. Every game below is «Final» on
both; the seventh game of the round (بتروجيت × القناة) was still «Live / Per 4» and is NOT written.

Direction: the home side is the first team in the platform row (our team_a), the away side the second.

Idempotent: keyed by (match id, date, the two teams, the score).

Usage: alianz_round_2026_12_28.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
DATE = '2026-12-28'
TOURN = 132
APPLY = '--apply' in sys.argv
NOTE = ('النتيجة والأرباع من منصة الاتحاد المصري الرسمية (Genius Sports، مسابقة 50668) وصفحة '
        'FIBA LiveStats للماتش — اتقرأت لايف ٢٨ ديسمبر ٢٠٢٦ ~٧:٥٤ م، والحالة «Final».')

# (match id, home score, away score, home quarters, away quarters)
GAMES = [
    (5204, 93, 55, (27, 27, 14, 25), (16, 7, 16, 16)),   # الأهلي × ألعاب دمنهور
    (5184, 77, 66, (18, 24, 22, 13), (17, 19, 7, 23)),   # الزمالك × أصحاب الجياد
    (5206, 88, 70, (19, 26, 20, 23), (19, 16, 17, 18)),  # المصرية للاتصالات × هليوبوليس
    (5205, 74, 51, (19, 24, 16, 15), (11, 17, 9, 14)),   # الجزيرة × الأوليمبي
    (5250, 113, 93, (31, 24, 25, 33), (24, 21, 23, 25)), # الاتحاد السكندري × طلائع الجيش
    (5252, 78, 72, (19, 22, 19, 18), (16, 18, 19, 19)),  # سموحة × الصيد
    (5251, 91, 96, (25, 29, 22, 15), (21, 25, 26, 24)),  # بتروجيت × القناة — «Game end»
]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
for mid, sa, sb, qa, qb in GAMES:
    m = db.execute('select id,match_date,team_a_id,team_b_id,score_a,score_b,status from matches where id=?',
                   (mid,)).fetchone()
    if not m:
        print('m-%d missing' % mid)
        continue
    if m['match_date'] != DATE:
        print('m-%d is on %s — skipped' % (mid, m['match_date']))
        continue
    if sum(qa) != sa or sum(qb) != sb:
        print('m-%d quarters do not add up to the final score — skipped' % mid)
        continue
    print('m-%d %s %d-%d (was %s-%s %s) | Q %s / %s'
          % (mid, DATE, sa, sb, m['score_a'], m['score_b'], m['status'], qa, qb))
    if not APPLY:
        continue
    db.execute("update matches set score_a=?, score_b=?, status='finished', notes=? where id=?",
               (sa, sb, NOTE, mid))
    for tid, q in ((m['team_a_id'], qa), (m['team_b_id'], qb)):
        row = db.execute('select 1 from box_team_stats where match_id=? and team_id=?', (mid, tid)).fetchone()
        if row:
            db.execute('update box_team_stats set q1=?,q2=?,q3=?,q4=? where match_id=? and team_id=?',
                       (q[0], q[1], q[2], q[3], mid, tid))
        else:
            db.execute('insert into box_team_stats(match_id,team_id,q1,q2,q3,q4) values(?,?,?,?,?,?)',
                       (mid, tid, q[0], q[1], q[2], q[3]))
if APPLY:
    db.commit()
    print('applied')
else:
    print('dry-run (pass --apply to write)')
