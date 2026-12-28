# -*- coding: utf-8 -*-
"""Alianz Super League (tournament 132) — a final score read live from the federation platform.

Source: the Egyptian Basketball Federation competition page on Genius Sports (competition 50668,
«Allianz Super League 26»), read live 28 Dec 2026 19:31 EET: Gezira Sporting Club 74 – 51 Olympic
Sporting Club, marked «Full Time». Every other match of that round was still «Live» at that moment,
so nothing else is written: an in-progress score is not a result.

Keyed by (match id, date, the two teams, the score) so a re-run is a no-op.

Usage: alianz_result_5205_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MATCH = 5205
DATE = '2026-12-28'
SCORE = (74, 51)
NOTE = ('النتيجة من منصة الاتحاد المصري الرسمية (Genius Sports، مسابقة 50668 «Allianz Super League 26») '
        '— اتقرأت لايف ٢٨ ديسمبر ٢٠٢٦ ٧:٣١ م، والحالة على المنصة «Full Time».')

db = sqlite3.connect(DB)
row = db.execute('select id,match_date,score_a,score_b,status,team_a_id,team_b_id from matches where id=?',
                 (MATCH,)).fetchone()
if not row:
    sys.exit('match %d missing' % MATCH)
mid, d, sa, sb, st, a, b = row
if d != DATE:
    sys.exit('match %d is on %s, expected %s' % (mid, d, DATE))
if (sa, sb) == SCORE and st == 'finished':
    print('already recorded')
else:
    db.execute("update matches set score_a=?, score_b=?, status='finished', notes=? where id=?",
               (SCORE[0], SCORE[1], NOTE, mid))
    db.commit()
    names = db.execute('select name_ar from teams where id in (?,?)', (a, b)).fetchall()
    print('m-%d %s-%s -> %d-%d finished (%s × %s)'
          % (mid, sa, sb, SCORE[0], SCORE[1], names[0][0], names[1][0]))
