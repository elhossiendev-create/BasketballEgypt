# Verified results only (posters 2026-12-02..04). Idempotent. Approved by user via Main 2026-12-04 10:39.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
def one(q,*a):
    r=c.execute(q,a).fetchone(); return r[0] if r else None
def stage(t,name,ordn,typ='league',st=0):
    return one("select id from stages where tournament_id=? and name_ar=?",t,name) or c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)",(t,name,ordn,st,typ)).lastrowid
def venue(name,reg):
    return one("select id from venues where name_ar=?",name) or c.execute("insert into venues(name_ar,region_id) values(?,?)",(name,reg)).lastrowid
def match(t,s,d,tm,v,a,b,sa,sb,note,miss=0):
    if c.execute("select 1 from matches where tournament_id=? and stage_id=? and match_date=? and team_a_id=? and team_b_id=?",(t,s,d,a,b)).fetchone(): return 0
    st='finished' if sa is not None else 'scheduled'
    n=one("select coalesce(max(match_no),0)+1 from matches where stage_id=?",s)
    c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,score_a,score_b,status,result_missing,round_no,match_no,notes) values(?,?,?,?,?,?,?,?,?,?,?,1,?,?)",(t,s,d,tm,v,a,b,sa,sb,st,miss,n,note)); return 1
n=0
# Cairo U16 girls, second round, 2026-12-04 (posters of the Cairo zone). 06:00/07:30 on the poster = evening slots (18:00/19:30) like the 3 Dec round.
T=7;S=stage(T,'الدور الثاني',6)
src='المصدر: نتائج منطقة القاهرة لكرة السلة (الدور الثاني) 4 ديسمبر 2026'
VN,VZ,VS,VM=12,24,10,4
for a,b,sa,sb,tm,v in [(11,96,46,37,'18:00',VN),(6,12,54,33,'19:30',VN),(26,65,65,44,'18:00',VZ),(16,45,34,48,'19:30',VZ),
 (1,181,66,18,'18:00',VS),(10,17,34,43,'19:30',VS),(3,98,62,23,'18:00',VM),(5,124,46,49,'19:30',VM)]:
    pass
M=[(103,96,46,37,'18:00',VN),(102,140,54,33,'19:30',VN),(107,129,65,44,'18:00',VZ),(89,165,34,48,'19:30',VZ),
 (101,133,66,18,'18:00',VS),(94,17,34,43,'19:30',VS),(3,98,62,23,'18:00',VM),(5,124,46,49,'19:30',VM)]
# sanity: team names
for i,(a,b,sa,sb,tm,v) in enumerate(M,1):
    n+=match(T,S,'2026-12-04',tm,v,a,b,sa,sb,src)
print('cairo',n)
# Beheira U16 girls preliminary
T=37;S=stage(T,'الدور التمهيدي',1)
raya_b=one("select id from teams where club_id=151 and squad_label='ب'") or c.execute("insert into teams(club_id,squad_label,name_ar,team_code,slug) values(151,'ب','راية (ب)',null,null)").lastrowid
b0=n
s2='المصدر: منشور فرع البحيرة لكرة السلة، '
n+=match(T,S,'2026-12-02',None,None,256,raya_b,27,7,s2+'الدور التمهيدي')  # team 256 = م ش رشيد
n+=match(T,S,'2026-12-03',None,None,235,237,35,29,s2+'الدور التمهيدي')
n+=match(T,S,'2026-12-03',None,None,237,236,None,None,s2+'فاز ألعاب دمنهور، والنتيجة التفصيلية غير معلنة',1)
print('beheira',n-b0,'raya_b',raya_b)
# Gharbia U16 boys final round
r=one("select id from tournaments where region_id=9 and age_group_id=3")
T=r or c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,9,3,1,'منطقة الغربية ناشئين تحت 16 سنة','active')").lastrowid
S=stage(T,'الدور النهائي',1)
bal=one("select team_a_id from matches where tournament_id=112 and team_a_id in (293,338) union select team_b_id from matches where tournament_id=112 and team_b_id in (293,338)") or 293
b0=n
s3='المصدر: منشور فرع الغربية لكرة السلة، '
n+=match(T,S,'2026-12-03','20:00',venue('ملعب مركز شباب كفر الزيات',9),606,335,34,18,s3+'الدور النهائي')
n+=match(T,S,'2026-12-03','20:00',venue('ملعب غزل المحلة',9),bal,308,35,22,s3+'الدور النهائي')
print('gharbia',n-b0,'tournament',T,'balad team',bal)
c.commit()
for t in (7,37,T): print(t,c.execute("select count(*) from matches where tournament_id=? and stage_id in (select id from stages where name_ar in ('الدور الثاني','الدور التمهيدي','الدور النهائي'))",(t,)).fetchone())
