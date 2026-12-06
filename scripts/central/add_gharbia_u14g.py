# -*- coding: utf-8 -*-
"""Gharbia U14 girls: create the tournament + final-round stage + the four finalists named in the
zone preview published 2026-12-05. No matches are invented; group-stage fixtures/results are unknown."""
import sqlite3, shutil
DB='/tmp/central/multi_v3.db'
shutil.copy(DB, DB+'.bak_gharbia_u14g_create')
c=sqlite3.connect(DB)
REG, SEASON, AGE = 9, 1, 2   # age_group 2 = ناشئات تحت 14 سنة
TNAME='منطقة الغربية ناشئات تحت 14 سنة'
NOTE='created 2026-12-05 from the Gharbia zone U14 girls final-round preview'
def nid(t): return c.execute('select coalesce(max(id),0)+1 from %s'%t).fetchone()[0]
t=c.execute('select id from tournaments where region_id=? and age_group_id=? and season_id=?',(REG,AGE,SEASON)).fetchone()
if t: tid=t[0]; print('tournament exists',tid)
else:
    tid=nid('tournaments')
    c.execute("""insert into tournaments(id,season_id,region_id,age_group_id,scoring_rule_id,name_ar,status)
                 values(?,?,?,?,?,?,?)""",(tid,SEASON,REG,AGE,1,TNAME,'active'))
    print('tournament created',tid)
s=c.execute("select id from stages where tournament_id=? and name_ar='الدور النهائي'",(tid,)).fetchone()
if s: sid=s[0]
else:
    sid=nid('stages')
    c.execute("""insert into stages(id,tournament_id,name_ar,ordinal,has_standings,stage_type)
                 values(?,?,?,?,?,?)""",(sid,tid,'الدور النهائي',1,0,'league'))
    print('stage created',sid)
def club(name,note):
    r=c.execute('select id from clubs where name_ar=? and region_id=?',(name,REG)).fetchone()
    if r: return r[0]
    i=nid('clubs')
    c.execute("""insert into clubs(id,name_ar,slug,region_id,club_code,review_note) values(?,?,?,?,?,?)""",
              (i,name,'r%d:%s'%(REG,name),REG,'CLB-%04d'%i,note))
    print('club created',i,name); return i
def team(cid,name,label=None):
    r=c.execute('select id from teams where club_id=? and name_ar=?',(cid,name)).fetchone()
    if r: return r[0]
    i=nid('teams')
    c.execute("""insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)""",
              (i,cid,label,name,'TM-%05d'%i,'tm-%05d'%i))
    print('team created',i,name); return i
# existing club rows for the three unambiguous finalists
PLAN=[(343,'كفر الزيات (أ)'),(226,'ماتريكس (أ)'),(179,'بلدية المحلة')]
ids=[]
for cid,nm in PLAN:
    tid_=team(cid,nm); ids.append(tid_)
# سيتي كلوب: name as printed by the zone preview; identity not yet confirmed
cid=club('سيتي كلوب','الاسم كما ورد في تحليل منطقة الغربية لناشئات تحت 14 (5 ديسمبر 2026) - الهوية تحتاج تأكيد')
ids.append(team(cid,'سيتي كلوب'))
for t_ in ids:
    c.execute('insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)',(tid,t_))
c.commit()
print('tournament',tid,'stage',sid,'teams',ids)
print('matches',c.execute('select count(*) from matches where tournament_id=?',(tid,)).fetchone())
