# -*- coding: utf-8 -*-
"""Correct match 5354 (Premier B men, 18 Dec 2026): the row was stored reversed.

Owner via Main, 21 Dec 2026: «السكة الحديد هي اللي كسبت مباراة ١٨ ديسمبر ضد الكهرباء. يعني
النتيجة الصح: الكهرباء ٥٥ – ٨٣ السكة الحديد (الكهرباء صاحبة الأرض)». The row read
السكة الحديد 55 – 83 الكهرباء, i.e. a win for a team the federation table lists 0-12.

The fix swaps the two sides, which moves each score onto the right team (home الكهرباء 55,
away السكة الحديد 83). No number is invented: 55 and 83 are the numbers already stored.

Usage: fix_result_5354.py [--apply]
"""
import sqlite3
import sys

MID = 5354
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
m = db.execute("select team_a_id, team_b_id, score_a, score_b from matches where id=?", (MID,)).fetchone()
if not m:
    sys.exit('match %d not found' % MID)
names = dict(db.execute("select id,name_ar from teams"))
print('before: %s %s - %s %s' % (names[m['team_a_id']], m['score_a'], m['score_b'], names[m['team_b_id']]))
if APPLY:
    db.execute("update matches set team_a_id=?, team_b_id=? where id=?",
               (m['team_b_id'], m['team_a_id'], MID))
    db.commit()
    m2 = db.execute("select team_a_id, team_b_id, score_a, score_b from matches where id=?", (MID,)).fetchone()
    print('after:  %s %s - %s %s' % (names[m2['team_a_id']], m2['score_a'], m2['score_b'], names[m2['team_b_id']]))
else:
    print('dry run — pass --apply')
