# -*- coding: utf-8 -*-
"""Egypt Cup women, round of 16 — Smouha 69-77 National Bank of Egypt, Sunday 27 Dec 2026.

Source: the official EBF result poster the owner sent (via Main, 27 Dec 2026 23:13):
  «نتيجة مباراة اليوم — كأس مصر سيدات - دور الـ١٦ — الأحد ٢٧ ديسمبر»
  سموحة × البنك الأهلي, score printed 77-69.
  Layout: Smouha's logo on the right, National Bank of Egypt on the left, so the
  right-hand team takes the right-hand number: Smouha 69, National Bank 77.
  (Main's reading of the same poster: «البنك الأهلي ٧٧ – ٦٩ سموحة».)

The poster carries no hall and no tip-off time, so neither is written.

Match 5879 is stored as team_a = سموحة, team_b = البنك الأهلي.
Idempotent. Usage: egypt_cup_women_r16_result_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MID = 5879
SMOUHA, NBE = 497, 492
SA, SB = 69, 77
NOTE = ('النتيجة: بوستر النتيجة الرسمي للاتحاد المصري لكرة السلة (كأس مصر سيدات — دور الـ١٦، '
        'الأحد ٢٧ ديسمبر ٢٠٢٦) — سموحة ٦٩ – ٧٧ البنك الأهلي. البوستر مافيهوش صالة ولا ميعاد، فمتكتبوش.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id, team_b_id, notes from matches where id=?', (MID,)).fetchone()
    assert row, 'match %d not found' % MID
    a, b, notes = row
    assert (a, b) == (SMOUHA, NBE), (a, b)
    new_notes = notes or ''
    if 'بوستر النتيجة الرسمي للاتحاد المصري' not in new_notes:
        new_notes = (new_notes + ' | ' if new_notes else '') + NOTE
    c.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1, "
              "result_missing=0, notes=? where id=?", (SA, SB, new_notes, MID))
    c.commit()
    print('egypt cup women 5879: Smouha %d-%d National Bank of Egypt recorded' % (SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
