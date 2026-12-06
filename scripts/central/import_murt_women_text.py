# -*- coding: utf-8 -*-
"""Women's round-of-8 results with explicit text sources: alahlyegypt.com 24/10 (Ahly 62-57 Jazira), filgoal.com/articles/540681 (31/10 Ahly 71-68 Smouha), filgoal.com/articles/541900 (17/11 Ahly 75-41 Misr, Sporting 102-50 Sayd). Idempotent, orientation-safe."""
import sqlite3,os
n=sqlite3.connect(os.path.dirname(os.path.abspath(__file__))+'/multi_v3.db')
def tid(name): return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label='سيدات'",('r8:'+name,)).fetchone()[0]
R=[('2026-10-24','الأهلي',62,'الجزيرة',57),('2026-10-31','الأهلي',71,'سموحة',68),('2026-11-17','الأهلي',75,'مصر للتأمين',41),('2026-11-17','سبورتنج',102,'الصيد',50)]
k=0
for d,w,ws,l,ls in R:
    W,L=tid(w),tid(l)
    for a,b,sa,sb in ((W,L,ws,ls),(L,W,ls,ws)):
        k+=n.execute("update matches set score_a=?,score_b=?,status='finished',result_missing=0 where tournament_id=87 and match_date=? and team_a_id=? and team_b_id=?",(sa,sb,d,a,b)).rowcount
n.commit(); print('updated',k)
