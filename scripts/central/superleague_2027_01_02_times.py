# -*- coding: utf-8 -*-
"""سوبر ليج (دوري أليانز، t132) — ميعاد وصالة ماتشات ٢ يناير من منصة الاتحاد الرسمية.

المنصة (Genius، ٢ يناير ٢٠٢٧ ٣:٢٣ م) بتقول:
  • القناة × الصيد — 5:00 م، صالة القناة  (كان عندنا 6:00 م)
  • سبورتنج × الاتحاد السكندري — 6:00 م، صالة سبورتنج
  • طلائع الجيش × بتروجيت — 6:00 م، صالة طلائع الجيش
  • الزهور × سموحة — 6:00 م، صالة الزهور
idempotent: بيكتب القيم بس لو مختلفة.
Usage: superleague_2027_01_02_times.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
UPDATES = [(5255, '17:00', 119), (5253, None, 159), (5254, None, 1), (5256, None, 24)]

c = sqlite3.connect(DB)
changed = 0
for mid, t, v in UPDATES:
    row = c.execute('select match_time, venue_id from matches where id=?', (mid,)).fetchone()
    if not row:
        print('missing', mid); continue
    new_t = t if t else row[0]
    if (row[0], row[1]) != (new_t, v):
        if APPLY:
            c.execute('update matches set match_time=?, venue_id=? where id=?', (new_t, v, mid))
        changed += 1
        print('%s: time %s -> %s | venue %s -> %s%s' % (mid, row[0], new_t, row[1], v, '' if APPLY else ' [dry]'))
if APPLY:
    c.commit()
print('superleague 2 Jan: %d row(s) changed' % changed)
