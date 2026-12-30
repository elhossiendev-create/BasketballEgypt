# -*- coding: utf-8 -*-
"""Two U16 girls elite matches carried their scores with status='scheduled' (28 Dec games 5889, 5892),
so the site showed them as still to come. A score present means the match is finished. Idempotent.
Usage: elite_u16_status_fix_2026_12_30.py [--apply]"""
import sqlite3, sys
DB='/tmp/central/multi_v3.db'; APPLY='--apply' in sys.argv
c=sqlite3.connect(DB)
for mid in (5889,5892):
    r=c.execute("select id,status,score_a,score_b from matches where id=?",(mid,)).fetchone()
    if not r: print('missing',mid); continue
    if r[1]=='finished': print('already finished',mid); continue
    print('FIX %d %s -> finished (%s-%s)'%(mid,r[1],r[2],r[3]))
    if APPLY: c.execute("update matches set status='finished',result_missing=0 where id=?",(mid,))
if APPLY: c.commit(); print('done')
