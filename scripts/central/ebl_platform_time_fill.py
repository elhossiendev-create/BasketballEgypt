# -*- coding: utf-8 -*-
"""Fill a Super League tip-off time the federation platform states, over a placeholder in the DB.

The watch on the federation platform (Genius Sports competition 50668) reads the schedule live.
28 Dec 2026: every match of that day is printed 6:00 PM, including بتروجيت × القناة (m-5251) which
the DB carried as 16:00 with a note saying the time was never announced. The platform is the
official source, so the stated time replaces the placeholder; the source note keeps both facts.

Keyed by (match id, date, the two teams) so a re-run is a no-op.

Usage: ebl_platform_time_fill.py [ROOT]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MATCH = 5251
DATE = '2026-12-28'
TIME = '18:00'
NOTE = ('الوقت من جدول منصة الاتحاد الرسمية (Genius Sports، 50668 «Allianz Super League 26») '
        '— اتقرأ لايف ٢٨ ديسمبر ٢٠٢٦: ٦:٠٠ م. (قبل كده كان ٤:٠٠ م placeholder والملاحظة كانت بتقول الوقت لم يُعلن.)')

db = sqlite3.connect(DB)
row = db.execute('select id,match_date,match_time,team_a_id,team_b_id,notes from matches where id=?', (MATCH,)).fetchone()
if not row:
    sys.exit('match %d missing' % MATCH)
mid, d, tm, a, b, notes = row
if d != DATE:
    sys.exit('match %d is on %s, expected %s' % (mid, d, DATE))
names = db.execute('select name_ar from teams where id in (?,?) order by id', (a, b)).fetchall()
if tm == TIME and NOTE in (notes or ''):
    print('already filled')
else:
    db.execute('update matches set match_time=?, notes=? where id=?', (TIME, NOTE, mid))
    db.commit()
    print('m-%d %s -> %s (%s × %s)' % (mid, tm, TIME, names[0][0], names[1][0]))
