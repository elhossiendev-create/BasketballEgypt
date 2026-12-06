# -*- coding: utf-8 -*-
# One-off official import: Giza zone document 2026-11-30, Nokhba (elite) league U18 boys 2026/2027.
# Source: official Giza zone PDF (9 teams, 2 groups, single round robin; semifinals 1A x 2B, 2A x 1B;
# final + 3rd place). Wednesdays 2026-12-02..30, 17:00/18:30, behind closed doors. Idempotent.
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
def one(q,p=()): return c.execute(q,p).fetchone()
if one("select 1 from tournaments where id=57"): print('already imported'); raise SystemExit
c.execute("insert into venues(id,name_ar,region_id,map_url) values(100,'التأمين أكتوبر',4,NULL)")
pass  # team 270 already exists: مصر للتأمين (ب) club 133
c.execute("insert into tournaments values(57,1,4,5,1,'منطقة الجيزة دوري النخبة ناشئين تحت 18 سنة','Giza Nokhba League U18 boys','2026-12-02',NULL,'active')")
c.execute("insert into stages values(127,57,'الدور التمهيدي',1,1,'league')")
c.execute("insert into stages values(128,57,'الدور قبل النهائي',2,0,'knockout')")
c.execute("insert into stages values(129,57,'الدور النهائي',3,0,'knockout')")
c.execute("insert into groups values(224,127,'المجموعة الأولى',1,1)")
c.execute("insert into groups values(225,127,'المجموعة الثانية',2,1)")
ZAY,SHT,HAD,SAI,MIN=220,245,217,268,211
BANK,OCTB,NADI,MISR=221,259,222,270
V={'sh':90,'min':78,'sai':88,'had':91,'zay':83,'bank':84,'oct':79,'mis':100}
M=[
 # group 1
 ('2026-12-02','17:00',ZAY,SHT,V['sh'],224,1),('2026-12-02','18:30',SAI,HAD,V['sh'],224,1),
 ('2026-12-09','17:00',SAI,MIN,V['min'],224,2),('2026-12-09','18:30',HAD,SHT,V['min'],224,2),
 ('2026-12-16','17:00',SHT,SAI,V['sai'],224,3),('2026-12-16','18:30',MIN,ZAY,V['sai'],224,3),
 ('2026-12-23','17:00',MIN,HAD,V['had'],224,4),('2026-12-23','18:30',ZAY,SAI,V['had'],224,4),
 ('2026-12-30','17:00',HAD,ZAY,V['zay'],224,5),('2026-12-30','18:30',SHT,MIN,V['zay'],224,5),
 # group 2
 ('2026-12-09','17:00',MISR,BANK,V['bank'],225,1),('2026-12-09','18:30',NADI,OCTB,V['bank'],225,1),
 ('2026-12-16','17:00',OCTB,MISR,V['oct'],225,2),('2026-12-16','18:30',NADI,BANK,V['oct'],225,2),
 ('2026-12-23','17:00',MISR,NADI,V['mis'],225,3),('2026-12-23','18:30',OCTB,BANK,V['mis'],225,3),
]
mid=2908
for d,t,a,b,v,g,r in M:
    c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,slot_a,slot_b,score_a,score_b,status,is_walkover,result_missing,version,round_no,match_no,notes)
      values(?,?,?,?,?,?,NULL,?,?,?,NULL,NULL,NULL,NULL,'scheduled',0,0,1,?,?,NULL)""",
      (mid,57,127,g,d,t,v,a,b,r,mid-2907))
    mid+=1
c.commit()
print('imported: tournament 57, stages 127-129, groups 224-225, matches 2908-2923, team 339, venue 100')
