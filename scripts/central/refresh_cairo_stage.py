# -*- coding: utf-8 -*-
"""Rebuild one stage block inside one Cairo competition page from the DB (no other page touched).
Usage: refresh_cairo_stage.py ROOT p/c-u16-girls.html 228
"""
import sys
sys.path.insert(0, '/tmp/central')
import cairo_comp_lib as L

ROOT, rel, sid = sys.argv[1], sys.argv[2], int(sys.argv[3])
p = ROOT + '/' + rel
page = open(p, encoding='utf8').read()
c = L.conn()
block, n, why = L.build_block(c, page, sid)
if not block:
    print('no block:', why); sys.exit(1)
new, how = L.apply_block(page, sid, block)
if new == page:
    print('unchanged', how, n)
else:
    open(p, 'w', encoding='utf8').write(new)
    print('rebuilt', how, 'stage', sid, 'matches', n)
