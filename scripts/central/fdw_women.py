# -*- coding: utf-8 -*-
import sys; sys.exit(0)  # disabled 2026-12-01: First Division Women is static on results/standings pages (owner: site table is the source). Do not re-enter.
# EBF First Division Women 2026/27 preliminary round (official document, owner 2026-12-01). Fixtures only. Idempotent.
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db');c=db.cursor()
NAME='الدرجة الأولى سيدات'
G={1:['حدائق الاهرام','م ش الجزيرة','اتحاد الشرطه','جرين هيلز','البطل الاولمبي','كايرو سبورج'],
2:['النصر','التجمع هايتس','م ش التجمع الاول','هليوليدو','م ش العبور','القطاميه بتروسبورت'],
3:['الحوار','طنطا','مسلمين بنها','م ش حي قبلي','بلديه المحله','سيتي كلوب بنها'],
4:['الاتحاد','م ش الحرمين','دسوق','ميت علوان','المنتصر'],
5:['كابسي','الصفوة','المستقبل','المريخ','منتخب السويس','رمسيس'],
6:['اسيوط الرياضي','م ش سيدي ع الرحيم','الغردقه','الرياضات البحريه','سوهاج']}
# display name, existing club id (None = create new club in region)
CL={'حدائق الاهرام':('حدائق الأهرام',135,None),'م ش الجزيرة':None}
M={'حدائق الاهرام':('حدائق الأهرام',135,4),'م ش الجزيرة':('م ش الجزيرة',160,4),'اتحاد الشرطه':('اتحاد الشرطة',4,2),'جرين هيلز':('جرين هيلز',7,2),'البطل الاولمبي':('البطل الأولمبي',131,4),'كايرو سبورج':('كايرو سبورج',None,2),
'النصر':('النصر',12,2),'التجمع هايتس':('التجمع هايتس',56,2),'م ش التجمع الاول':('م ش التجمع الأول',99,2),'هليوليدو':('هليوليدو',30,2),'م ش العبور':('م ش العبور',None,2),'القطاميه بتروسبورت':('القطامية بتروسبورت',None,2),
'الحوار':('الحوار',315,14),'طنطا':('طنطا',222,9),'مسلمين بنها':('مسلمين بنها',None,2),'م ش حي قبلي':('م ش حي قبلي',None,8),'بلديه المحله':('بلدية المحلة',179,9),'سيتي كلوب بنها':('سيتي كلوب بنها',111,2),
'الاتحاد':('الاتحاد السكندري',35,3),'م ش الحرمين':('م ش الحرمين',37,3),'دسوق':('دسوق',184,10),'ميت علوان':('ميت علوان',181,10),'المنتصر':('المنتصر',44,3),
'كابسي':('كابسي',148,7),'الصفوة':('الصفوة',87,2),'المستقبل':('المستقبل',170,7),'المريخ':('المريخ',146,7),'منتخب السويس':('منتخب السويس',330,15),'رمسيس':('رمسيس',149,7),
'اسيوط الرياضي':('أسيوط الرياضي',261,11),'م ش سيدي ع الرحيم':('م ش سيدي ع الرحيم',277,12),'الغردقه':('الغردقة',268,12),'الرياضات البحريه':('الرياضات البحرية (الغردقة)',279,12),'سوهاج':('سوهاج',201,8)}
LAB='سيدات'
def team(k):
    nm,cid,rg=M[k]
    if cid is None:
        r=c.execute("select id from clubs where name_ar=? and region_id=?",(nm,rg)).fetchone()
        if r: cid=r[0]
        else:
            cid=c.execute("select max(id) from clubs").fetchone()[0]+1
            c.execute("insert into clubs(id,name_ar,region_id,club_code,review_note) values(?,?,?,?,?)",(cid,nm,rg,'CLB-%04d'%cid,'created 2026-12-01 from EBF First Division Women document; zone to confirm'))
    r=c.execute("select id from teams where club_id=? and squad_label=?",(cid,LAB)).fetchone()
    if r: return r[0]
    n=c.execute("select max(id) from teams").fetchone()[0]+1
    c.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,cid,LAB,nm,'TM-%05d'%n,'tm-%05d'%n)); return n
r=c.execute("select id from tournaments where name_ar=? and season_id=1",(NAME,)).fetchone()
if r: tid=r[0]
else:
    c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,8,15,1,?,'active')",(NAME,));tid=c.lastrowid
    c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,'الدور التمهيدي'))
sid=c.execute("select id from stages where tournament_id=?",(tid,)).fetchone()[0]
ORD=['الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة']
GID={};T={}
for g in G:
    r=c.execute("select id from groups where stage_id=? and ordinal=?",(sid,g)).fetchone()
    if r: GID[g]=r[0]
    else:
        c.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(sid,'المجموعة '+ORD[g-1],g));GID[g]=c.lastrowid
    for k in G[g]:
        T[k]=team(k)
        if not c.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,T[k])).fetchone(): c.execute("insert into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,T[k]))
# leg-1 rounds: right column team first. rows per group per round
R={
1:['حدائق الاهرام|كايرو سبورج','م ش الجزيرة|البطل الاولمبي','اتحاد الشرطه|جرين هيلز', 'النصر|القطاميه بتروسبورت','التجمع هايتس|م ش العبور','م ش التجمع الاول|هليوليدو', 'الحوار|سيتي كلوب بنها','طنطا|بلديه المحله','مسلمين بنها|م ش حي قبلي', 'م ش الحرمين|المنتصر','ميت علوان|دسوق', 'كابسي|رمسيس','الصفوة|منتخب السويس','المستقبل|المريخ', 'م ش سيدي ع الرحيم|سوهاج','الرياضات البحريه|الغردقه'],
2:['البطل الاولمبي|حدائق الاهرام','جرين هيلز|كايرو سبورج','م ش الجزيرة|اتحاد الشرطه', 'م ش العبور|النصر','هليوليدو|القطاميه بتروسبورت','التجمع هايتس|م ش التجمع الاول', 'بلديه المحله|الحوار','م ش حي قبلي|سيتي كلوب بنها','طنطا|مسلمين بنها', 'المنتصر|الاتحاد','دسوق|م ش الحرمين', 'منتخب السويس|كابسي','المريخ|رمسيس','الصفوة|المستقبل', 'سوهاج|اسيوط الرياضي','الغردقه|م ش سيدي ع الرحيم'],
3:['كايرو سبورج|م ش الجزيرة','حدائق الاهرام|جرين هيلز','اتحاد الشرطه|البطل الاولمبي', 'القطاميه بتروسبورت|التجمع هايتس','النصر|هليوليدو','م ش التجمع الاول|م ش العبور', 'سيتي كلوب بنها|طنطا','الحوار|م ش حي قبلي','مسلمين بنها|بلديه المحله', 'الاتحاد|ميت علوان','المنتصر|دسوق', 'رمسيس|الصفوة','كابسي|المريخ','المستقبل|منتخب السويس', 'اسيوط الرياضي|الرياضات البحريه','سوهاج|الغردقه'],
4:['اتحاد الشرطه|حدائق الاهرام','البطل الاولمبي|كايرو سبورج','م ش الجزيرة|جرين هيلز', 'م ش التجمع الاول|النصر','م ش العبور|القطاميه بتروسبورت','التجمع هايتس|هليوليدو', 'مسلمين بنها|الحوار','بلديه المحله|سيتي كلوب بنها','طنطا|م ش حي قبلي', 'دسوق|الاتحاد','م ش الحرمين|ميت علوان', 'المستقبل|كابسي','منتخب السويس|رمسيس','الصفوة|المريخ', 'الغردقه|اسيوط الرياضي','م ش سيدي ع الرحيم|الرياضات البحريه'],
5:['كايرو سبورج|اتحاد الشرطه','جرين هيلز|البطل الاولمبي','حدائق الاهرام|م ش الجزيرة', 'القطاميه بتروسبورت|م ش التجمع الاول','هليوليدو|م ش العبور','النصر|التجمع هايتس', 'سيتي كلوب بنها|مسلمين بنها','م ش حي قبلي|بلديه المحله','الحوار|طنطا', 'ميت علوان|المنتصر','الاتحاد|م ش الحرمين', 'رمسيس|المستقبل','المريخ|منتخب السويس','كابسي|الصفوة', 'الرياضات البحريه|سوهاج','اسيوط الرياضي|م ش سيدي ع الرحيم']}
D1=['2026-10-17','2026-10-24','2026-10-31','2026-11-07','2026-11-14'];D2=['2026-11-28','2026-12-05','2026-12-12','2026-12-19','2026-12-26']
# row layout per round: g1 x3, g2 x3, g3 x3, g4 x2, g5 x3, g6 x2
LAY=[1]*3+[2]*3+[3]*3+[4]*2+[5]*3+[6]*2
added=0
for rd in range(1,6):
    cnt={}
    for g,row in zip(LAY,R[rd]):
        a,b=row.split('|'); cnt[g]=cnt.get(g,0)+1
        k=len(G[g]); per=3 if k==6 else 2; tot=per*5
        n1=(rd-1)*per+cnt[g]; n2=n1+tot
        for no,d,x,y,rr in ((n1,D1[rd-1],a,b,rd),(n2,D2[rd-1],b,a,rd+5)):
            assert datetime.date.fromisoformat(d).weekday()==5
            if c.execute("select 1 from matches where group_id=? and match_no=?",(GID[g],no)).fetchone(): continue
            c.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,'18:00',?,?,'scheduled',?,?,?)",(tid,sid,GID[g],d,T[x],T[y],rr,no,'المصدر: جدول بطولة الدرجة الأولى سيدات الرسمي (لجنة المسابقات، الاتحاد المصري لكرة السلة)'));added+=1
db.commit();print(tid,added,len(T))
