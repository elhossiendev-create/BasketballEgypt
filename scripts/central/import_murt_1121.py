# -*- coding: utf-8 -*-
"""Results 21/11/2026 from the EBF 'game day results' card (clear one): top line gold = Murtabit U16 girls (88), bottom white = women (87). Left number = left-hand team. Verified against group point totals. Idempotent."""
import sqlite3,os
n=sqlite3.connect(os.path.dirname(os.path.abspath(__file__))+'/multi_v3.db')
def tid(name,label): return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label=?",('r8:'+name,label)).fetchone()[0]
# (team_a=right team, team_b=left team, [(tournament,label,score_a,score_b)])
R=[('الجزيرة','مصر للتأمين',64,37,63,65),('الزهور','الأوليمبي',64,71,77,69),('هليوبوليس','سبورتنج',32,76,50,72),('سموحة','الأهلي',36,65,81,75)]
k=0
for a,b,u_a,u_b,w_a,w_b in R:
    for t,label,sa,sb in ((88,'تحت 16 بنات',u_a,u_b),(87,'سيدات',w_a,w_b)):
        ta,tb=tid(a,label),tid(b,label)
        r=n.execute("update matches set score_a=?,score_b=?,status='finished',result_missing=0 where tournament_id=? and match_date='2026-11-21' and team_a_id=? and team_b_id=? and group_id is not null",(sa,sb,t,ta,tb)); k+=r.rowcount
n.commit(); print('updated',k)
