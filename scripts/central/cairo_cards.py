# -*- coding: utf-8 -*-
# Cairo zone fixture cards (official schedule cards sent by user 2026-12-01). Fixtures only, no scores.
import sqlite3, re, sys
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
db = sqlite3.connect('/tmp/central/multi_v3.db'); cur = db.cursor()
def N(s):
    s = re.sub(r'[()\.\s]', ' ', s)
    s = s.replace('ة','ه').replace('ى','ي').replace('أ','ا').replace('إ','ا').replace('آ','ا')
    ws = [re.sub(r'^ال','',w) for w in s.split() if w not in ('وادي',)]
    return ''.join(ws)
P4,P5='2026-12-04','2026-12-05'
C = {
 20:(P5,'U13 boys',[
  ('وادي دجلة النخيل',None,[('وادي دجلة النخيل','بتروسبورت','16:00'),('الجزيرة','صيد القطامية','18:00'),('المصرية للاتصالات','م.ش الشمارقة','16:00'),('تاجان','وادي دجلة المعادي','18:00')]),
  ('مصر للبترول',None,[('الزهور (التجمع)','القاهرة','16:00'),('الزهور','العبور','18:00'),('الشمس','مصر للبترول','20:00')]),
  ('السكة الحديد',None,[('الطيران','زد','16:00'),('السكة الحديد','جرين هيلز','18:00')]),
  ('وادي دجلة شيراتون',None,[('بتروجيت','ريباوند','16:00'),('جولف سيتي','وادي دجلة شيراتون','18:00'),('الأهلي','النصر','20:00')]),
  ('وادي دجلة لوتس',None,[('طلائع الجيش','هليوبوليس الشروق','16:00'),('مدينة نصر','مصر للتأمين','18:00'),('هليوبوليس','وادي دجلة لوتس','20:00')])]),
 19:(P4,'U12 girls',[
  ('بلاتينيوم',None,[('زد','صيد القطامية','15:30'),('سيتي كلوب بني سويف','الصفوة','17:00'),('15 مايو','بلاتينيوم','18:30'),('سيتي كلوب الشروق','تاجان','20:00')]),
  ('م.ش الجزيرة',None,[('الجزيرة','مصر للبترول','15:30'),('حلوان','هليوبوليس (أ)','17:00'),('م.ش الجزيرة','هليوبوليس (ب)','18:30')]),
  ('التجمع هايتس',None,[('وادي دجلة النخيل','سوديك','15:30'),('التجمع هايتس','هليوليدو','17:00'),('القاهرة','م.ش التجمع الأول','18:30'),('وادي دجلة لوتس','المعادي','15:30'),('المقطم','النصر','17:00'),('بتروسبورت','مصر للتأمين','18:30')]),
  ('جرين هيلز',None,[('الزهور (التجمع)','هليوبوليس الشروق (أ)','15:30'),('جرين هيلز (أ)','ريباوند','17:00'),('جرين هيلز (ب)','كود','18:30'),('سيتي كلوب بنها','هليوبوليس الشروق (ب)','20:00')]),
  ('مدينة نصر',None,[('الأهلي','الزهور','15:30'),('رويال','مدينة نصر','17:00')]),
  ('وادي دجلة شيراتون',None,[('وادي دجلة شيراتون','الشبان المسيحية','15:30'),('مدينتي','وادي دجلة المعادي','17:00'),('الشمس','الغابة','18:30')])]),
 18:(P4,'U12 boys',[
  ('الشمس',None,[('الشمس','وادي دجلة النخيل','15:30'),('النصر','هليوبوليس الشروق','17:00'),('الزهور','الغابة','18:30'),('الزهور (التجمع)','العبور','20:00')]),
  ('بتروسبورت',None,[('زد','ريباوند','15:30'),('المعادي','هليوليدو','17:00'),('هليوبوليس','وادي دجلة اللوتس','18:30'),('بتروسبورت','جرين هيلز','20:00')]),
  ('القاهرة',None,[('الطيران','المصرية للاتصالات','15:30'),('القاهرة','بتروجيت','17:00'),('م.ش الجزيرة','مدينة نصر','18:30')]),
  ('المقطم',None,[('الأهلي','صيد القطامية','15:30'),('المقطم','وادي دجلة المعادي','17:00'),('طلائع الجيش','وادي دجلة شيراتون','18:30'),('الجزيرة','مصر للتأمين','20:00')])]),
 21:(P5,'U13 girls',[
  ('بلاتينيوم',None,[('الأهلي','جرين هيلز (أ)','16:00'),('المقطم','م.ش التجمع الأول','18:00'),('القاهرة الجديدة','بلاتينيوم','20:00')]),
  ('رويال',None,[('الشبان المسيحية','مدينتي','16:00'),('بتروسبورت','رويال','18:00'),('طوخ','مصر للتأمين','20:00')]),
  ('الجزيرة',None,[('الجزيرة (أ)','هليوبوليس','16:00'),('السكة الحديد','الكهرباء','18:00'),('الجزيرة (ب)','وادي دجلة لوتس','20:00')]),
  ('زد',None,[('الزهور (أ)','زد (أبيض)','16:00'),('الصفوة','زد (أسود)','18:00')]),
  ('المعادي',None,[('العبور','المعادي','16:00'),('15 مايو','مصر للبترول','18:00'),('وادي دجلة المعادي','تاجان','20:00')]),
  ('النصر',None,[('الزهور (التجمع)','النصر','16:00'),('القاهرة','صيد القطامية','18:00'),('الغابة','طلائع الجيش','20:00')]),
  ('وادي دجلة شيراتون',None,[('الزهور (ب)','وادي دجلة شيراتون','16:00'),('الطيران','ريباوند','18:00'),('سيتي كلوب بني سويف','جرين هيلز (ب)','20:00')]),
  ('الشمس',None,[('م.ش الجزيرة','هليوبوليس الشروق','16:00'),('الشمس','م.ش منشية التحرير','18:00'),('مدينة نصر','وادي دجلة النخيل','20:00')])]),
 'u10g':(P4,'U10 girls',[
  ('م.ش الجزيرة',None,[('م.ش الجزيرة','مصر للبترول','08:30','1'),('الغابة','جرين هيلز','09:30','1'),('الأهلي','الجزيرة','10:30','1')]),
  ('وادي دجلة النخيل',None,[('م.ش التجمع الأول','الصفوة','09:00','1'),('وادي دجلة النخيل','رويال','09:00','2'),('الزهور (التجمع)','ريباوند (ب)','10:00','1'),('ريباوند (أ)','وادي دجلة المعادي','10:00','2')]),
  ('الزهور',None,[('هليوبوليس الشروق (أ)','التجمع هايتس','08:30','1'),('مدينة نصر','وادي دجلة شيراتون','08:30','2'),('الزهور','زد','08:30','3'),('كود','الشمس','09:30','1'),('هليوبوليس الشروق (ب)','النصر','09:30','2'),('هليوبوليس','زد','09:30','3')])]),
 'u10b':(P4,'U10 boys',[
  ('مدينة نصر',None,[('الزهور (التجمع)','مدينة نصر','09:00','1'),('م.ش الشمارقة','وادي دجلة شيراتون','09:00','2'),('وادي دجلة المعادي','العبور','10:30','1'),('الجزيرة','وادي دجلة النخيل','10:30','2')]),
  ('الشمس',None,[('الطيران','الزهور','09:00','1'),('الأهلي','م.ش الجزيرة','09:00','2'),('بتروجيت','زد','09:00','3'),('ريباوند','الشمس','10:30','1'),('هليوبوليس الشروق','كود','10:30','2'),('الأهلي','النصر','10:30','3')])]),
}
# venue lookup (region 2 hosts)
VEN = {N(n):i for i,n in cur.execute("select id,name_ar from venues where region_id=2 order by id desc")}
def venue(name):
    k = N(name)
    for kk in (k,): 
        if kk in VEN: return VEN[kk]
    return None

def tteams(tid):
    return {N(n):i for i,n in cur.execute("select t.id,t.name_ar from tournament_teams tt join teams t on t.id=tt.team_id where tt.tournament_id=?",(tid,))}
ALL = {}
for i,n,cid in cur.execute("select t.id,t.name_ar,t.club_id from teams t"):
    ALL.setdefault(N(n),[]).append(i)

INC = set(r[0] for r in cur.execute("select distinct team_id from tournament_teams where tournament_id between 17 and 21"))
LBL = {i:l for i,l in cur.execute("select id,squad_label from teams")}
def pick(k):
    c = ALL.get(k,[])
    c1=[x for x in c if x in INC]
    if c1: return min(c1)
    c2=[x for x in c if not LBL[x]]
    return min(c2) if c2 else None
NEWSQ = {'ريباوند (أ)':('ريباوند','أ'),'ريباوند (ب)':('ريباوند','ب')}
log=[]
if APPLY:
    # venue zad
    if not venue('زد'):
        cur.execute("insert into venues(name_ar,region_id) values('زد',2)"); VEN[N('زد')]=cur.lastrowid; log.append('new venue زد')
    # new tournaments
    for key,(code,nm) in {'u10g':('u10-girls','مباريات القاهرة تحت 10 (بنات) - مباريات فقط'),'u10b':('u10-boys','مباريات القاهرة تحت 10 (أولاد) - مباريات فقط')}.items():
        ag=cur.execute("select id from age_groups where code=?",(code,)).fetchone()[0]
        r=cur.execute("select id from tournaments where season_id=1 and region_id=2 and age_group_id=? and name_ar=?",(ag,nm)).fetchone()
        if r: tid=r[0]
        else:
            cur.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,2,?,1,?,'active')",(ag,nm)); tid=cur.lastrowid
            cur.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,0,'league')",(tid,'مباريات')); log.append('new tournament %s %s'%(tid,nm))
        C[tid]=C.pop(key)
        for k in list(C):
            pass
stage={t:cur.execute("select id from stages where tournament_id=? order by ordinal limit 1",(t,)).fetchone()[0] for t in C if isinstance(t,int)} if APPLY else {}
added={};skipped=[];newteams=[];missing=[]
for tid,(d,lab,venues) in list(C.items()):
    if not isinstance(tid,int):
        # dry-run for unmapped u10
        tt={}
    else:
        tt=tteams(tid)
    for vn,_,rows in venues:
        for r in rows:
            a,b,tm=r[0],r[1],r[2]; court=r[3] if len(r)>3 else None
            ids=[]
            for nm in (a,b):
                k=N(nm)
                if k in tt: x=tt[k]
                else:
                    x=pick(k)
                    if x is None and nm in NEWSQ and APPLY:
                        base,lb=NEWSQ[nm]; club=cur.execute("select club_id from teams where name_ar=? and squad_label is null limit 1",(base,)).fetchone()[0]
                        cur.execute("select id from teams where club_id=? and squad_label=?",(club,lb)); ex=cur.fetchone()
                        if ex: x=ex[0]
                        else:
                            n=cur.execute("select max(id) from teams").fetchone()[0]+1
                            cur.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,club,lb,nm,'TM-%05d'%n,'tm-%05d'%n)); x=n; newteams.append(nm)
                    if x is None: missing.append((lab,nm)); break
                    if APPLY and isinstance(tid,int) and not cur.execute("select 1 from tournament_teams where tournament_id=? and team_id=?",(tid,x)).fetchone():
                        cur.execute("insert into tournament_teams(tournament_id,team_id,status) values(?,?, 'participating')",(tid,x)); log.append('tt %s +%s'%(tid,nm))
                ids.append(x)
            if len(ids)<2: continue
            if not isinstance(tid,int): continue
            ex=cur.execute("select id from matches where tournament_id=? and match_date=? and status!='cancelled' and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",(tid,d,ids[0],ids[1],ids[1],ids[0])).fetchone()
            if ex: skipped.append((lab,a,b)); continue
            v=venue(vn)
            if APPLY:
                cur.execute("insert into matches(tournament_id,stage_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,status,notes) values(?,?,?,?,?,?,?,?,'scheduled',?)",(tid,stage[tid],d,tm,court,v,ids[0],ids[1],'بطاقة جدول منطقة القاهرة 2026/12'))
            added[lab]=added.get(lab,0)+1
if APPLY: db.commit()
print('ADDED',added,'SKIPPED',skipped,'MISSING',sorted(set(missing)),'NEWTEAMS',newteams,log)
