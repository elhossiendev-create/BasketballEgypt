# -*- coding: utf-8 -*-
"""Cairo region U18 girls, 5-8 round-robin (stage 315, group 309) — Shams 57-52 Zohour, 27 Dec 2026.

Source: the official Cairo-region result poster the owner sent (via Main, 28 Dec 2026):
  «نهائيات منطقة القاهرة لكرة السلة — الموسم الرياضي 2026-2027 — انتهاء المباراة»
  «مرحلة تحت 18 سنة ناشئات» — الشمس 57 × الزهور 52 (Shams on the right with 57, Zohour on the left with 52).
  Owner confirmed: this is the last match of the second round-robin for positions 5-8, played 27 Dec 2026.

Stage 315 «الدورة المجمعة الثانية» already carries group 309 «الترتيب من الخامس إلى الثامن» for
tournament 11; the group already holds five matches among مدينة نصر (3), مصر للتأمين (5),
الشمس (16) and الزهور (26), so this game completes the round-robin. No new stage is created.
Idempotent: keyed by group + date + the two teams.
Usage: cairo_u18g_58_shams_zohour_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE, GROUP = 11, 315, 309
DATE = '2026-12-27'
SHAMS, ZOHOUR = 16, 26
SA, SB = 57, 52
NOTE = ('النتيجة: بوستر نتيجة رسمي لمنطقة القاهرة (نهائيات منطقة القاهرة ٢٦/٢٧ — تحت ١٨ سنة ناشئات) '
        'الشمس ٥٧ – ٥٢ الزهور، والتاريخ ٢٧ ديسمبر ٢٠٢٦ أكده المالك (آخر مباراة في الدورة المجمعة الثانية '
        'لتحديد المراكز من الخامس إلى الثامن).')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select id from matches where stage_id=? and match_date=? and '
                    '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                    (STAGE, DATE, SHAMS, ZOHOUR, ZOHOUR, SHAMS)).fetchone()
    if row:
        mid = row[0]
        c.execute("update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=?, status='finished', "
                  "sheet_verified=1, result_missing=0, group_id=? where id=?",
                  (SHAMS, ZOHOUR, SA, SB, GROUP, mid))
        state = 'updated'
    else:
        cur = c.execute('insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,'
                        'score_a,score_b,status,sheet_verified) values(?,?,?,?,?,?,?,?,?,1)',
                        (TOUR, STAGE, GROUP, DATE, SHAMS, ZOHOUR, SA, SB, 'finished'))
        mid = cur.lastrowid
        state = 'inserted'
    old = c.execute('select notes from matches where id=?', (mid,)).fetchone()[0] or ''
    if 'بوستر نتيجة رسمي لمنطقة القاهرة' not in old:
        c.execute('update matches set notes=? where id=?', ((old + ' | ' if old else '') + NOTE, mid))
    c.commit()
    print('cairo u18 girls 5-8 %d %s: Shams %d-%d Zohour (group %d)' % (mid, state, SA, SB, GROUP))
    return 0


if __name__ == '__main__':
    sys.exit(main())
