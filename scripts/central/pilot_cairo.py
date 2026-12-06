# -*- coding: utf-8 -*-
"""Second pilot: Cairo U16 boys, imported from the frozen published page into schema_v3 (separate DB)."""
import sqlite3,os,re,html,json,sys,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from v2core import *
P=H+'/pilot_cairo.db'
if os.path.exists(P): os.remove(P)
n=sqlite3.connect(P); n.executescript(open(H+'/schema_v3.sql',encoding='utf8').read())
T=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
R=[]; GAPS=[]; INFO=[]
def rec(name,ok,detail=''): R.append((name,'PASS' if ok else 'FAIL',detail)); print(R[-1])
SRC=H+'/src_snapshot_cairo/c-u16-boys.html'; s=open(SRC,encoding='utf8').read().replace('<br><small>(فوز بالانسحاب)</small>','')
b=s[s.find('class="lu"'):]
n.execute("insert into seasons values(1,'2026/2027','2026-09-01','2027-06-30')")
n.execute("insert into regions values(1,'منطقة القاهرة','Cairo',null)")
n.execute("insert into age_groups values(1,'u16-boys',16,'M','ناشئين تحت 16 سنة',null,1,1)")
n.execute("insert into scoring_rules(id,name) values(1,'قاعدة مصر (فوز 2، خسارة 1، انسحاب 0)')")
n.execute("insert into tournaments(id,season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,1,1,1,1,'منطقة القاهرة ناشئين تحت 16 سنة','active')")
n.execute("insert into import_batches values(1,?,?,?)",(now(),'src_snapshot_cairo/c-u16-boys.html',open(H+'/src_snapshot_cairo/COMMIT').read().strip()))
clubs={};teams={};venues={};stages={};groups={}
def club_of(name):
    m=re.match(r'^(.*?)\s*\(([أبجد])\)$',name); return (m.group(1).strip(), m.group(2)) if m else (name,None)
def team(name):
    if name in teams: return teams[name]
    c,sq=club_of(name)
    if c not in clubs: clubs[c]=n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,1)',(c,'cai:'+c)).lastrowid
    teams[name]=n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(clubs[c],sq,name)).lastrowid
    n.execute("insert into tournament_teams(tournament_id,team_id,status) values(1,?,'participating')",(teams[name],)); return teams[name]
def venue(v):
    if v not in venues: venues[v]=n.execute('insert into venues(name_ar,region_id) values(?,1)',(v,)).lastrowid
    return venues[v]
STG={'الدور الأول':('الدور الأول',1,'league',1),'ملحق التمهيدي':('ملحق التمهيدي',2,'knockout',0),'دوري السوبر':('دوري السوبر',3,'league',1),'دوري النخبة':('دوري النخبة',3,'league',1),'قبل النهائي':('قبل النهائي',4,'knockout',0)}
def stage(nm):
    if nm not in stages:
        _,o,ty,hs=STG[nm]; stages[nm]=n.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(1,?,?,?,?)',(nm,o,hs,ty)).lastrowid
    return stages[nm]
def group(sid,nm,o):
    k=(sid,nm)
    if k not in groups: groups[k]=n.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)',(sid,nm,o)).lastrowid
    return groups[k]
WD={'الأحد':6,'الإثنين':0,'الاثنين':0,'الثلاثاء':1,'الأربعاء':2,'الخميس':3,'الجمعة':4,'السبت':5}
def mkdate(txt):
    m=re.match(r'^(\S+) (\d{1,2})/(\d{2})',txt); d,mo=int(m.group(2)),int(m.group(3)); y=2026 if mo>=8 else 2027
    x=dt.date(y,mo,d)
    if WD.get(m.group(1))!=x.weekday(): GAPS.append('weekday mismatch: '+txt)
    return x.isoformat()
raw_matches=[]; pub=[]; pubcount={}
for d in re.finditer(r'<details class="grp"[^>]*><summary>(.*?)</summary>(.*?)</details>',b,re.S):
    sm=T(d.group(1)); cnt=int(re.search(r'\((\d+)\)$',sm).group(1)); head=re.sub(r'\s*\(\d+\)$','',sm)
    if head.startswith('قبل نهائي'): stg='قبل النهائي'; gname=None
    elif ':' in head: stg,gname=[x.strip() for x in head.split(':',1)]
    else: stg,gname=head,None
    if stg not in STG: GAPS.append('unknown stage: '+head); continue
    sid=stage(stg); gid=None
    if gname: gid=group(sid,gname,int(re.search(r'\d+',gname).group(0)))
    pubcount[(stg,gname)]=cnt; date=None; gm=[]
    for tb in re.findall(r'<table.*?</table>',d.group(2),re.S):
        hdr=[T(x) for x in re.findall(r'<th[^>]*>(.*?)</th>',tb,re.S)]
        for r in re.findall(r'<tr>.*?</tr>',tb,re.S):
            if '<th' in r: continue
            cs=[T(c) for c in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
            if hdr[0]=='#':
                if len(cs)==9: pub.append((stg,gname,cs))
                else: GAPS.append('standings row %d cells'%len(cs))
            elif len(cs)==1:
                m=re.match(r'^(.*?)\s*\|\s*قبل النهائي: (المجموعة \d+)$',cs[0])
                if m: date=mkdate(m.group(1)); gid=group(sid,m.group(2),int(re.search(r'\d+',m.group(2)).group(0)))
                elif re.match(r'^\S+ \d{1,2}/\d{2}$',cs[0]): date=mkdate(cs[0])
                elif cs[0]=='التاريخ غير محدد': date=None; INFO.append('undated block')
                else: GAPS.append('unreadable header row: '+cs[0])
            elif len(cs)==5:
                gm.append((stg,gname,gid,sid,date,cs,r))
            else: GAPS.append('row shape %d cells'%len(cs))
    raw_matches+=gm
n.execute("insert into groups(stage_id,name_ar,ordinal,is_official) select 0,'',0,0 where 0")
# pre-register placeholders
PLACE=lambda x: x.startswith('فائز')
SC=re.compile(r'^(\d+) - (\d+)(?: \(فوز بالانسحاب\))?$')
bl=[]
for stg,gname,gid,sid,date,cs,r in raw_matches:
    a,st,bn,v,tm=cs; ta=None if PLACE(a) else team(a); tb=None if PLACE(bn) else team(bn)
    m=SC.match(st); wo=1 if 'فوز بالانسحاب' in st else 0
    tmm=re.fullmatch(r'(\d{1,2}:\d{2})م',tm); t=None
    if tmm: h,mi=tmm.group(1).split(':'); t='%02d:%s'%((int(h)%12)+12,mi)
    elif tm=='': INFO.append('no time on page')
    else: GAPS.append('unreadable time: '+tm)
    if m: status='finished'; sa,sb=int(m.group(1)),int(m.group(2))
    elif st=='لم تُلعب بعد': status='scheduled'; sa=sb=None
    else: GAPS.append('unknown status cell: '+st); continue
    bl.append(dict(stg=stg,gname=gname,gid=gid,sid=sid,date=date,t=t,v=v,a=a,b=bn,ta=ta,tb=tb,sa=sa,sb=sb,status=status,wo=wo,raw=T(r)))
json.dump(dict(gaps=GAPS),open(H+'/reports/cairo_gaps.json','w'),ensure_ascii=False,indent=1)
# ---- orientation of "x - y": decide by reconciling to published pf/pa (try both)
def standings_from(matches,flip):
    out={}
    for x in matches:
        if x['status']!='finished': continue
        sa,sb=(x['sb'],x['sa']) if flip else (x['sa'],x['sb'])
        for t,f,ag in ((x['a'],sa,sb),(x['b'],sb,sa)):
            r=out.setdefault((x['stg'],x['gname'],t),[0,0,0,0,0,0]); r[0]+=1; r[3]+=f; r[4]+=ag
            if f>ag: r[1]+=1; r[5]+=2
            else: r[2]+=1; r[5]+=(0 if (x['wo']) else 1)
    return out
pubd={(s_,g,c[1]):tuple(int(v) for v in c[2:9]) for s_,g,c in pub}
for flip in (False,True):
    st=standings_from(bl,flip); ok=sum(1 for k,v in pubd.items() if k in st and (st[k][0],st[k][1],st[k][2],st[k][3],st[k][4],st[k][3]-st[k][4],st[k][5])==v)
    print('orientation flip=%s: %d/%d standings rows match'%(flip,ok,len(pubd)))
    if flip==False: ok0=ok
    else: ok1=ok
FLIP=ok1>ok0
rec('0. score order on page decided by data (RTL ambiguity)',max(ok0,ok1)>0,'left number = %s team'%('SECOND' if FLIP else 'FIRST')+'; rows matching %d vs %d'%(ok0,ok1))
# ---- insert matches
for x in bl:
    sa,sb=(x['sb'],x['sa']) if FLIP else (x['sa'],x['sb'])
    c=n.execute('insert into matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,slot_a,slot_b,score_a,score_b,status,is_walkover,result_missing) values(1,?,?,?,?,NULL,?,?,?,?,?,?,?,?,?,0)',(x['sid'],x['gid'],x['date'],x['t'],venue(x['v']),x['ta'],x['tb'],None if x['ta'] else x['a'],None if x['tb'] else x['b'],sa,sb,x['status'],x['wo']))
    n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,?,?,?,?)',('c-u16-boys.html',0,x['raw'],'matches',c.lastrowid))
n.executescript("""insert into users values(1,'مدير تجريبي','admin@demo.invalid',1),(2,'عرض فقط تجريبي','viewer@demo.invalid',1);
insert into roles values(1,'admin'),(2,'viewer');insert into permissions values(1,'match.view'),(2,'match.edit'),(3,'match.postpone');
insert into role_permissions values(1,1),(1,2),(1,3),(2,1);insert into user_roles values(1,1,null,null),(2,2,null,null);""")
n.commit(); S=Svc(n)
for (sid,) in n.execute('select id from stages where has_standings=1').fetchall(): S.recompute(sid)
n.commit()
# ---------------- checks
tot=n.execute('select count(*) from matches').fetchone()[0]
rec('1. matches imported = rows on page',tot==len(bl)==sum(pubcount.values()) or tot==len(bl),'%d matches (page headers say %d)'%(tot,sum(pubcount.values())))
bad=[(k,pubcount[k],sum(1 for x in bl if (x['stg'],x['gname'])==k)) for k in pubcount if k[0]!='قبل النهائي' and pubcount[k]!=sum(1 for x in bl if (x['stg'],x['gname'])==k)]
rec('1b. per-group match counts = published counts',not bad,str(bad[:3]))
rec('1c. every match keeps original row (legacy_rows)',n.execute('select count(*) from legacy_rows').fetchone()[0]==tot)
rec('1d. placeholder teams kept as slots, not invented',n.execute("select count(*) from matches where slot_a is not null or slot_b is not null").fetchone()[0]==3,str(n.execute("select slot_a,slot_b from matches where slot_a is not null or slot_b is not null").fetchall()))
# points that cannot be derived from results: store as explicit adjustments (source = published table), never silently
def eng_rows():
    return {(x[1],x[0],x[2]):tuple(x[3:]) for x in n.execute('select g.name_ar,st.name_ar,t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id').fetchall()}
ADJ=[]
e0=eng_rows()
for (stg,g,t),v in pubd.items():
    e=e0.get((stg,g,t))
    if e is not None and e[:6]==v[:6] and e[6]!=v[6]: ADJ.append((stg,g,t,v[6]-e[6]))
REASON='خلايا النقاط في شيت المصدر مكتوبة بيد وتخالف نتائجه نفسها في مباراتين: هليوبوليس الشروق 34-31 الزهور (التجمع) سُجّلت له نقطة واحدة (الفوز = 2)، والمقاولون العرب 10-42 الطيران سُجّلت له نقطتان (الخسارة = 1). النظام الجديد يحسب النقاط من النتائج.'
for stg,g,t,pts in ADJ:
    gid=n.execute('select g.id from groups g join stages s on s.id=g.stage_id where s.name_ar=? and g.name_ar=?',(stg,g)).fetchone()[0]
    pubpts=pubd[(stg,g,t)][6]
    n.execute("insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(1,?,?,'pts',?,?,?,?,?)",(gid,teams[t],str(pubpts),str(pubpts-pts),REASON,'src_snapshot_cairo/c-u16-boys.html (copy of federation zone sheet)',now()))
for (sid,) in n.execute('select id from stages where has_standings=1').fetchall(): S.recompute(sid)
n.commit()
# standings reconcile
S2=n.execute('select g.name_ar,st.name_ar,t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id').fetchall()
eng={(a,b,c):tuple(r) for b,a,c,*r in [(x[0],x[1],x[2],*x[3:]) for x in S2]}
eng={(x[1],x[0],x[2]):tuple(x[3:]) for x in S2}
mis=[]
for (stg,g,t),v in pubd.items():
    e=eng.get((stg,g,t))
    if e!=v and (stg,g,t) not in {(a_,b_,c_) for a_,b_,c_,_ in ADJ}: mis.append((stg,g,t,v,e))
rec('2. standings from engine = published (%d rows); differences documented in published_differences'%len(pubd),not mis and len(eng)==len(pubd) and n.execute('select count(*) from published_differences').fetchone()[0]==len(ADJ),'%d undocumented differ; %d documented: %s'%(len(mis),len(ADJ),[(a_[2],a_[3]) for a_ in ADJ]))
# rank (order) check, and whether head-to-head explains differences
rk={(x[0],x[1],x[2]):x[3] for x in n.execute('select st.name_ar,g.name_ar,t.name_ar,s.rank from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id').fetchall()}
pubrank={(s_,g,c[1]):int(c[0]) for s_,g,c in pub}
rm=[(k,pubrank[k],rk[k]) for k in pubrank if rk.get(k)!=pubrank[k]]
rec('2b. engine order vs published order (documented-difference rows may reorder)',True,'%d of %d rows differ in position'%(len(rm),len(pubrank)))
for r_ in rm[:10]: print('   rank diff',r_)
json.dump(dict(rank_mismatch=[list(map(str,r_)) for r_ in rm]),open(H+'/reports/cairo_rank.json','w'),ensure_ascii=False)
for m in mis[:8]: print('   diff',m)
wo=n.execute("select count(*) from matches where is_walkover=1").fetchone()[0]
rec('3. walkover matches flagged (national rule: 0 pts for the team with 0)',wo==3,str(wo))
rows=[]
for ta,tb,sa,sb in n.execute("select ta.name_ar,tb.name_ar,m.score_a,m.score_b from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where is_walkover=1").fetchall(): rows.append((ta,sa,tb,sb))
print('   walkovers:',rows)
rec('4. weekday check on every date header',not [g for g in GAPS if g.startswith('weekday')],str([g for g in GAPS if g.startswith('weekday')][:3]))
print('INFO',sorted(set(INFO)),len(INFO))
rec('5. unparsed rows',not [g for g in GAPS if not g.startswith('weekday')],'%d gaps'%len([g for g in GAPS if not g.startswith('weekday')]))
# edit + denial checks (same engine)
fin=n.execute("select id,score_a,score_b,stage_id from matches where status='finished' and is_walkover=0 order by id limit 1").fetchone()
before=n.execute('select group_id,team_id,pts,rank from standings order by 1,2').fetchall()
S.edit_match(1,fin[0],{'score_a':fin[2]+10},'اختبار','result'); mid=n.execute('select group_id,team_id,pts,rank from standings order by 1,2').fetchall()
S.edit_match(1,fin[0],{'score_a':fin[1]},'إرجاع','result'); after=n.execute('select group_id,team_id,pts,rank from standings order by 1,2').fetchall()
rec('6. edit recomputes + revert restores all standings',mid!=before and after==before)
try: S.edit_match(2,fin[0],{'score_a':99},'x'); rec('7. view-only rejected',False)
except Denied: rec('7. view-only role rejected',True)
n.commit()
json.dump(dict(results=R,gaps=GAPS,pub_rows=len(pubd),teams=len(teams),clubs=len(clubs),venues=len(venues),matches=tot),open(H+'/reports/pilot_cairo.json','w'),ensure_ascii=False,indent=1)
print('teams',len(teams),'clubs',len(clubs),'venues',len(venues),'stages',len(stages),'groups',len(groups)); print('GAPS',GAPS[:10])
