# -*- coding: utf-8 -*-
"""Load Cairo (8 youth tournaments) and Alexandria (8) from the frozen published pages into schema_v3 (separate DB multi_v3.db).
Reads src_snapshot_regions/ only. Nothing is guessed: unreadable rows go to GAPS."""
import sqlite3,os,re,html,json,sys,glob,collections,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from v2core import *
P=H+'/multi_v3.db'; SRC=H+'/src_snapshot_regions/'
if os.path.exists(P): os.remove(P)
n=sqlite3.connect(P); n.executescript(open(H+'/schema_v3.sql',encoding='utf8').read())
T=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
GAPS=[];CARRY=[]; INFO=collections.Counter(); REP=[]
n.execute("insert into seasons values(1,'2026/2027','2026-09-01','2027-06-30')")
n.execute("insert into regions values(2,'القاهرة','Cairo',null),(3,'الإسكندرية','Alexandria',null)")
n.execute("insert into scoring_rules(id,name) values(1,'قاعدة مصر (فوز 2، خسارة 1، انسحاب 0)')")
TB=os.environ.get('ALX_TB')
if TB: n.execute("insert into scoring_rules(id,name,tiebreak_order) values(2,'قاعدة مصر - الإسكندرية',?)",(TB,))
n.execute("insert into import_batches values(1,?,?,?)",(now(),'src_snapshot_regions/',open(H+'/src_snapshot_regions/COMMIT').read().strip()))
n.executescript("""insert into users values(1,'مدير تجريبي','admin@demo.invalid',1),(2,'عرض فقط تجريبي','viewer@demo.invalid',1);
insert into roles values(1,'admin'),(2,'viewer');insert into permissions values(1,'match.view'),(2,'match.edit'),(3,'match.postpone'),(4,'backup.export');
insert into role_permissions values(1,1),(1,2),(1,3),(1,4),(2,1);insert into user_roles values(1,1,null,null),(2,2,null,null);""")
WD={'الأحد':6,'الإثنين':0,'الاثنين':0,'الثلاثاء':1,'الأربعاء':2,'الخميس':3,'الجمعة':4,'السبت':5}
def mkdate(txt,where):
    m=re.match(r'^(\S+) (\d{1,2})/(\d{1,2})$',txt); d,mo=int(m.group(2)),int(m.group(3)); y=2026 if mo>=8 else 2027
    x=dt.date(y,mo,d)
    if WD.get(m.group(1))!=x.weekday(): GAPS.append('%s: weekday mismatch %s'%(where,txt))
    return x.isoformat()
SC=re.compile(r'^(\d+) - (\d+)(?: \(فوز بالانسحاب\))?$')
PLACE=('فائز','الفائز','خاسر','أول','الأول','ثاني','الثاني','ثالث')
def is_slot(x): return x.split(' ')[0] in PLACE and len(x.split(' '))>=2
def club_of(name,alex):
    m=re.match(r'^(.*?)\s*\(([أبجد])\)$',name) or (re.match(r'^(.*\S)\s+([أبجد])$',name) if alex else None)
    return (m.group(1).strip(),m.group(2)) if m else (name,None)
# ---------------- page parsing
def parse_page(fn,where):
    s=open(fn,encoding='utf8').read(); b=s[s.find('class="lu"'):]; out=[]
    for pi,d in enumerate(re.finditer(r'<details class="grp"[^>]*><summary>(.*?)</summary>(.*?)</details>',b,re.S)):
        head=T(d.group(1)); cm=re.search(r'\((\d+)\)$',head); cnt=int(cm.group(1)) if cm else None; head=re.sub(r'\s*\(\d+\)$','',head)
        body=d.group(2); std=[]; mat=[]; lastg=None; date=None
        for m in re.finditer(r'<h3>(.*?)</h3>|<table.*?</table>',body,re.S):
            if m.group(0).startswith('<h3'): lastg=T(m.group(1)); continue
            tb=m.group(0); hdr=[T(x) for x in re.findall(r'<th[^>]*>(.*?)</th>',tb,re.S)]
            rows=[(re.findall(r'<td([^>]*)>(.*?)</td>',r,re.S),r) for r in re.findall(r'<tr>.*?</tr>',tb,re.S) if '<th' not in r]
            if hdr and hdr[0]=='#':
                rr=[]
                for cs,raw in rows:
                    c=[T(x[1]) for x in cs]
                    if len(c)==9:
                        try: rr.append((int(c[0]),c[1],*[int(x) for x in c[2:9]]))
                        except Exception: GAPS.append('%s: standings numbers unreadable: %s'%(where,c))
                    else: GAPS.append('%s: standings row %d cells'%(where,len(c)))
                std.append((lastg,rr)); lastg=None
            else:
                date=None
                for cs,raw in rows:
                    c=[T(x[1]) for x in cs]
                    if len(c)==1: mat.append(('H',c[0],raw))
                    elif len(c) in (3,5): mat.append(('R',c,raw))
                    else: GAPS.append('%s: match row %d cells'%(where,len(c)))
        out.append(dict(i=pi,head=head,cnt=cnt,std=std,mat=mat))
    return out
def stage_group(head):
    if 'المباريات القادمة' in head or head.startswith('قبل نهائي') and 'القادمة' in head: return ('المباريات القادمة',None,True)
    m=re.match(r'^(.*?)\s*:\s*(المجموعة \d+)$',head) or re.match(r'^(.*?)\s+(المجموعة \d+)$',head)
    if m: return (m.group(1).strip(),m.group(2),False)
    return (head,None,False)
AG={14:('ناشئين','ناشئات'),16:('ناشئين','ناشئات'),18:('ناشئين','ناشئات'),20:('شباب','شابات')}
def tournament_defs():
    L=[]
    for age in (14,16,18,20):
        for gi,g in enumerate(('boys','girls')):
            L.append(dict(region=2,rname='القاهرة',file=SRC+'c-u%d-%s.html'%(age,g),age=age,g=g,alex=False))
            L.append(dict(region=3,rname='الإسكندرية',file=SRC+'alex-'+{(14,'boys'):'14_3',(14,'girls'):'14_4',(16,'boys'):'16_31',(16,'girls'):'16_53',(18,'boys'):'18_7',(18,'girls'):'18_9',(20,'boys'):'20_6',(20,'girls'):'20_3'}[(age,g)]+'.html',age=age,g=g,alex=True))
    return L
agid={}
GT={};GC={}
def age_group(age,g):
    code='u%d-%s'%(age,g)
    if code not in agid:
        lab=AG[age][0 if g=='boys' else 1]+' تحت %d سنة'%age
        agid[code]=n.execute('insert into age_groups(code,max_age,gender,name_ar,results_allowed,team_level_only) values(?,?,?,?,1,?)',(code,age,'M' if g=='boys' else 'F',lab,1 if age<18 else 0)).lastrowid
    return agid[code]
def run_tournament(td):
    where='%s %s u%d'%(td['rname'],td['g'],td['age']); alex=td['alex']
    blocks=parse_page(td['file'],where)
    agi=age_group(td['age'],td['g']); lab=AG[td['age']][0 if td['g']=='boys' else 1]+' تحت %d سنة'%td['age']
    tid=n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,?,?,'active')",(td['region'],agi,(2 if (alex and os.environ.get('ALX_TB')) else 1),'منطقة %s %s'%(td['rname'],lab) if not alex else 'بطولة %s %s'%(td['rname'],lab))).lastrowid
    clubs=GC;teams={};venues={};stages={};groups={}
    def team(name):
        if name in teams: return teams[name]
        if (td['region'],name) in GT:
            teams[name]=GT[(td['region'],name)]; n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,teams[name])); return teams[name]
        c,sq=club_of(name,alex); k=(td['region'],c)
        if k not in clubs: 
            r=n.execute('select id from clubs where slug=?',('r%d:%s'%(td['region'],c),)).fetchone()
            clubs[k]=r[0] if r else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(c,'r%d:%s'%(td['region'],c),td['region'])).lastrowid
        teams[name]=n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(clubs[k],sq,name+' ' if False else name)).lastrowid
        GT[(td['region'],name)]=teams[name]; n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,teams[name])); return teams[name]
    def venue(v):
        if not v: return None
        k=(td['region'],v)
        if k not in venues:
            r=n.execute('select id from venues where name_ar=? and region_id=?',(v,td['region'])).fetchone(); venues[k]=r[0] if r else n.execute('insert into venues(name_ar,region_id) values(?,?)',(v,td['region'])).lastrowid
        return venues[k]
    # ---- collect stages: (stage_name) -> {'std':{group:rows},'mat':[(date,cells,raw,group_hint)]}
    ST=collections.OrderedDict(); pubcount={}
    for b in blocks:
        stn,gn,upc=stage_group(b['head'])
        if b['cnt'] is not None: pubcount[(stn if not upc else b['head'],gn)]=b['cnt']
        date=None; cur=None
        for kind,x,raw in b['mat']:
            if kind=='H':
                if x in ('التاريخ غير محدد','التاريخ غير مسجل'): date=None; INFO['undated block']+=1; continue
                m=re.match(r'^(.*?)\s*\|\s*(.+?): (المجموعة \d+)$',x)
                if m: date=mkdate(m.group(1),where); cur=(m.group(2),m.group(3))
                elif re.match(r'^\S+ \d{1,2}/\d{1,2}$',x): date=mkdate(x,where)
                else: GAPS.append('%s: unreadable header row: %s'%(where,x))
                continue
            sn,gh=(cur if cur and upc else (stn,gn))
            ST.setdefault(sn,dict(std=collections.OrderedDict(),mat=[],idx=b['i'],upc=upc))
            ST[sn]['mat'].append((date,x,raw,gh))
        for k,(gl,rows) in enumerate(b['std']):
            ST.setdefault(stn,dict(std=collections.OrderedDict(),mat=[],idx=b['i'],upc=upc))
            gname=gn or gl or ('المجموعة %d'%(len(ST[stn]['std'])+1))
            ST[stn]['std'][gname]=rows
        if not b['mat'] and not b['std']: GAPS.append('%s: empty block %s'%(where,b['head']))
    # ---- matches -> records
    recs=[]
    for sn,sd in ST.items():
        for date,c,raw,gh in sd['mat']:
            if len(c)==5: a,st,bn,v,tm=c
            else:
                a,bn,st=(c[0],c[1],c[2]) if c[2]=='لم تُلعب بعد' else (c[0],c[2],c[1]); v=tm=''
            m=SC.match(st); wo=1 if 'فوز بالانسحاب' in st else 0
            if m: status='finished'; sa,sb=int(m.group(1)),int(m.group(2))
            elif st=='لم تُلعب بعد': status='scheduled'; sa=sb=None
            elif st=='مؤجلة': status='postponed'; sa=sb=None
            else: GAPS.append('%s: unknown status cell %s'%(where,st)); continue
            t=None; tmm=re.fullmatch(r'(\d{1,2}):(\d{2})م',tm)
            if tmm: t='%02d:%s'%((int(tmm.group(1))%12)+12,tmm.group(2))
            elif tm=='': INFO['no time']+=1
            else: GAPS.append('%s: unreadable time %s'%(where,tm))
            recs.append(dict(stage=sn,date=date,t=t,v=v,a=a,b=bn,sa=sa,sb=sb,status=status,wo=wo,gh=gh,raw=T(raw)))
    # ---- orientation (RTL ambiguity): choose by reconcile against published standings
    def calc(flip,sel):
        out={}
        for x in sel:
            if x['status']!='finished': continue
            sa,sb=(x['sb'],x['sa']) if flip else (x['sa'],x['sb'])
            for tm,f,ag in ((x['a'],sa,sb),(x['b'],sb,sa)):
                r=out.setdefault((x['stage'],x['gk'],tm),[0,0,0,0,0,0]); r[0]+=1; r[3]+=f; r[4]+=ag
                if f>ag: r[1]+=1; r[5]+=2
                else: r[2]+=1; r[5]+=(0 if x['wo'] else 1)
        return out
    # group key for each match: cairo group hint; alex by membership
    member={}
    for sn,sd in ST.items():
        for gname,rows in sd['std'].items():
            for r in rows: member.setdefault((sn,r[1]),set()).add(gname)
    for x in recs:
        if x['gh']: x['gk']=x['gh']
        else:
            ga=member.get((x['stage'],x['a']),set()); gb=member.get((x['stage'],x['b']),set()); com=ga&gb
            if len(com)==1: x['gk']=next(iter(com))
            else:
                x['gk']=None
                if ST[x['stage']]['std']: GAPS.append('%s: match without a unique group (%s | %s vs %s)'%(where,x['stage'],x['a'],x['b']))
    pubd={(sn,g,r[1]):tuple(r[2:9]) for sn,sd in ST.items() for g,rows in sd['std'].items() for r in rows}
    best=None
    for flip in (False,True):
        c=calc(flip,recs); ok=sum(1 for k,v in pubd.items() if k in c and (c[k][0],c[k][1],c[k][2],c[k][3],c[k][4],c[k][3]-c[k][4],c[k][5])==v)
        if best is None or ok>best[1]: best=(flip,ok)
    flip=best[0]
    # ---- insert
    first={}
    for x in recs:
        if x['date']: first[x['stage']]=min(first.get(x['stage'],'9'),x['date'])
    order=sorted(ST,key=lambda s_:(first.get(s_,'9999'),-ST[s_]['idx']))
    for o,sn in enumerate(order,1):
        stages[sn]=n.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)',(tid,sn,o,1 if ST[sn]['std'] else 0,'league' if ST[sn]['std'] else 'knockout')).lastrowid
        for k,(gname,rows) in enumerate(ST[sn]['std'].items(),1):
            groups[(sn,gname)]=n.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)',(stages[sn],gname,k)).lastrowid
            for r in rows: n.execute('insert or ignore into group_teams values(?,?)',(groups[(sn,gname)],team(r[1])))
    # groups for matches of stages without standings but with group hints (e.g. upcoming semi groups)
    for x in recs:
        if x['gk'] and (x['stage'],x['gk']) not in groups:
            groups[(x['stage'],x['gk'])]=n.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)',(stages[x['stage']],x['gk'],int(re.search(r'\d+',x['gk']).group(0)) if re.search(r'\d+',x['gk']) else 1)).lastrowid
    nwo_nolabel=0
    for x in recs:
        sa,sb=(x['sb'],x['sa']) if flip else (x['sa'],x['sb'])
        wo=x['wo']
        if x['status']=='finished' and (sa,sb) in ((20,0),(0,20)) and not wo: nwo_nolabel+=1; wo=1
        ta=None if is_slot(x['a']) else team(x['a']); tb=None if is_slot(x['b']) else team(x['b'])
        c=n.execute('insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,slot_a,slot_b,score_a,score_b,status,is_walkover,result_missing) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)',(tid,stages[x['stage']],groups.get((x['stage'],x['gk'])),x['date'],x['t'],venue(x['v']),ta,tb,x['a'] if ta is None else None,x['b'] if tb is None else None,sa,sb,x['status'],wo))
        n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,?,?,?,?)',(os.path.basename(td['file']),0,x['raw'],'matches',c.lastrowid))
    n.commit(); S=Svc(n)
    for sn in stages: S.recompute(stages[sn])
    n.commit()
    # ---- carry-over detection: enable only if it makes a group's published rows match
    def gmis(gid,gn,sn):
        e={r[0]:tuple(r[1:8]) for r in n.execute('select t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=?',(gid,))}
        return sum(1 for k,v in pubd.items() if k[0]==sn and k[1]==gn and e.get(k[2])!=v)
    for (sn,gn),gid in list(groups.items()):
        if (sn,gn) not in {(k[0],k[1]) for k in pubd}: continue
        base=gmis(gid,gn,sn)
        if base==0: continue
        for sn2 in order:
            if sn2==sn: break
            n.execute('insert into group_carry_over values(?,?)',(gid,stages[sn2])); S.recompute(stages[sn])
            if gmis(gid,gn,sn)<base: CARRY.append((where,sn,gn,sn2,base,gmis(gid,gn,sn))); break
            n.execute('delete from group_carry_over where group_id=?',(gid,)); S.recompute(stages[sn])
    n.commit()
    # ---- reconcile
    eng={(r[0],r[1],r[2]):tuple(r[3:10]) for r in n.execute('select st.name_ar,g.name_ar,t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id where st.tournament_id=?',(tid,)).fetchall()}
    mis=[]
    for k,v in pubd.items():
        e=eng.get(k)
        if e is None and v[0]==0: continue
        if e!=v: mis.append((k,v,e))
    prank={(sn,g,r[1]):r[0] for sn,sd in ST.items() for g,rows in sd['std'].items() for r in rows}
    erank={(r[0],r[1],r[2]):r[3] for r in n.execute('select st.name_ar,g.name_ar,t.name_ar,s.rank from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id where st.tournament_id=?',(tid,)).fetchall()}
    rmis=[k for k in prank if erank.get(k)!=prank[k]]
    cm=[(k,v,sum(1 for x in recs if (x['stage'],x['gk'])==k)) for k,v in pubcount.items() if k[1] and v!=sum(1 for x in recs if (x['stage'],x['gk'])==k)]
    for k,v,e in mis:
        gid=groups[(k[0],k[1])]; tmid=teams[k[2]]; ee=e or (None,)*7
        names=['لعب','فوز','خسارة','له','عليه','الفارق','النقاط']
        for j,nm in enumerate(names):
            if e is None or v[j]!=e[j]:
                n.execute('insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(?,?,?,?,?,?,?,?,?)',(tid,gid,tmid,nm,str(v[j]),str(e[j]) if e else None,'القيمة المنشورة لا تطابق ما تحسبه نتائج المباريات المنشورة نفسها؛ لم يُحدَّد السبب. مراجعة المصدر مطلوبة.',os.path.basename(td['file']),now()))
    for k in rmis:
        n.execute('insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(?,?,?,?,?,?,?,?,?)',(tid,groups[(k[0],k[1])],teams[k[2]],'الترتيب',str(prank[k]),str(erank.get(k)),'ترتيب منشور يختلف عن الترتيب المحسوب (النقاط ثم فارق النقاط ثم له)؛ الغالب فرق في كسر التعادل في النقاط، والقاعدة الفعلية لم تُؤكد.',os.path.basename(td['file']),now()))
    n.commit()
    tot=len(recs)
    REP.append(dict(t=where,tid=tid,flip=flip,matches=tot,finished=sum(1 for x in recs if x['status']=='finished'),stages=len(stages),groups=len([1 for g in groups]),teams=len(teams),std_rows=len(pubd),std_match=len(pubd)-len(mis),rank_mismatch=len(rmis),count_mismatch=len(cm),wo=sum(1 for x in recs if x['wo']),wo_nolabel=nwo_nolabel,slots=sum(1 for x in recs if is_slot(x['a']) or is_slot(x['b'])),mismatches=[dict(stage=k[0],group=k[1],team=k[2],published=list(v),computed=list(e) if e else None) for k,v,e in mis],rank_mis=[list(k) for k in rmis[:10]],count_mis=[[list(k),v,c] for k,v,c in cm]))
    print(where,'matches',tot,'std %d/%d'%(len(pubd)-len(mis),len(pubd)),'rank mis',len(rmis),'flip',flip,'count mis',len(cm),'teams',len(teams))
for td in tournament_defs(): run_tournament(td)
json.dump(dict(carry=CARRY,tournaments=REP,gaps=GAPS,info=dict(INFO)),open(H+'/reports/regions_import.json','w'),ensure_ascii=False,indent=1)
print('CARRY',CARRY)
print('GAPS',len(GAPS),GAPS[:8],dict(INFO))

# ---------------- U13 and younger: Cairo fixtures only (no results, no standings, no players)
FX={'matches-u11-girls':(11,'girls'),'matches-u12-boys':(12,'boys'),'matches-u12-girls':(12,'girls'),'matches-u13-boys':(13,'boys'),'matches-u13-girls':(13,'girls')}
FXREP=[]
for fn,(age,g) in FX.items():
    s=open(SRC+fn+'.html',encoding='utf8').read()
    dm=re.search(r'يوم \S+ (\d{4})/(\d{1,2})/(\d{1,2})',T(s)); 
    if not dm: GAPS.append(fn+': date not found'); continue
    day='%04d-%02d-%02d'%tuple(int(x) for x in dm.groups())
    code='u%d-%s'%(age,g)
    agi=n.execute('insert into age_groups(code,max_age,gender,name_ar,results_allowed,team_level_only) values(?,?,?,?,0,1)',(code,age,'M' if g=='boys' else 'F',AG.get(age,('ناشئين','ناشئات'))[0 if g=='boys' else 1]+' تحت %d سنة'%age)).lastrowid
    tid=n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,2,?,1,?,'active')",(agi,'مباريات القاهرة تحت %d (%s) - مباريات فقط'%(age,'أولاد' if g=='boys' else 'بنات'))).lastrowid
    sid=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,0,'league')",(tid,'مباريات')).lastrowid
    cnt=0;tm_={}
    b=s[s.find('<table'):]
    for r in re.findall(r'<tr[^>]*>.*?</tr>',b,re.S):
        if '<th' in r: hdr=[T(x) for x in re.findall(r'<th[^>]*>(.*?)</th>',r,re.S)]; continue
        cells=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S); c=[T(x) for x in cells]
        d=dict(zip(hdr,c)); mp=re.search(r'href="(https?://[^"]+)"',cells[hdr.index('الموقع')])
        tmv=re.fullmatch(r'(\d{1,2}):(\d{2}) ([صم])',d.get('التوقيت',''))
        if not tmv: GAPS.append('%s: row %s unreadable time %s'%(fn,c[0],d.get('التوقيت'))); t=None
        else:
            h=int(tmv.group(1))%12+(12 if tmv.group(3)=='م' else 0); t='%02d:%s'%(h,tmv.group(2))
        pr=d['الفريقان'].split(' × ')
        if len(pr)!=2: GAPS.append('%s: row %s teams unreadable'%(fn,c[0])); continue
        def ft(nm):
            if (2,nm) in GT: tt=GT[(2,nm)]
            else:
                k=(2,nm); 
                if k not in GC:
                    rr=n.execute('select id from clubs where slug=?',('r2:'+nm,)).fetchone(); GC[k]=rr[0] if rr else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,2)',(nm,'r2:'+nm)).lastrowid
                tt=GT[(2,nm)]=n.execute('insert into teams(club_id,squad_label,name_ar) values(?,null,?)',(GC[k],nm)).lastrowid
            n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,tt)); return tt
        vn=d['النادي المضيف']+((' - ملعب '+d['الملعب']) if 'الملعب' in d else '')
        vr=n.execute('select id from venues where name_ar=? and region_id=2',(vn,)).fetchone()
        vid=vr[0] if vr else n.execute('insert into venues(name_ar,region_id,map_url) values(?,2,?)',(vn,mp.group(1) if mp else None)).lastrowid
        mc=n.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,is_walkover,result_missing) values(?,?,?,?,?,?,?,'scheduled',0,0)",(tid,sid,day,t,vid,ft(pr[0]),ft(pr[1]))).lastrowid
        n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,?,?,?,?)',(fn+'.html',0,' | '.join(c),'matches',mc)); cnt+=1
    n.commit(); FXREP.append(dict(page=fn,date=day,matches=cnt)); print('FIXTURES',fn,day,cnt)
json.dump(dict(carry=CARRY,tournaments=REP,fixtures=FXREP,gaps=GAPS,info=dict(INFO)),open(H+'/reports/regions_import.json','w'),ensure_ascii=False,indent=1)
print('GAPS final',GAPS)

# ---- note on Cairo U14 boys, super semi group 1, Shams/Zohour (hypothesis: playoff; checked, unconfirmed)
_r=n.execute("select t.id,g.id from tournaments t join groups g on 1 join stages s on s.id=g.stage_id and s.tournament_id=t.id where t.region_id=2 and t.name_ar like '%ناشئين تحت 14%' and s.name_ar='قبل نهائي السوبر' and g.name_ar='المجموعة 1'").fetchone()
if _r:
    for nm in ('الشمس','الزهور'):
        n.execute('insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(?,?,?,?,?,?,?,?,?)',(_r[0],_r[1],GT[(2,nm)],'ملاحظة: مباراة سابعة محتملة (ديسايدر؟ غير مؤكد)','7 لعب','6 لعب','لا يوجد في المصدر أي مباراة فاصلة بين الشمس والزهور. الصفحة فيها لقاء واحد فقط (الزهور 74-50 الشمس، تمهيدي السوبر، 15/10). الفرق المنشور (+74 له للشمس و+50 عليه، أي +24) يساوي نتيجة هذا اللقاء بالظبط، فالأرجح إنه اتحسب تاني في جدول قبل النهائي، لكن مش مؤكد.','c-u14-boys.html',now()))
    n.commit()
