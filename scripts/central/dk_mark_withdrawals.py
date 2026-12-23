#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mark the Dakahlia/Damietta duplicate fixture rows as withdrawals — never delete, never invent a score.

Owner decision (via Main, 23 Dec 2026): «لأنها انسحابات» — rows 5748-5769 stay in the DB and carry the
withdrawal state instead of sitting as empty scheduled fixtures. No 20-0 is written: the side that
withdrew is not recorded in the source, so the score stays empty.

Idempotent. Usage: dk_mark_withdrawals.py [--db PATH] [--apply]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]

IDS = list(range(5748, 5770))
NOTE = 'انسحاب — قرار المستخدم ٢٣ ديسمبر ٢٠٢٦ (بدون نتيجة مسجلة)'

db = sqlite3.connect(DB)
rows = db.execute('select id, status, score_a, score_b, notes from matches where id between 5748 and 5769').fetchall()
todo = [r for r in rows if r[2] is None and r[3] is None and (r[1] != 'cancelled' or (r[4] or '') != NOTE)]
skipped = [r for r in rows if r[2] is not None or r[3] is not None]
if APPLY:
    for r in todo:
        db.execute("update matches set status='cancelled', notes=? where id=? and score_a is null and score_b is null", (NOTE, r[0]))
    db.commit()
print('rows %d | marked %d | skipped (has a score) %d | apply %s' % (len(rows), len(todo), len(skipped), APPLY))
for r in skipped:
    print('  SKIP id=%s score=%s-%s' % (r[0], r[2], r[3]))
