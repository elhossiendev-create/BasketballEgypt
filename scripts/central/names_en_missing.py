# -*- coding: utf-8 -*-
"""English competition names the EN twins need.

en_twin_pages.py puts the competition name into the English page's <title>; when names_en has no row
for it the Arabic name leaked into the English title (preflight_audit ar_in_en_title). This keeps the
missing rows, using the spelling the site already uses for the same competition.

Usage: names_en_missing.py [--db PATH]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]

ROWS = [
    ('tournament', 'دوري المرتبط سيدات', 'Murtabit League (Women)'),
    ('tournament', 'كأس مصر سيدات', 'Egypt Cup (Women)'),
]

db = sqlite3.connect(DB)
for kind, ar, en in ROWS:
    hit = db.execute("select name_en from names_en where kind=? and name_ar=?", (kind, ar)).fetchone()
    if hit and (hit[0] or '').strip():
        print('have  %-40s -> %s' % (ar, hit[0]))
        continue
    if hit:
        db.execute("update names_en set name_en=? where kind=? and name_ar=?", (en, kind, ar))
    else:
        db.execute("insert into names_en (kind, name_ar, name_en) values (?,?,?)", (kind, ar, en))
    print('added %-40s -> %s' % (ar, en))
db.commit()
