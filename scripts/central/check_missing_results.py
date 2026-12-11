# -*- coding: utf-8 -*-
"""Nightly missing-results watch (owner duty via Main, 2026-12-11).
Excluded per owner decision 2026-12-11: الشرقية and قنا region competitions that publish fixtures only
(no results source) - they are not counted as missing results.
Compares per competition+stage recorded results against the previous snapshot and
prints only what changed. Silent when nothing changed.
Usage: python3 check_missing_results.py [--reset]
"""
import sqlite3, json, os, sys
DB='/tmp/central/multi_v3.db'
SNAP='/tmp/central/missing_snapshot.json'
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
rows=list(c.execute("""
 select t.id tid, t.name_ar tn, s.id sid, s.name_ar sn,
        count(m.id) total,
        sum(case when m.score_a is not null and m.score_b is not null then 1 else 0 end) scored,
        sum(case when m.status='finished' and (m.score_a is null or m.score_b is null) then 1 else 0 end) missing,
        sum(case when m.status='scheduled' then 1 else 0 end) upcoming,
        sum(case when m.status='scheduled' and m.match_date is not null
                  and date(m.match_date) < date('now','-1 day') then 1 else 0 end) overdue
 from tournaments t
 join age_groups a on a.id=t.age_group_id
 join matches m on m.tournament_id=t.id and (m.status is null or m.status<>'cancelled')
 join stages s on s.id=m.stage_id
 where a.results_allowed=1 and t.name_ar not like '%مهرجان%'
   and t.id not in (select id from tournaments where name_ar like '%الشرقية%' or name_ar like '%قنا%')
 group by t.id, s.id
 having count(m.id)>0
"""))
cur={}
for r in rows:
    k='%s|%s'%(r['tid'],r['sid'])
    cur[k]={'tn':r['tn'],'sn':r['sn'],'total':r['total'],'scored':r['scored'] or 0,'missing':r['missing'] or 0,
            'upcoming':r['upcoming'] or 0,'overdue':r['overdue'] or 0}
if '--reset' in sys.argv or not os.path.exists(SNAP):
    json.dump(cur, open(SNAP,'w'), ensure_ascii=False, indent=0)
    print('baseline written: %d competition-stages' % len(cur)); sys.exit(0)
old=json.load(open(SNAP))
changes=[]
for k,v in cur.items():
    o=old.get(k)
    if o is None:
        if v['scored']>0: changes.append('NEW STAGE %s — %s: %d/%d بنتيجة'%(v['tn'],v['sn'],v['scored'],v['total']))
        continue
    o_over=o.get('overdue',0)
    if v['scored']>o['scored'] or v['missing']<o['missing'] or v['overdue']!=o_over:
        d=v['scored']-o['scored']; m=o['missing']-v['missing']
        line='%s — %s: +%d نتيجة، الناقص %d→%d (من %d)'%(v['tn'],v['sn'],d,o['missing'],v['missing'],v['total'])
        if v['overdue']!=o_over:
            line+='، مباريات عدّى موعدها ولسه مجدولة: %d→%d'%(o_over,v['overdue'])
        changes.append(line)
json.dump(cur, open(SNAP,'w'), ensure_ascii=False, indent=0)
if changes:
    print('CHANGED %d'%len(changes))
    for x in changes: print(x)
else:
    print('new count 0')
