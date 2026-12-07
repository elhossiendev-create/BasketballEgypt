# -*- coding: utf-8 -*-
"""Port Said zone standings, tables sent by the user 2026-12-07 (16 girls, 16 boys, 20 girls).
Idempotent: replaces imported_standings for the three tournaments; creates the U20 girls tournament if missing.
Data mirrors data/portsaid-standings.json (verified: p=w+l, pts=2w+l, sorted by pts then diff)."""
import sqlite3,json,os
DB=os.environ.get('DB','/tmp/central/multi_v3.db')
D=json.load(open('/tmp/gm/data/portsaid-standings.json',encoding='utf-8'))
n=sqlite3.connect(DB)
SRC='user-whatsapp-2026-12-07'
NOTE='جدول ترتيب رسمي منشور من الاتحاد المصري لكرة السلة - فرع بورسعيد (صورة مرسلة 7 ديسمبر 2026)؛ لا توجد قائمة مباريات في المصدر'
AGE={'u16-boys':3,'u16-girls':4,'u20-girls':8}
NAME={'u16-boys':'منطقة بورسعيد ناشئين تحت 16 سنة','u16-girls':'منطقة بورسعيد ناشئات تحت 16 سنة','u20-girls':'منطقة بورسعيد شابات تحت 20 سنة'}
CATS={c['k']:c for c in D['categories']}
def tid_for(k):
    ag=AGE[k]
    r=n.execute("select id from tournaments where region_id=7 and age_group_id=? and season_id=1",(ag,)).fetchone()
    if r: return r[0]
    return n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,7,?,1,?,'active')",(ag,NAME[k])).lastrowid
def team(club,sq=None):
    cid=n.execute('select id from clubs where name_ar=? and region_id=7',(club,)).fetchone()
    assert cid,('club missing',club)
    r=n.execute('select id from teams where club_id=? and ifnull(squad_label,\'\')=?',(cid[0],sq or '')).fetchone()
    if r: return r[0]
    return n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(cid[0],sq,club+(' '+sq if sq else ''))).lastrowid
out={}
for k in ('u16-boys','u16-girls','u20-girls'):
    c=CATS[k]; tid=tid_for(k); out[k]=tid
    n.execute('delete from imported_standings where tournament_id=?',(tid,))
    for i,r in enumerate(c['rows'],1):
        t=team(r['club'],r.get('sq'))
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,t))
        tname=r['club']+(' '+r['sq'] if r.get('sq') else '')
        n.execute('insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,escalation_pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                   (tid,None,i,tname,r['p'],r['w'],r['l'],r['pf'],r['pa'],r['pf']-r['pa'],2*r['w']+r['l'],None,SRC,NOTE))
    print(k,'tournament',tid,'rows',len(c['rows']))
n.commit()
for k,tid in out.items():
    print(tid,[r for r in n.execute('select rank,team_name,played,wins,losses,pf,pa,diff,pts from imported_standings where tournament_id=? order by rank',(tid,))])
