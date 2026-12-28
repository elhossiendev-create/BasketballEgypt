# -*- coding: utf-8 -*-
"""Cairo region U16 boys — «نهائي دوري النخبة»: م.ش الجزيرة 47-44 هليوبوليس الشروق, Mon 28 Dec 2026.

Source: the official Cairo-region result poster the owner sent (via Main, 28 Dec 2026 21:00):
  «نهائيات منطقة القاهرة لكرة السلة — الموسم الرياضي 2026-2027 — انتهاء المباراة»
  «دوري النخبة المجمعة تحت ١٦ سنة ناشئين» — م.ش الجزيرة 47 × هليوبوليس الشروق 44.
  Layout: Heliopolis (HSC) on the left with 44, Gezira (GYC) on the right with 47, so the
  right-hand team takes the right-hand number: Gezira 47, Heliopolis 44.

The pairing already exists as match 5895 (team_a = مركز شباب الجزيرة 29, team_b = هليوبوليس الشروق 58,
dated 2026-12-28) in stage 333 «نهائي دوري النخبة» of tournament 5 (منطقة القاهرة ناشئين تحت 16 سنة).
The poster carries no hall and no tip-off time, so neither is written.
Idempotent. Usage: cairo_u16b_elite_final_5895_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MID = 5895
GEZIRA, HELIOPOLIS = 29, 58
SA, SB = 47, 44
NOTE = ('النتيجة: بوستر نتيجة رسمي لمنطقة القاهرة (٢٨/١٢ — دوري النخبة المجمعة تحت ١٦ سنة ناشئين) — '
        'م.ش الجزيرة ٤٧ – ٤٤ هليوبوليس الشروق. البوستر مافيهوش صالة ولا ميعاد.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id, team_b_id, notes from matches where id=?', (MID,)).fetchone()
    assert row, 'match %d not found' % MID
    a, b, notes = row
    assert (a, b) == (GEZIRA, HELIOPOLIS), (a, b)
    new_notes = notes or ''
    if 'بوستر نتيجة رسمي لمنطقة القاهرة (٢٨/١٢' not in new_notes:
        new_notes = (new_notes + ' | ' if new_notes else '') + NOTE
    c.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1, "
              "result_missing=0, notes=? where id=?", (SA, SB, new_notes, MID))
    c.commit()
    print('cairo u16 boys elite final 5895: Gezira %d-%d Heliopolis recorded' % (SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
