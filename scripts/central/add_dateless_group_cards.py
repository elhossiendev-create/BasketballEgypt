# -*- coding: utf-8 -*-
"""Append match cards for dateless matches to their group pages p/g-<id>.html (owner via Main 2026-12-14).
Existing cards are left untouched; the date on the new cards reads «التاريخ يُعلن لاحقاً»."""
import sqlite3,sys,os,re,importlib.util
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
ids=[int(x) for x in sys.argv[2:]]
spec=importlib.util.spec_from_file_location('mc','/tmp/central/match_card.py'); MC=importlib.util.module_from_spec(spec); spec.loader.exec_module(MC)
spec2=importlib.util.spec_from_file_location('tl','/tmp/central/team_link.py'); TL=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(TL)
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
q="""select m.id,m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,ta.name_ar na,tb.name_ar nb,ta.id ia,tb.id ib,m.group_id gid,m.tournament_id tid,m.stage_id sid,
 v.name_ar vn,v.map_url vmu from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
 left join venues v on v.id=m.venue_id where m.id in (%s) order by m.group_id,m.id"""%','.join(str(i) for i in ids)
rows=db.execute(q).fetchall()
RA={r[0]:r[1] for r in db.execute("select t.id,a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id")}
TN={r[0]:r[1] for r in db.execute("select id,name_ar from tournaments")}
STN={r[0]:r[1] for r in db.execute("select id,name_ar from stages")}
byg={}
for r in rows:
    if r['gid'] is None: continue
    byg.setdefault(r['gid'],[]).append(r)
added=0
for gid,ms in byg.items():
    f=os.path.join(ROOT,'p','g-%d.html'%gid)
    if not os.path.exists(f): continue
    s=open(f,encoding='utf8').read()
    new=[]
    for r in ms:
        if 'm-%d.html'%r['id'] in s: continue
        tid=r['tid']; ra=RA.get(tid,1)
        if not ra and r['st']=='finished': continue
        tourn=TN.get(tid,'')
        lab=MC.label_for(tid,r['sid']) if hasattr(MC,'label_for') else tourn
        lab=tourn+' | التاريخ يُعلن لاحقاً'
        sc=(r['sa'],r['sb'],bool(r['wo'])) if (r['st']=='finished' and ra and r['sa'] is not None) else None
        new.append(MC.card(lab,'',r['tm'],r['na'],TL.get(ROOT,tid,r['ia']),r['nb'],TL.get(ROOT,tid,r['ib']),r['vn'],r['vmu'],r['st']=='postponed',pref='',score=sc,mid=r['id'],tids=(r['ia'],r['ib'])))
    if not new: continue
    marker='<p><a href="matches.html">كل المباريات</a></p>'
    i=s.find(marker)
    if i<0: print('no marker g-%d'%gid); continue
    if '<h2>المباريات</h2>' not in s:
        s=s[:i]+'<h2>المباريات</h2>'+''.join(new)+s[i:]
    else:
        s=s[:i]+''.join(new)+s[i:]
    open(f,'w',encoding='utf8').write(s); added+=len(new)
    print('g-%d +%d'%(gid,len(new)))
print('cards added',added,'groups',len(byg))
