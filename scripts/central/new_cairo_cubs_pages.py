# -*- coding: utf-8 -*-
"""Create the two missing Cairo cubs schedule pages (U11 boys, U8/U9 festival)
from the shell of an existing Cairo age page, then let matches_strip.py fill the
fixtures block from the DB. Run once; re-running only fixes the per-page fields.
"""
import re, sys

ROOT = '/tmp/gm'
PAGES = [
    # slug, template, tournament name (must match tournaments.name_ar), old title in template
    ('c-u11-boys.html', 'p/c-u10-boys.html', 'مباريات القاهرة تحت 11 (أولاد) - مباريات فقط',
     'مباريات القاهرة تحت 10 (أولاد) - مباريات فقط'),
    ('c-u8-u9.html', 'p/c-u10-girls.html', 'مهرجان تحت 8 و9 سنة أولاد وبنات - منطقة القاهرة',
     'مباريات القاهرة تحت 10 (بنات) - مباريات فقط'),
]
for slug, tpl, newname, oldname in PAGES:
    s = open(ROOT + '/' + tpl, encoding='utf-8').read()
    tpl_slug = tpl.split('/')[-1]
    s = s.replace(oldname, newname)
    s = s.replace(tpl_slug, slug)
    # clear the fixtures block so matches_strip rebuilds it for the right tournament
    s = re.sub(r'<!--MS-->.*?<!--/MS-->', '<!--MS--><!--/MS-->', s, flags=re.S)
    open(ROOT + '/p/' + slug, 'w', encoding='utf-8').write(s)
    print('wrote p/' + slug, len(s), 'bytes')
