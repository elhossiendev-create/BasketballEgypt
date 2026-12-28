# -*- coding: utf-8 -*-
"""Murtabit women's senior final, second leg — الأهلي 70-68 سبورتنج, Mon 28 Dec 2026.

Source: the official FIBA LiveStats page for the game the federation platform publishes
(fibalivestats.com/webcast/EBL/2967948/), read at 22:21 Cairo: status PERIOD 4 00:00 (game end),
Ahly 70 - Sporting 68, quarters Ahly 21/20/20/9 and Sporting 21/21/18/8 (both sums equal the
final score, so the sheet is consistent).

Match 5307 is stored as team_a = الأهلي (494), team_b = سبورتنج (493) in tournament 87 stage 280.
First leg: m-5306 Sporting 68-53 Ahly. Nothing here announces a title; the page shows the result only.
Idempotent. Usage: murtabit_women_final_leg2_5307_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MID = 5307
AHLY, SPORTING = 494, 493
SA, SB = 70, 68
QA = (21, 20, 20, 9)
QB = (21, 21, 18, 8)
NOTE = ('النتيجة: صفحة المباراة الرسمية على FIBA LiveStats (٢٨/١٢، صالة حسن مصطفى) — '
        'الأهلي ٧٠ – ٦٨ سبورتنج. الأرباع: ٢١/٢٠/٢٠/٩ للأهلي و٢١/٢١/١٨/٨ لسبورتنج.')


def main():
    assert sum(QA) == SA and sum(QB) == SB, (sum(QA), sum(QB))
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id, team_b_id, notes from matches where id=?', (MID,)).fetchone()
    assert row, 'match %d not found' % MID
    a, b, notes = row
    assert (a, b) == (AHLY, SPORTING), (a, b)
    new_notes = notes or ''
    if 'FIBA LiveStats' not in new_notes:
        new_notes = (new_notes + ' | ' if new_notes else '') + NOTE
    c.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1, "
              "result_missing=0, notes=? where id=?", (SA, SB, new_notes, MID))
    for tid, q in ((AHLY, QA), (SPORTING, QB)):
        c.execute('delete from box_team_stats where match_id=? and team_id=?', (MID, tid))
        c.execute('insert into box_team_stats(match_id,team_id,q1,q2,q3,q4) values (?,?,?,?,?,?)',
                  (MID, tid) + tuple(q))
    c.commit()
    print('murtabit women final leg 2 (5307): Ahly %d-%d Sporting, quarters stored' % (SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
