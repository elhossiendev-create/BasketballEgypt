# -*- coding: utf-8 -*-
"""Add verified placement results, Murtabit 2026-11-27.
Sources: asiaa-press.com (Gezira 64-61 Smouha men, Gezira 83-77 Smouha U16, 3rd place);
zamaleksc.com/news/16195 (Zamalek 76-52 Sporting men, 7th-8th). Idempotent."""
import sqlite3
n=sqlite3.connect('/tmp/central/multi_v3.db')
def team(club,label,name):
    r=n.execute("select id from teams where club_id=? and squad_label is ?",(club,label)).fetchone()
    if r: return r[0]
    mx=n.execute("select coalesce(max(id),0)+1 from teams").fetchone()[0]
    slug='tm-%05d'%mx
    n.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(mx,club,label,name,'TM-%05d'%mx,slug))
    return mx
def stage(tourn,name,ordinal):
    r=n.execute("select id from stages where tournament_id=? and name_ar=?",(tourn,name)).fetchone()
    if r: return r[0]
    mx=n.execute("select coalesce(max(id),0)+1 from stages").fetchone()[0]
    n.execute("insert into stages(id,tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,0,'knockout')",(mx,tourn,name,ordinal))
    return mx
gz_m=team(6,'رجال','الجزيرة'); sm_m=team(36,'رجال','سموحة')
zm_m=team(127,'رجال','الزمالك'); sp_m=team(33,'رجال','سبورتنج')
s53=stage(53,'تحديد المراكز',2); s54=stage(54,'تحديد المراكز',2)
M=[(53,s53,'2026-11-27',gz_m,sm_m,64,61),(53,s53,'2026-11-27',zm_m,sp_m,76,52),(54,s54,'2026-11-27',6,158,83,77)]
k=0
for t,s,d,a,b,sa,sb in M:
    ex=n.execute("select id from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?",(t,d,a,b)).fetchone()
    if ex:
        k+=n.execute("update matches set score_a=?,score_b=?,status='finished' where id=?",(sa,sb,ex[0])).rowcount
    else:
        n.execute("insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,score_a,score_b,status) values(?,?,?,?,?,?,?,'finished')",(t,s,d,a,b,sa,sb)); k+=1
n.commit(); print('done',k)
