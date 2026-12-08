# -*- coding: utf-8 -*-
"""Dakahlia & Damietta region: U13 fixtures (boys+girls) from the official mini-basketball schedule images (Nov 2026). Idempotent."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.execute('pragma foreign_keys=on')
R=db.execute("select id from regions where name_ar='الدقهلية ودمياط'").fetchone()
if not R:
    db.execute("insert into regions(name_ar,name_en) values('الدقهلية ودمياط','Dakahlia and Damietta')"); R=db.execute("select id from regions where name_ar='الدقهلية ودمياط'").fetchone()
rid=R[0]
def club(n):
    r=db.execute("select id from clubs where region_id=? and name_ar=?",(rid,n)).fetchone()
    if r: return r[0]
    db.execute("insert into clubs(name_ar,slug,region_id,governorate) values(?,?,?,?)",(n,'r%d:%s'%(rid,n),rid,None)); return db.execute("select id from clubs where slug=?",('r%d:%s'%(rid,n),)).fetchone()[0]
def team(cn,label=None):
    c=club(cn); nm=cn if not label else '%s %s'%(cn,label)
    r=db.execute("select id from teams where club_id=? and name_ar=?",(c,nm)).fetchone()
    if r: return r[0]
    n=db.execute("select max(id) from teams").fetchone()[0]+1
    db.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,c,label,nm,'TM-%05d'%n,'tm-%05d'%n)); return n
def venue(n):
    r=db.execute("select id from venues where region_id=? and name_ar=?",(rid,n)).fetchone()
    if r: return r[0]
    db.execute("insert into venues(name_ar,region_id) values(?,?)",(n,rid)); return db.execute("select id from venues where region_id=? and name_ar=?",(rid,n)).fetchone()[0]
def tourn(name,ag):
    r=db.execute("select id from tournaments where region_id=? and name_ar=?",(rid,name)).fetchone()
    if r: return r[0]
    db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,ag,name))
    t=db.execute("select id from tournaments where region_id=? and name_ar=?",(rid,name)).fetchone()[0]
    db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,0,'league')",(t,'مباريات')); return t
TB=tourn('مباريات الدقهلية ودمياط تحت 13 (أولاد) - مباريات فقط',12)
TG=tourn('مباريات الدقهلية ودمياط تحت 13 (بنات) - مباريات فقط',13)
def stage(t): return db.execute("select id from stages where tournament_id=?",(t,)).fetchone()[0]
T={'1.30':'13:30','2.00':'14:00','3.00':'15:00','5.00':'17:00','7.00':'19:00','7.30':'19:30','6.30':'18:30','8.00':'20:00'}
# boys: (date, time, venue, team_a, team_b)  a = first-named in the Arabic RTL table
B=[('2026-10-23','2.00','جزيرة الورد','وادي دجلة','الحوار'),('2026-10-23','3.00','جزيرة الورد','جزيرة الورد','فيبا ستارز'),
('2026-10-30','1.30','نادي المنصورة','وادي دجلة','جزيرة الورد'),('2026-10-30','3.00','نادي المنصورة','فيبا ستارز','الحوار'),
('2026-11-13','1.30','جزيرة الورد','فيبا ستارز','وادي دجلة'),('2026-11-13','3.00','جزيرة الورد','الحوار','جزيرة الورد'),
('2026-11-20','1.30','ستاد المنصورة','الحوار','وادي دجلة'),('2026-11-20','3.00','ستاد المنصورة','فيبا ستارز','جزيرة الورد'),
('2026-11-27','1.30','نادي الحوار','جزيرة الورد','وادي دجلة'),('2026-11-27','3.00','نادي الحوار','الحوار','فيبا ستارز'),
('2026-12-04','1.30','جزيرة الورد','فيبا ستارز','وادي دجلة'),('2026-12-04','3.00','جزيرة الورد','الحوار','جزيرة الورد')]
W='جزيرة الورد'
G=[('2026-10-24','5.00','ستاد المنصورة','ستاد المنصورة',(W,'د')),('2026-10-24','5.00',W,(W,'أ'),'وادي دجلة'),('2026-10-24','7.00',W,(W,'ج'),'ميت غمر'),('2026-10-24','7.00','نادي الشرطة','فيبا ستارز',(W,'ب')),('2026-10-24','5.00','نادي الحوار','الحوار','منية النصر'),
('2026-10-31','5.00','ميت غمر','ميت غمر','فيبا ستارز'),('2026-10-31','5.00','نادي الحوار','الحوار',(W,'ج')),('2026-10-31','7.30','ستاد المنصورة','ستاد المنصورة',(W,'ب')),('2026-10-31','5.00',W,(W,'د'),'وادي دجلة'),('2026-10-31','7.00',W,(W,'أ'),'منية النصر'),
('2026-11-14','5.00','ميت غمر','ميت غمر',(W,'أ')),('2026-11-14','5.00','نادي الشرطة','فيبا ستارز','ستاد المنصورة'),('2026-11-14','7.00','نادي الحوار','الحوار',(W,'ب')),('2026-11-14','5.00',W,(W,'د'),'منية النصر'),('2026-11-14','7.00',W,(W,'ج'),'وادي دجلة'),
('2026-11-21','5.00','دجلة دمياط','وادي دجلة','ميت غمر'),('2026-11-21','5.00',W,(W,'ب'),(W,'د')),('2026-11-21','7.00',W,(W,'أ'),(W,'ج')),('2026-11-21','5.00','نادي الشرطة','فيبا ستارز','منية النصر'),('2026-11-21','7.00','نادي الحوار','الحوار','ستاد المنصورة'),
('2026-11-28','5.00','دجلة دمياط','وادي دجلة','فيبا ستارز'),('2026-11-28','5.00',W,(W,'ب'),'منية النصر'),('2026-11-28','7.00',W,(W,'ج'),(W,'د')),('2026-11-28','5.00','ستاد المنصورة','ستاد المنصورة',(W,'أ')),('2026-11-28','7.30','نادي الحوار','الحوار','ميت غمر'),
('2026-12-05','5.00','دجلة دمياط','وادي دجلة','ستاد المنصورة'),('2026-12-05','5.00',W,(W,'ب'),(W,'ج')),('2026-12-05','7.00',W,(W,'أ'),'الحوار'),('2026-12-05','5.00','ملعب الإمارات','منية النصر','ميت غمر'),('2026-12-05','7.00','نادي الشرطة','فيبا ستارز',(W,'د')),
('2026-12-12','5.00','ميت غمر','ميت غمر',(W,'د')),('2026-12-12','5.00',W,(W,'أ'),(W,'ب')),('2026-12-12','7.00',W,(W,'ج'),'فيبا ستارز'),('2026-12-12','5.00','نادي الحوار','الحوار','وادي دجلة'),('2026-12-12','7.00','ستاد المنصورة','ستاد المنصورة','منية النصر'),
('2026-12-19','5.00','ميت غمر','ميت غمر',(W,'ب')),('2026-12-19','5.00',W,(W,'د'),'الحوار'),('2026-12-19','7.00',W,(W,'أ'),'فيبا ستارز'),('2026-12-19','5.00','ملعب الإمارات','منية النصر','وادي دجلة'),('2026-12-19','7.30','ستاد المنصورة','ستاد المنصورة',(W,'ج')),
('2026-12-26','5.00','نادي الحوار','الحوار','فيبا ستارز'),('2026-12-26','5.00',W,(W,'ب'),'وادي دجلة'),('2026-12-26','6.30',W,'منية النصر',(W,'ج')),('2026-12-26','8.00',W,(W,'أ'),(W,'د')),('2026-12-26','7.30','ستاد المنصورة','ستاد المنصورة','ميت غمر')]
def tm(x): return team(x[0],x[1]) if isinstance(x,tuple) else team(x)
def _nrm(x):
    x=(x or '').replace('ى','ي').replace('أ','ا').replace('إ','ا')
    return ' '.join(x.split())
def _dup(t,st,d,a,b,ta,tb):
    """same tournament+stage+date and the same two team names (ids differ when a club was re-created)"""
    def _full(x):
        return ('%s %s'%(x[0],x[1])) if isinstance(x,tuple) else x
    na=_nrm(_full(a)); nb=_nrm(_full(b))
    for x,y in db.execute("select ta2.name_ar,tb2.name_ar from matches m left join teams ta2 on ta2.id=m.team_a_id left join teams tb2 on tb2.id=m.team_b_id where m.tournament_id=? and m.stage_id=? and m.match_date=?",(t,st,d)):
        if _nrm(x)==na and _nrm(y)==nb: return True
    return False
def run(t,rows):
    st=stage(t); n=0
    for d,tt,v,a,b in rows:
        ta,tb=tm(a),tm(b); vid=venue(v)
        for x in (ta,tb): db.execute("insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)",(t,x))
        if _dup(t,st,d,a,b,ta,tb): continue
        db.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status) values(?,?,?,?,?,?,?,'scheduled')",(t,st,d,T[tt],vid,ta,tb)); n+=1
    return n
print('boys',run(TB,B),'girls',run(TG,G))
db.commit()
