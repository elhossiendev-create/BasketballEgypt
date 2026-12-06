# -*- coding: utf-8 -*-
"""Egyptian Universities Olympics 54: women's basketball, level 1 (A), preliminary round (first combined leg). Source: EUSF schedule image sent by the user 30/11/2026. Idempotent."""
import sqlite3,os
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
NAME='أولمبياد الجامعات المصرية'
r=n.execute("select id from regions where name_ar=?",(NAME,)).fetchone()
rid=r[0] if r else n.execute("insert into regions(name_ar,name_en) values(?,?)",(NAME,'Egyptian Universities Olympics')).lastrowid
if n.execute("select count(*) from tournaments where region_id=?",(rid,)).fetchone()[0]:
    print('already imported',rid); raise SystemExit
def club(name):
    s='r%d:%s'%(rid,name); x=n.execute('select id from clubs where slug=?',(s,)).fetchone()
    return x[0] if x else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(name,s,rid)).lastrowid
TM={}
def team(name):
    if name not in TM:
        c=club(name); x=n.execute('select id from teams where club_id=? and squad_label is null',(c,)).fetchone()
        TM[name]=x[0] if x else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(c,None,name)).lastrowid
    return TM[name]
VN={}
def venue(v):
    if v not in VN:
        x=n.execute('select id from venues where name_ar=? and region_id=?',(v,rid)).fetchone()
        VN[v]=x[0] if x else n.execute('insert into venues(name_ar,region_id) values(?,?)',(v,rid)).lastrowid
    return VN[v]
ag=n.execute("select id from age_groups where code='women-senior'").fetchone()[0]
tid=n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,ag,'أولمبياد الجامعات المصرية 54 - دوري كرة السلة طالبات المستوى الأول (A)')).lastrowid
sid=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدورة المجمعة الأولى (الأدوار التمهيدية)')).lastrowid
def group(gname,ordn,teams):
    g=n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(sid,gname,ordn)).lastrowid
    for t in teams:
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,team(t)))
        n.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(g,team(t)))
    return g
def add(g,date,time,a,b,ven,court):
    played=date<='2026-11-30' and time<='12:30' or date<'2026-11-30'
    n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,status,round_no,result_missing) values(?,?,?,?,?,?,?,?,?,'scheduled',1,?)",
      (tid,sid,g,date,time,court,venue(ven),team(a),team(b),1 if played else 0))
g1=group('المجموعة G1',1,['القاهرة','الإسكندرية','الصينية','مصر الدولية']); V='الأسكندرية'
add(g1,'2026-11-29','11:00','القاهرة','الصينية',V,'ملعب 1'); add(g1,'2026-11-29','12:30','الإسكندرية','مصر الدولية',V,'ملعب 2')
add(g1,'2026-11-30','11:00','الإسكندرية','الصينية',V,'ملعب 1'); add(g1,'2026-11-30','12:30','القاهرة','مصر الدولية',V,'ملعب 2')
add(g1,'2026-12-01','11:00','القاهرة','الإسكندرية',V,'ملعب 1'); add(g1,'2026-12-01','12:30','الصينية','مصر الدولية',V,'ملعب 2')
g2=group('المجموعة G2',2,['الأكاديمية العربية','الأمريكية','عين شمس','التعليم العالي']); V='الأمريكية'
add(g2,'2026-11-29','11:00','الأكاديمية العربية','التعليم العالي',V,'ملعب 1'); add(g2,'2026-11-29','12:30','الأمريكية','عين شمس',V,'ملعب 2')
add(g2,'2026-11-30','11:00','الأمريكية','التعليم العالي',V,'ملعب 1'); add(g2,'2026-11-30','12:30','الأكاديمية العربية','عين شمس',V,'ملعب 2')
add(g2,'2026-12-01','11:00','الأكاديمية العربية','الأمريكية',V,'ملعب 1'); add(g2,'2026-12-01','12:30','عين شمس','التعليم العالي',V,'ملعب 2')
n.commit(); print('imported tournament',tid,'region',rid)
