# -*- coding: utf-8 -*-
"""Semifinal results, Murtabit league. Sources (news text): youm7.com 24/11 and 26/11/2026 articles; filgoal.com/articles/542412; yallakora.com news 575158; alahlyegypt.com. Idempotent.
Not recorded (score unclear/unreported): 24/11 U16 Smouha-Sporting (winner Smouha, '50-61' ambiguous), 26/11 U16 matches."""
import sqlite3,os
n=sqlite3.connect(os.path.dirname(os.path.abspath(__file__))+'/multi_v3.db')
def tid(name,label): return n.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.slug=? and t.squad_label=?",('r8:'+name,label)).fetchone()[0]
R=[(87,'سيدات','2026-11-24','سبورتنج','سموحة',78,60),(87,'سيدات','2026-11-24','الأهلي','هليوبوليس',51,68),(88,'تحت 16 بنات','2026-11-24','الأهلي','هليوبوليس',69,40),
   (87,'سيدات','2026-11-26','هليوبوليس','الأهلي',64,73),(87,'سيدات','2026-11-26','سموحة','سبورتنج',54,67)]
k=0
for t,l,d,a,b,sa,sb in R:
    k+=n.execute("update matches set score_a=?,score_b=?,status='finished',result_missing=0 where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?",(sa,sb,t,d,tid(a,l),tid(b,l))).rowcount
n.commit(); print('updated',k)
