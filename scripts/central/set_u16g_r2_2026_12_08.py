# -*- coding: utf-8 -*-
"""Cairo U16 girls stage 228 (الدور الثاني), Tuesday 08/12/2026: the 8 results read from the two
official Cairo zone result posters. Idempotent."""
import sqlite3
DB='/tmp/central/multi_v3.db'
R={4706:(44,49),4708:(42,34),4702:(50,25),4704:(32,23),4707:(53,59),4709:(41,24),4703:(54,18),4705:(64,30)}
c=sqlite3.connect(DB)
for mid,(a,b) in R.items():
    r=c.execute('select team_a_id,team_b_id,stage_id,match_date,status from matches where id=?',(mid,)).fetchone()
    assert r and r[2]==228 and r[3]=='2026-12-08', (mid,r)
    c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?",(a,b,mid))
c.commit()
for mid in sorted(R):
    print(c.execute('select id,score_a,score_b,status from matches where id=?',(mid,)).fetchone())
