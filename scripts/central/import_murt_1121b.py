# -*- coding: utf-8 -*-
"""21/11/2026 remaining results, text source youm7.com/story/2026/11/21/...7627531 (also matches the EBF card image). a=right-hand team of the card. Idempotent."""
import sqlite3,os
n=sqlite3.connect(os.path.dirname(os.path.abspath(__file__))+'/multi_v3.db')
def tid(name,label): return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label=?",('r8:'+name,label)).fetchone()[0]
R=[('جزيرة الورد','السكة الحديد',72,59,53,55),('نيوجيزة','مدينة نصر',54,37,59,49),('الشمس','الزمالك',75,54,47,73),('البنك الأهلي','الصيد',57,40,43,58)]
k=0
for a,b,wa,wb,ua,ub in R:
    for t,l,sa,sb in ((87,'سيدات',wa,wb),(88,'تحت 16 بنات',ua,ub)):
        k+=n.execute("update matches set score_a=?,score_b=?,status='finished',result_missing=0 where tournament_id=? and match_date='2026-11-21' and team_a_id=? and team_b_id=?",(sa,sb,t,tid(a,l),tid(b,l))).rowcount
n.commit(); print('updated',k)
