# -*- coding: utf-8 -*-
"""Owner via Main (31 Dec 2026): the Cairo U16 girls finals stage (st-328) plays at نادي مصر للبترول.
Its six matches carried «ستاد القاهرة الدولي» (a football stadium) — wrong for a basketball match.
Sets venue 16 (مصر للبترول) on every match of that stage. Idempotent.
Usage: cairo_u16g_stage328_venue_2026_12_31.py [--apply]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
STAGE, VENUE = 328, 16
c = sqlite3.connect(DB)
rows = c.execute("select id,venue_id from matches where stage_id=?", (STAGE,)).fetchall()
print('matches:', rows)
if APPLY:
    c.execute("update matches set venue_id=? where stage_id=?", (VENUE, STAGE))
    c.commit()
    print('venue set to', VENUE, 'on', len(rows), 'matches')
print('applied' if APPLY else 'dry run')
