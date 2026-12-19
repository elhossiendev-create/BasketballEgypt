# -*- coding: utf-8 -*-
"""Record the Giza U18 boys final (17 Dec 2026) from the zone poster, into a «الدور النهائي» stage.
Orientation must be decided by the owner: the poster places each score beside its team name.
  --orientation a  => صيد الدقي 88 – 63 البطل الأولمبي   and  6 أكتوبر 63 – 73 الزمالك
  --orientation b  => البطل الأولمبي 88 – 63 صيد الدقي   and  الزمالك 63 – 73 6 أكتوبر
Usage: giza_u18_final_2026_12_17.py [--orientation a|b] [--dry]
"""
import sqlite3,sys
DB='/tmp/central/multi_v3.db'
o='a'; dry=False
for i,a in enumerate(sys.argv):
    if a=='--orientation': o=sys.argv[i+1]
    if a=='--dry': dry=True
T=38  # منطقة الجيزة ناشئين تحت 18 سنة
SRC='بوستر منطقة الجيزة الرسمي (GizaBBZone) — نتائج مباريات الخميس ١٧ ديسمبر ٢٠٢٦، الدور النهائي (حالة حسن مصطفى الفرعية).'
c=sqlite3.connect(DB)
st=c.execute("select id from stages where tournament_id=? and name_ar='الدور النهائي'",(T,)).fetchone()
if st: S=st[0]
else:
    S=c.execute("select max(id)+1 from stages").fetchone()[0]
    if not dry: c.execute("insert into stages(id,tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?, 'الدور النهائي', 90, 0, 'knockout')",(S,T))
print('stage',S)
SAD=289; BAL=213; ZAM=209; OCT=207   # صيد الدقي، البطل الأولمبي، الزمالك، 6 أكتوبر
rows=[(SAD,88,BAL,63),(OCT,63,ZAM,73)] if o=='a' else [(BAL,88,SAD,63),(ZAM,63,OCT,73)]
n=c.execute("select max(id) from matches").fetchone()[0]
ids=[]
for a,sa,b,sb in rows:
    n+=1; ids.append(n)
    print(n,'team',a,sa,'-',sb,'team',b)
    if not dry:
        c.execute("""insert into matches(id,tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,score_a,score_b,status,version,notes,venue_id)
          values(?,?,?,'2026-12-17',NULL,?,?,?,?, 'finished',1,?,NULL)""",(n,T,S,a,b,sa,sb,SRC))
if not dry: c.commit(); print('inserted',ids)
