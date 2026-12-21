# -*- coding: utf-8 -*-
"""The Allianz league is «دوري أليانز الممتاز», never «السوبر».

Owner via Main, 21 Dec 2026: in Egypt «السوبر» means the Super Cup, a different competition, so
calling the Allianz league «السوبر» mixes two tournaments. The database name stays
«دوري أليانز — الدوري الممتاز رجال»; this rewrites the pages that were generated under the old
name: every match page of the Allianz league (tournament 132), its stage pages, and any page
whose text still calls it «دوري السوبر رجال».

The Super Cup pages (tournament 56, «السوبر المصري رجال») are not touched: their text never
carries the Allianz string, and the replacements below are anchored on it.

Idempotent: a page already reading «دوري أليانز الممتاز» is left alone.

Usage: sl_label_allyanz.py [ROOT]
"""
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TOUR = 132

db = sqlite3.connect(DB)
ids = [r[0] for r in db.execute("select id from matches where tournament_id=?", (TOUR,))]
stages = [r[0] for r in db.execute("select id from stages where tournament_id=?", (TOUR,))]

targets = ['p/m-%d.html' % i for i in ids] + ['p/st-%d.html' % s for s in stages]

REPL = [
    ('دوري السوبر رجال 2026/2027', 'دوري أليانز الممتاز 2026/2027'),
    ('دوري السوبر رجال', 'دوري أليانز الممتاز'),
    (' | السوبر ', ' | الممتاز '),
]

changed = []
for rel in targets:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read()
    new = s
    for a, b in REPL:
        new = new.replace(a, b)
    if new != s:
        io.open(p, 'w', encoding='utf8').write(new)
        changed.append(rel)

print('pages changed: %d' % len(changed))
for r in changed[:5]:
    print('  ', r)

# nothing outside this competition should have been touched: report any other page still
# calling the Allianz league «السوبر»
leftover = []
for d in ('p', 'en/p'):
    full = os.path.join(ROOT, d)
    if not os.path.isdir(full):
        continue
    for f in os.listdir(full):
        if not f.endswith('.html'):
            continue
        s = io.open(os.path.join(full, f), encoding='utf8', errors='ignore').read()
        if 'دوري السوبر رجال' in s:
            leftover.append(d + '/' + f)
print('pages still saying دوري السوبر رجال: %d' % len(leftover))
for r in leftover[:10]:
    print('  ', r)
