# -*- coding: utf-8 -*-
# Assign zones to unzoned clubs from DB evidence only: (a) other rows of the same club group (master code / exact normalized name) with a real zone, (b) the zone of the regional tournaments its teams play in. Unique evidence only; else stays unzoned.
import sqlite3,re,collections,en_names
db=sqlite3.connect('/tmp/central/multi_v3.db');db.row_factory=sqlite3.Row
def NK(x):
    x=en_names.N(x); x=re.sub(r'\(.*?\)','',x); x=re.sub(r'\b(ا|ب|1|2)$','',x.strip()); x=re.sub(r'\bال','',x); return re.sub(r'\s+',' ',x).strip()
G=collections.defaultdict(list)
for c in db.execute("select id,name_ar,region_id,master_club_code from clubs"): G[c['master_club_code'] or NK(c['name_ar'])].append(c)
log=[];left=[]
for k,m in G.items():
    ids=[c['id'] for c in m]
    un=[c for c in m if c['region_id'] in (None,8,13)]
    if not un: continue
    ev=collections.Counter(c['region_id'] for c in m if c['region_id'] not in (None,8,13))
    q=','.join('?'*len(ids))
    for r in db.execute("select tn.region_id from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id where t.club_id in (%s) and tn.season_id=1 and tn.region_id not in (8,13) and tn.region_id is not null"%q,ids): ev[r[0]]+=1
    if len(ev)==1:
        z=list(ev)[0]
        for c in un:
            if c['region_id']==13: continue  # universities keep their own pseudo-zone
            db.execute("update clubs set region_id=? where id=?",(z,c['id']));log.append((c['id'],c['name_ar'],c['region_id'],z))
    else:
        for c in un:
            if c['region_id']!=13: left.append((c['id'],c['name_ar'],dict(ev)))
db.commit()
print('assigned',len(log));[print(' ',x) for x in log]
print('left',len(left));[print(' ',x) for x in left]
open('/tmp/zone_changes.txt','a',encoding='utf8').write('\n2026-12-01 assign_zones (owner approval 3:20 PM, DB evidence only):\n'+'\n'.join(map(str,log))+'\n')
