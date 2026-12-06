# -*- coding: utf-8 -*-
import sqlite3,os,json,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from v2core import *
H=os.path.dirname(os.path.abspath(__file__)); P=H+'/pilot_v3.db'
if os.path.exists(P): os.remove(P)
n=sqlite3.connect(P); n.executescript(open(H+'/schema_v3.sql',encoding='utf8').read())
o=sqlite3.connect(H+'/central.db'); CID='gz-u16-boys'; R=[]
def rec(name,ok,detail=''): R.append((name,'PASS' if ok else 'FAIL',detail)); print(R[-1])
n.execute("insert into seasons values(1,'2026/2027','2026-09-01','2027-06-30')")
n.execute("insert into regions values(1,'منطقة الجيزة','Giza',null)")
n.execute("insert into age_groups values(1,'u16-boys',16,'M','ناشئين تحت 16 سنة',null,1,1)")
n.execute("insert into scoring_rules(id,name) values(1,'قاعدة مصر (فوز 2، خسارة 1، انسحاب 0)')")
n.execute("insert into tournaments(id,season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,1,1,1,1,'منطقة الجيزة ناشئين تحت 16 سنة','active')")
n.execute("insert into stages(id,tournament_id,name_ar,ordinal,has_standings) values(1,1,'الدور التمهيدي',1,1)")
n.execute("insert into import_batches values(1,?,?,?)",(now(),'src_snapshot/p/z-gz-u16-boys.html',open(H+'/src_snapshot/COMMIT').read().strip()))
# clubs, teams used by this tournament
tm=o.execute("select team_a,team_b from matches where competition_id=?",(CID,)).fetchall(); tids=sorted({t for r in tm for t in r})
cl={}; te={}
for t in tids:
    _,club,sq=o.execute('select id,club_id,squad from teams where id=?',(t,)).fetchone()
    if club not in cl:
        nm=o.execute('select name_ar from clubs where id=?',(club,)).fetchone()[0]; cl[club]=n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,1)',(nm,club)).lastrowid
    te[t]=n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(cl[club],sq or None,o.execute('select name_ar from teams where id=?',(t,)).fetchone()[0])).lastrowid
for t in tids: n.execute("insert into tournament_teams(tournament_id,team_id,status) values(1,?,'participating')",(te[t],))
# estimated groups (connected components of teams who played each other)
par={}
def f(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
for a,b in tm: par[f(a)]=f(b)
comps={}
for t in tids: comps.setdefault(f(t),[]).append(t)
gid={}
for i,(k,v) in enumerate(sorted(comps.items(),key=lambda kv:(-len(kv[1]),kv[1][0]))):
    g=n.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(1,?,?,0)',('مجموعة %d (تقديرية)'%(i+1),i+1)).lastrowid
    for t in v: gid[t]=g; n.execute('insert into group_teams values(?,?)',(g,te[t]))
venues={}
for r in o.execute('select * from matches where competition_id=? order by match_date,id',(CID,)).fetchall():
    mid,_,_,d,t,court,ven,a,b,la,lb,sa,sb,st,rm,wo,page,row,raw=r
    if ven and ven not in venues: venues[ven]=n.execute('insert into venues(name_ar,region_id) values(?,1)',(ven,)).lastrowid
    c=n.execute('insert into matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing) values(1,1,?,?,?,?,?,?,?,?,?,?,?,?)',(gid[a],d,t,court,venues.get(ven),te[a],te[b],sa,sb,st,wo,rm))
    n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,?,?,?,?)',(page,row,raw,'matches',c.lastrowid))
# roles
n.executescript("""insert into users values(1,'مدير تجريبي','admin@demo.invalid',1),(2,'عرض فقط تجريبي','viewer@demo.invalid',1);
insert into roles values(1,'admin'),(2,'viewer');insert into permissions values(1,'match.view'),(2,'match.edit'),(3,'match.postpone');
insert into role_permissions values(1,1),(1,2),(1,3),(2,1);insert into user_roles values(1,1,null,null),(2,2,null,null);""")
n.commit(); S=Svc(n); S.recompute(1); n.commit()
if os.environ.get('SEED_ONLY'):
    import shutil; n.commit(); b=sqlite3.connect(H+'/pilot_v3_seed.db'); n.backup(b); b.close(); sys.exit(0)
# ---- reconcile
cnt=n.execute('select count(*) from matches').fetchone()[0]; rec('1. imported matches = central.db (30)',cnt==o.execute('select count(*) from matches where competition_id=?',(CID,)).fetchone()[0],str(cnt))
rec('1b. every match has its original row kept (legacy_rows)',n.execute('select count(*) from legacy_rows').fetchone()[0]==cnt)
rec('1c. status/score/date identical to source',all(tuple(x)==tuple(y) for x,y in zip(n.execute("select m.match_date,m.score_a,m.score_b,m.status,m.is_walkover from matches m order by m.id").fetchall(),o.execute('select match_date,score_a,score_b,status,walkover from matches where competition_id=? order by match_date,id',(CID,)).fetchall())) )
pub=o.execute('select team_name,p,w,l,pf,pa,diff,pts from standings_published where competition_id=?',(CID,)).fetchall()
lab={}
for a,b,la,lb in o.execute('select team_a,team_b,team_a_label,team_b_label from matches where competition_id=?',(CID,)): lab[la]=te[a]; lab[lb]=te[b]
bad=0
for nm,p,w,l,pf,pa,df,pts in pub:
    r=n.execute('select played,wins,losses,pf,pa,diff,pts from standings where team_id=?',(lab[nm],)).fetchone()
    if r is None or tuple(r)!=(p,w,l,pf,pa,df,pts): bad+=1; print('  diff',nm,r,(p,w,l,pf,pa,df,pts))
rec('2. standings from engine = published (%d rows)'%len(pub),bad==0 and len(pub)==n.execute('select count(*) from standings').fetchone()[0],'%d differ'%bad)
def top(): return n.execute('select t.name_ar,s.rank,s.pts,s.played,s.diff from standings s join teams t on t.id=s.team_id order by s.group_id,s.rank').fetchall()
before=top()
# ---- edits
pp=n.execute("select id from matches where status='postponed'").fetchone()[0]; m0=S.match(pp)
S.edit_match(1,pp,{'match_date':'2026-11-30','match_time':'17:00','status':'scheduled'},'تحديد موعد جديد للمباراة المؤجلة','edit')
S.edit_match(1,pp,{'match_date':None,'match_time':None,'status':'postponed'},'تأجيل مرة ثانية','postpone')
h=n.execute('select count(*) from match_history where match_id=?',(pp,)).fetchone()[0]; rec('3. reschedule + postpone logged with user, before and after',h==2 and S.match(pp)['status']=='postponed' and S.match(pp)['version']==3,'history rows=%d, version=%d'%(h,S.match(pp)['version']))
fin=n.execute("select id,score_a,score_b,team_a_id,team_b_id from matches where status='finished' and is_walkover=0 order by id limit 1").fetchone()
ta=n.execute('select t.name_ar from teams t where id=?',(fin[3],)).fetchone()[0]; tb=n.execute('select name_ar from teams where id=?',(fin[4],)).fetchone()[0]
S.edit_match(1,fin[0],{'score_a':fin[2]+10,'score_b':fin[1]-0 if False else fin[2]},'تصحيح نتيجة (اختبار)','result')
after=top(); da={x[0]:x for x in after}; ch=[(x,da[x[0]]) for x in before if da[x[0]]!=x]
rec('4. score edit recomputes standings automatically',len(ch)>0,'%d standings rows changed; match %s vs %s: %d-%d -> %d-%d'%(len(ch),ta,tb,fin[1],fin[2],fin[2]+10,fin[2]))
S.edit_match(1,fin[0],{'score_a':fin[1],'score_b':fin[2]},'إرجاع النتيجة الأصلية بعد الاختبار','result')
rec('4b. reverting restores the published standings exactly',top()==before)
try: S.edit_match(2,fin[0],{'score_a':99},'محاولة بدون صلاحية'); rec('5. view-only role rejected',False)
except Denied as e: rec('5. view-only role rejected on edit',True,str(e))
try: S.edit_match(2,pp,{'status':'scheduled'},'x','postpone'); rec('5b. view-only role rejected on postpone',False)
except Denied as e: rec('5b. view-only role rejected on postpone',True,str(e))
rec('5c. match unchanged by the rejected attempts',S.match(fin[0])['score_a']==fin[1])
rec('6. audit log has before/after + the 2 denied attempts',n.execute("select count(*) from audit_log where action like 'denied%'").fetchone()[0]==2 and n.execute("select count(*) from audit_log where action='update' and before_json is not null and after_json is not null").fetchone()[0]==4,'audit rows=%d'%n.execute('select count(*) from audit_log').fetchone()[0])
n.commit()
json.dump(dict(results=R,before=before,after=after,changed=ch),open(H+'/reports/pilot_v3.json','w'),ensure_ascii=False,indent=1)
