# -*- coding: utf-8 -*-
"""Arabic spelling for players whose sheet name is Latin.

The FIBA sheets print Latin names only, so the Arabic pages had no Arabic name for those
players (and a transliteration written by hand once never reached the tables). The owner
corrected three spellings through Main on 26 Dec 2026; this script keeps one authoritative
map in data/player-names-ar.json and applies it to the database rows and the Arabic player
page, so every later card or text uses the same spelling.

Usage: player_ar_names.py [ROOT] [--apply]
"""
import html
import io
import json
import os
import re
import sqlite3
import sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
MAP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'player-names-ar.json')

MAP = {k: v for k, v in json.load(open(MAP_PATH, encoding='utf8')).items() if not k.startswith('_')}
con = sqlite3.connect(DB)
c = con.cursor()

for en, ar in MAP.items():
    rows = c.execute('SELECT COUNT(*) FROM box_scores WHERE name_en=? AND name_ar<>?', (en, ar)).fetchone()[0]
    print('%-18s -> %-14s rows to relabel: %d' % (en, ar, rows))
    if APPLY and rows:
        c.execute('UPDATE box_scores SET name_ar=? WHERE name_en=?', (ar, en))
    slug = re.sub(r'[^a-z0-9]+', '-', en.lower()).strip('-')
    page = os.path.join(ROOT, 'p', 'player-%s.html' % slug)
    if not os.path.exists(page):
        print('   page: none (%s)' % os.path.relpath(page, ROOT))
        continue
    src = io.open(page, encoding='utf8').read()
    if ar in src:
        print('   page: already carries the Arabic name')
        continue
    m = re.search(r"(<h1[^>]*>)(.*?)(</h1>)", src, re.S)
    if not m:
        print('   page: no h1, skipped')
        continue
    block = '%s%s <span class="ar-name" style="font-size:.72em;opacity:.85">(%s)</span>%s' % (
        m.group(1), m.group(2), html.escape(ar), m.group(3))
    out = src[:m.start()] + block + src[m.end():]
    # JSON-LD alternateName so search engines bind both spellings to one person
    out = out.replace('"@type": "Person", "name": "%s"' % en,
                      '"@type": "Person", "name": "%s", "alternateName": "%s"' % (en, ar), 1)
    print('   page: %s -> h1 gets «%s»' % (os.path.relpath(page, ROOT), ar))
    if APPLY:
        io.open(page, 'w', encoding='utf8').write(out)

if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry run)'))
