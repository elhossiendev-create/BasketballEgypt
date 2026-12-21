# -*- coding: utf-8 -*-
"""Tell the visitor that a stage page is one stage of a bigger competition.

Owner via Main, 21 Dec 2026: a stage page read as if it were the whole competition, so a visitor
looking for results could not tell that the other stages exist. Each stage page gets a block at
the top: the competition name, a link to the competition page («كل المراحل والنتايج»), and one
line counting this stage's matches.

Counts come from the database, so the line never goes stale. Idempotent via markers.

Usage: stage_parent_block.py [ROOT] [stage_id ...]
"""
import html
import io
import os
import re
import sqlite3
import sys

args = [a for a in sys.argv[1:] if not a.isdigit()]
SIDS = [int(a) for a in sys.argv[1:] if a.isdigit()]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
START, END = '<!--STPARENT-->', '<!--/STPARENT-->'
E = lambda s: html.escape(str(s), quote=True)

# stage id -> (competition page, competition name)
PARENT = {
    258: ('c-u18-girls.html', 'بطولة منطقة القاهرة ناشئات تحت 18 سنة 2026/2027'),
}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row

if not SIDS:
    SIDS = sorted(PARENT)

for sid in SIDS:
    if sid not in PARENT:
        print('no parent mapping for stage', sid)
        continue
    page, comp = PARENT[sid]
    p = os.path.join(ROOT, 'p', 'st-%d.html' % sid)
    if not os.path.exists(p):
        print('missing', p)
        continue
    tot = db.execute("select count(*) from matches where stage_id=? and status!='cancelled'", (sid,)).fetchone()[0]
    done = db.execute("select count(*) from matches where stage_id=? and status='finished' and score_a is not null", (sid,)).fetchone()[0]
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    block = (
        START +
        '<div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:0 0 14px">'
        '<a href="%s" style="color:#1B2A41;font-weight:800;text-decoration:none;font-size:17px">'
        '%s — كل المراحل والنتايج ←</a>'
        '<div style="font-size:13px;color:#5A6A80;margin-top:4px">المرحلة دي فيها %d ماتش، %d بنتيجة.</div>'
        '</div>' % (E(page), E(comp), tot, done) +
        END
    )
    m = re.search(r"<h2 class=\"pt\"[^>]*>.*?</h2>", s, re.S) or re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    if not m:
        print('no heading found in', p)
        continue
    s = s[:m.end()] + block + s[m.end():]
    io.open(p, 'w', encoding='utf8').write(s)
    print('st-%d: block added (%d matches, %d with a result)' % (sid, tot, done))
