# -*- coding: utf-8 -*-
"""EBF national: 5 youth cup draws (16-team knockout brackets, no dates yet) + Premier A women / Murtabit U16 girls second round (4 groups, home & away).
Sources: EBF draw screenshots and EBF competitions-committee schedule sent by the user 30/11/2026. Idempotent. Teams: new r8:<club> clubs, one team per club per category (no merging with regional teams)."""
import sqlite3,os,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); n=sqlite3.connect(H+'/multi_v3.db')
RID=8
def club(name):
    s='r8:'+name; x=n.execute('select id from clubs where slug=?',(s,)).fetchone()
    return x[0] if x else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(name,s,RID)).lastrowid
def team(name,label):
    c=club(name); x=n.execute('select id from teams where club_id=? and squad_label=?',(c,label)).fetchone()
    return x[0] if x else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(c,label,name)).lastrowid
VN={}
def venue(club_name):
    v='ملعب '+club_name
    if v not in VN:
        x=n.execute('select id from venues where name_ar=? and region_id=?',(v,RID)).fetchone()
        VN[v]=x[0] if x else n.execute('insert into venues(name_ar,region_id) values(?,?)',(v,RID)).lastrowid
    return VN[v]
def age(code): return n.execute('select id from age_groups where code=?',(code,)).fetchone()[0]
def tourn(name,code):
    x=n.execute('select id from tournaments where name_ar=?',(name,)).fetchone()
    if x: return None
    return n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(RID,age(code),name)).lastrowid
def stage(t,nm,o,st,kind): return n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)",(t,nm,o,st,kind)).lastrowid
# ---- cups: (name, age code, team label, 16 teams in seed order, set of yellow(home) seeds in R16)
CUPS=[
 ('كأس مصر ناشئات تحت 14 سنة','u14-girls','تحت 14 بنات',
  ['سموحة','الجزيرة','السكة الحديد','مصر للتأمين','البنك الأهلي','الصيد','الزمالك','الزهور','نيوجيزة','الشمس','سبورتنج','جزيرة الورد','هليوبوليس','الأوليمبي','مدينة نصر','الأهلي'],{1,4,5,8,10,12,14,16}),
 ('كأس مصر ناشئين تحت 14 سنة','u14-boys','تحت 14 أولاد',
  ['سبورتنج','الزمالك','بتروجيت','الجزيرة','أصحاب الجياد','الزهور','المصرية للاتصالات','الاتحاد','الأهلي','القناة','هليوبوليس','الأوليمبي','الصيد','العاب دمنهور','طلائع الجيش','سموحة'],{2,4,6,8,10,11,14,16}),
 ('كأس مصر ناشئات تحت 18 سنة','u18-girls','تحت 18 بنات',
  ['الأهلي','الأوليمبي','هليوبوليس','الزمالك','مصر للتأمين','جزيرة الورد','الزهور','سبورتنج','سموحة','مدينة نصر','البنك الأهلي','الشمس','الصيد','نيوجيزة','السكة الحديد','الجزيرة'],{1,4,6,7,10,11,13,16}),
 ('كأس مصر آنسات تحت 20 سنة','u20-girls','تحت 20 بنات',
  ['الجزيرة','الزهور','جزيرة الورد','نيوجيزة','البنك الأهلي','هليوبوليس','مدينة نصر','الصيد','الأهلي','الزمالك','سبورتنج','السكة الحديد','الشمس','الأوليمبي','مصر للتأمين','سموحة'],{2,3,5,7,9,11,13,16}),
 ('كأس مصر شباب تحت 20 سنة','u20-boys','تحت 20 أولاد',
  ['الأهلي','بتروجيت','المصرية للاتصالات','العاب دمنهور','الأوليمبي','هليوبوليس','أصحاب الجياد','الزمالك','سموحة','القناة','الصيد','طلائع الجيش','سبورتنج','الاتحاد','الزهور','الجزيرة'],{1,3,6,8,9,12,13,16}),
]
out=[]
for nm,code,label,T,Y in CUPS:
    t=tourn(nm,code)
    if not t: print('exists',nm); continue
    s1=stage(t,'دور الـ16',1,0,'knockout'); s2=stage(t,'ربع النهائي',2,0,'knockout'); s3=stage(t,'نصف النهائي',3,0,'knockout'); s4=stage(t,'النهائي',4,0,'knockout')
    for k in range(8):
        a,b=k*2,k*2+1; yh=a if (a+1 in Y) else b
        assert (a+1 in Y)!=(b+1 in Y),(nm,k)
        n.execute("insert into matches(tournament_id,stage_id,team_a_id,team_b_id,venue_id,status,round_no,match_no) values(?,?,?,?,?,'scheduled',1,?)",(t,s1,team(T[a],label),team(T[b],label),venue(T[yh]),k+1))
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(t,team(T[a],label)))
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(t,team(T[b],label)))
    for mn,(sid,x,y,rn) in {9:(s2,1,2,2),10:(s2,3,4,2),11:(s2,5,6,2),12:(s2,7,8,2),13:(s3,9,10,3),14:(s3,11,12,3),15:(s4,13,14,4)}.items():
        n.execute("insert into matches(tournament_id,stage_id,slot_a,slot_b,status,round_no,match_no) values(?,?,?,?,'scheduled',?,?)",(t,sid,'فائز (%d)'%x,'فائز (%d)'%y,rn,mn))
    out.append((t,nm))
# ---- league second round
G={'المجموعة الأولى (المراكز 1-8)':[('سبورتنج','البنك الأهلي','هليوبوليس','الصيد'),],}
# each date row: two matches (right col vs left col); right col = home in 1st leg, left col = home in 2nd leg
ROWS=[('2026-10-24','2026-11-14'),('2026-10-27','2026-11-17'),('2026-10-31','2026-11-21')]
GR=[('المجموعة الأولى (المراكز 1-8)',[ [('سبورتنج','البنك الأهلي'),('هليوبوليس','الصيد')], [('الصيد','سبورتنج'),('البنك الأهلي','هليوبوليس')], [('سبورتنج','هليوبوليس'),('الصيد','البنك الأهلي')] ]),
    ('المجموعة الثانية (المراكز 1-8)',[ [('الأهلي','الجزيرة'),('سموحة','مصر للتأمين')], [('مصر للتأمين','الأهلي'),('الجزيرة','سموحة')], [('الأهلي','سموحة'),('مصر للتأمين','الجزيرة')] ]),
    ('المجموعة الثالثة (المراكز 9-16)',[ [('مدينة نصر','جزيرة الورد'),('نيوجيزة','السكة الحديد')], [('السكة الحديد','مدينة نصر'),('جزيرة الورد','نيوجيزة')], [('مدينة نصر','نيوجيزة'),('السكة الحديد','جزيرة الورد')] ]),
    ('المجموعة الرابعة (المراكز 9-16)',[ [('الأوليمبي','الشمس'),('الزهور','الزمالك')], [('الزمالك','الأوليمبي'),('الشمس','الزهور')], [('الأوليمبي','الزهور'),('الزمالك','الشمس')] ])]
for nm,code,label,tm in [('دوري المرتبط سيدات - الدور الثاني','women-senior','سيدات','18:00'),('دوري المرتبط ناشئات تحت 16 سنة - الدور الثاني','u16-girls','تحت 16 بنات','16:00')]:
    t=tourn(nm,code)
    if not t: print('exists',nm); continue
    s=stage(t,'الدور الثاني (مجموعات ذهاب وإياب)',1,1,'league')
    for oi,(gn,rows) in enumerate(GR,1):
        g=n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(s,gn,oi)).lastrowid
        teams=set(x for r in rows for m in r for x in m)
        for c in teams:
            tid=team(c,label); n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(t,tid)); n.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(g,tid))
        for (d1,d2),r in zip(ROWS,rows):
            for home1,home2 in r:
                for d,h,a in ((d1,home1,home2),(d2,home2,home1)):
                    past=d<='2026-11-30'
                    n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,result_missing) values(?,?,?,?,?,?,?,?,'scheduled',1,?)",(t,s,g,d,tm,venue(h),team(h,label),team(a,label),1 if past else 0))
    out.append((t,nm))
n.commit(); print(out)
