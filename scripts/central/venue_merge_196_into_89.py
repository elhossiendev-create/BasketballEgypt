# -*- coding: utf-8 -*-
"""Merge the venue «ملعب زايد بونداك» (id 196) into «زايد يونايتد» (id 89).

Owner's word, 28 Dec 2026: «ملعب زايد بونداك» = ملعب «زايد يونايتد» — same place, the official Giza
sheet just spells the club differently. So: every match on 196 moves to 89, the old spelling stays
as a venue alias (a later sheet that prints it resolves to 89), the venue row is removed, and the
old page p/v-196.html becomes a redirect stub to p/v-89.html so the URLs already published keep
working (owner rule: never leave a dead link, never break an existing link).

Idempotent: does nothing once 196 is gone and the alias exists.

Usage: venue_merge_196_into_89.py [ROOT]
"""
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
OLD, NEW = 196, 89
OLD_NAME, NEW_NAME = 'ملعب زايد بونداك', 'زايد يونايتد'

db = sqlite3.connect(DB)
old = db.execute('select name_ar from venues where id=?', (OLD,)).fetchone()
new = db.execute('select name_ar from venues where id=?', (NEW,)).fetchone()
if not new:
    sys.exit('venue %d missing' % NEW)

moved = 0
if old:
    moved = db.execute('select count(*) from matches where venue_id=?', (OLD,)).fetchone()[0]
    db.execute('update matches set venue_id=? where venue_id=?', (NEW, OLD))
    db.execute('update venue_alias set venue_id=? where venue_id=?', (NEW, OLD))
    if not db.execute('select 1 from venue_merges where old_id=? and new_id=?', (OLD, NEW)).fetchone():
        db.execute('insert into venue_merges(old_id,new_id,old_name,new_name,matches_moved,source,applied_at) '
                   "values(?,?,?,?,?,?,datetime('now'))", (OLD, NEW, old[0], new[0], moved, 'كلمة المالك ٢٨/١٢'))
    db.execute('delete from venues where id=?', (OLD,))
    print('merged %d -> %d, %d matches moved' % (OLD, NEW, moved))
else:
    print('venue %d already merged' % OLD)

if not db.execute('select 1 from venue_alias where alias=? and venue_id=?', (OLD_NAME, NEW)).fetchone():
    db.execute('insert into venue_alias(alias,venue_id,source) values(?,?,?)', (OLD_NAME, NEW, 'كلمة المالك ٢٨/١٢'))
db.commit()

PAGE = db.execute("select min(place_id) from venue_alias where venue_id=? and place_id is not null", (NEW,)).fetchone()[0] or NEW
if not os.path.exists(os.path.join(ROOT, 'p/v-%d.html' % PAGE)):
    PAGE = NEW
STUB = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=v-%d.html">'
        '<link rel="canonical" href="https://egybasketball.com/p/v-%d.html">'
        '<title>%s</title></head><body>'
        '<p>الصفحة اتغيرت: <a href="v-%d.html">%s</a></p></body></html>'
        % (PAGE, PAGE, NEW_NAME, PAGE, NEW_NAME))
for rel in ('p/v-%d.html' % OLD, 'en/p/en-v-%d.html' % OLD):
    path = os.path.join(ROOT, rel)
    if os.path.exists(path):
        body = STUB
        if rel.startswith('en/'):
            body = ('<!doctype html><html lang="en" dir="ltr"><head><meta charset="utf-8">'
                    '<meta http-equiv="refresh" content="0;url=../p/v-%d.html">'
                    '<link rel="canonical" href="https://egybasketball.com/p/v-%d.html">'
                    '<title>Zayed United</title></head><body>'
                    '<p>This page moved: <a href="../p/v-%d.html">Zayed United</a></p></body></html>'
                    % (PAGE, PAGE, PAGE))
        io.open(path, 'w', encoding='utf8').write(body)
        print('stub', rel)
sp = os.path.join(ROOT, 'sitemap-pages.xml')
if os.path.exists(sp):
    x = io.open(sp, encoding='utf8').read()
    y = re.sub(r'\s*<url>\s*<loc>[^<]*v-%d\.html</loc>.*?</url>' % OLD, '', x, flags=re.S)
    if y != x:
        io.open(sp, 'w', encoding='utf8').write(y)
        print('sitemap: dropped v-%d' % OLD)
print('done')
