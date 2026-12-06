# -*- coding: utf-8 -*-
"""Port Said branch official standings tables (images sent by user 2026-12-02): U14/U16/U18 boys+girls. Idempotent."""
import sqlite3
n=sqlite3.connect('/tmp/central/multi_v3.db')
SRC='ps-branch-tables-2026-12-02-images'
NOTE='جدول ترتيب رسمي منشور من الاتحاد المصري لكرة السلة - فرع بورسعيد (صورة مرسلة 2 ديسمبر 2026)؛ لا توجد قائمة مباريات في المصدر'
D={
 24:[('التجديف',6,6,0,284,205,79,12),('المريخ',5,4,1,173,128,45,9),('كابسي',5,2,3,168,167,1,7),('رمسيس',6,1,5,219,275,-56,7),('الشبان',4,0,4,159,228,-69,4)],
 28:[('التجديف',6,3,3,189,145,44,9),('رمسيس',5,4,1,198,159,39,9),('المريخ',4,3,1,114,95,19,7),('كابسي',5,2,3,131,139,-8,7),('الشبان',4,0,4,75,85,-10,4)],
 32:[('المريخ',5,5,0,242,173,69,10),('رمسيس',5,4,1,290,232,58,9),('المستقبل',5,3,2,174,141,33,8),('المشروع',5,3,2,152,148,4,8),('الشبان',6,2,4,248,311,-63,8),('كابسي',6,1,5,171,213,-42,7),('التجديف',5,0,5,124,205,-81,5)],
 36:[('المستقبل',5,4,1,192,151,41,9),('المريخ',6,3,3,164,161,3,9),('كابسي',5,3,2,195,149,46,8),('رمسيس',6,2,4,121,168,-47,8),('التجديف',4,3,1,124,115,9,7),('المستقبل ب',4,0,4,90,120,-30,4)],
 40:[('رمسيس',4,3,1,242,169,73,7),('المريخ',3,2,1,180,165,15,5),('كابسي',4,1,3,204,262,-58,5),('المستقبل',3,1,2,122,165,-43,4)],
 44:[('المريخ',2,2,0,94,61,33,4),('رمسيس',3,1,2,97,98,-1,4),('كابسي',3,1,2,84,116,-32,4)],
}
def team(tid,name):
    if name=='المستقبل ب':
        r=n.execute("select id from teams where club_id=170 and squad_label='ب'").fetchone()
        tm=r[0] if r else n.execute("insert into teams(club_id,squad_label,name_ar) values(170,'ب','المستقبل ب')").lastrowid
    else:
        cid=n.execute('select id from clubs where slug=?',('r7:'+name,)).fetchone()
        cid=cid[0] if cid else n.execute("insert into clubs(name_ar,slug,region_id) values(?,?,7)",(name,'r7:'+name)).lastrowid
        r=n.execute('select id from teams where club_id=? and squad_label is null',(cid,)).fetchone()
        tm=r[0] if r else n.execute('insert into teams(club_id,squad_label,name_ar) values(?,null,?)',(cid,name)).lastrowid
    n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,tm))
for tid,rows in D.items():
    n.execute('delete from imported_standings where tournament_id=?',(tid,))
    for i,(t,p,w,l,pf,pa,diff,pts) in enumerate(rows,1):
        n.execute('insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,escalation_pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(tid,None,i,t,p,w,l,pf,pa,diff,pts,None,SRC,NOTE))
        team(tid,t)
    print(tid,len(rows))
n.commit(); print('done')
