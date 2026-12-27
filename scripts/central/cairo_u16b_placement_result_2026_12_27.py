# -*- coding: utf-8 -*-
"""Cairo region U16 boys finals — Petrojet 62-64 Gezira, Sunday 27 Dec 2026, 4:00 PM.

Source: the official Cairo-region result poster the owner sent (via Main, 28 Dec 2026 00:12):
  «نهائيات منطقة القاهرة لكرة السلة — الموسم الرياضي 2026-2027 — انتهاء المباراة»
  «مرحلة تحت 16 سنة ناشئين» — الجزيرة 64 × بتروجيت 62.
  Layout: Gezira's logo on the left with 64, Petrojet on the right with 62, so the
  right-hand team takes the right-hand number: Petrojet 62, Gezira 64.

Match 5876 is stored as team_a = بتروجيت (أ), team_b = الجزيرة (أ), dated 2026-12-27 16:00
in stage 318 (تحديد المراكز من الأول إلى الرابع). The poster carries no hall, so none is written.
Idempotent. Usage: cairo_u16b_placement_result_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MID = 5876
PETROJET, GEZIRA = 106, 102
SA, SB = 62, 64
NOTE = ('النتيجة: بوستر نتيجة رسمي لمنطقة القاهرة (نهائيات منطقة القاهرة ٢٦/٢٧ — تحت ١٦ سنة ناشئين) — '
        'بتروجيت ٦٢ – ٦٤ الجزيرة. البوستر مافيهوش صالة ولا ميعاد إضافي.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id, team_b_id, notes from matches where id=?', (MID,)).fetchone()
    assert row, 'match %d not found' % MID
    a, b, notes = row
    assert (a, b) == (PETROJET, GEZIRA), (a, b)
    new_notes = notes or ''
    if 'بوستر نتيجة رسمي لمنطقة القاهرة' not in new_notes:
        new_notes = (new_notes + ' | ' if new_notes else '') + NOTE
    c.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1, "
              "result_missing=0, notes=? where id=?", (SA, SB, new_notes, MID))
    c.commit()
    print('cairo u16 boys 5876: Petrojet %d-%d Gezira recorded' % (SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
