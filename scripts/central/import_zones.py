# -*- coding: utf-8 -*-
"""Phase 2 import: Giza (results + estimated groups), Sharqia (fixtures only on the pages), Port Said + Beheira (standings only, no match list).
Run AFTER import_regions.py (appends to multi_v3.db). Frozen snapshot only."""
import sqlite3,os,re,html,json,sys,collections,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from v2core import *
P=H+'/multi_v3.db'; SRC=H+'/src_snapshot_regions/'
n=sqlite3.connect(P); S=Svc(n)
T=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
GAPS=[];REP=[];DIFFS=0
WD={'الأحد':6,'الإثنين':0,'الاثنين':0,'الثلاثاء':1,'الأربعاء':2,'الخميس':3,'الجمعة':4,'السبت':5}
def mkdate(txt,where):
    m=re.match(r'^(\S+) (\d{1,2})/(\d{1,2})$',txt)
    if not m: return None
    d,mo=int(m.group(2)),int(m.group(3)); x=dt.date(2026 if mo>=8 else 2027,mo,d)
    if WD.get(m.group(1))!=x.weekday(): GAPS.append('%s: weekday mismatch %s'%(where,txt))
    return x.isoformat()
REG={'giza':(4,'الجيزة','Giza'),'beheira':(5,'البحيرة','Beheira'),'sharqia':(6,'الشرقية','Sharqia'),'portsaid':(7,'بورسعيد','Port Said')}
for rid,a,e in REG.values(): n.execute('insert or ignore into regions values(?,?,?,null)',(rid,a,e))
AGN={14:('ناشئين','ناشئات'),16:('ناشئين','ناشئات'),18:('ناشئين','ناشئات'),20:('شباب','شابات')}
def agid(age,g):
    code='u%d-%s'%(age,g); r=n.execute('select id from age_groups where code=?',(code,)).fetchone()
    if r: return r[0]
    return n.execute('insert into age_groups(code,max_age,gender,name_ar,results_allowed,team_level_only) values(?,?,?,?,1,?)',(code,age,'M' if g=='boys' else 'F',AGN[age][0 if g=='boys' else 1]+' تحت %d سنة'%age,1 if age<18 else 0)).lastrowid
GC={};GT={}
def team_factory(region,tid):
    def team(name):
        k=(region,name)
        if k not in GT:
            m=re.match(r'^(.*?)\s*\(([أبجد])\)$',name); c,sq=(m.group(1).strip(),m.group(2)) if m else (name,None)
            if (region,c) not in GC:
                r=n.execute('select id from clubs where slug=?',('r%d:%s'%(region,c),)).fetchone()
                GC[(region,c)]=r[0] if r else n.execute('insert into clubs(name_ar,slug,region_id) values(?,?,?)',(c,'r%d:%s'%(region,c),region)).lastrowid
            GT[k]=n.execute('insert into teams(club_id,squad_label,name_ar) values(?,?,?)',(GC[(region,c)],sq,name)).lastrowid
        n.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(?,?,'participating')",(tid,GT[k])); return GT[k]
    return team
VEN={}
def venue(region,v):
    if not v or v=='يُعلن لاحقاً': return None
    if (region,v) not in VEN:
        r=n.execute('select id from venues where name_ar=? and region_id=?',(v,region)).fetchone()
        VEN[(region,v)]=r[0] if r else n.execute('insert into venues(name_ar,region_id) values(?,?)',(v,region)).lastrowid
    return VEN[(region,v)]
def rows_of(tb): return [[T(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)] for r in re.findall(r'<tr.*?</tr>',tb,re.S)]
def body(fn):
    s=open(SRC+fn,encoding='utf8').read(); i=s.find('<details class="grp"'); 
    if i<0: i=s.find('post-body')
    j=s.find('المناطق',i); return s[i:j if j>0 else len(s)]
def mk_tournament(rk,age,g,label):
    rid,ra,re_=REG[rk]
    return n.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,?,1,?,'active')",(rid,agid(age,g),'%s %s %s'%(label,ra,AGN[age][0 if g=='boys' else 1]+' تحت %d سنة'%age))).lastrowid
# ---------------- Giza
def giza(age,g):
    fn='z-gz-u%d-%s.html'%(age,g)
    if not os.path.exists(SRC+fn): return
    where='الجيزة '+fn; tid=mk_tournament('giza',age,g,'منطقة'); team=team_factory(4,tid); b=body(fn)
    parts=re.split(r'(?=<details class="grp")',b); ms=[]; stages=collections.OrderedDict(); 
    for p in parts:
        sm=re.search(r'<summary[^>]*>(.*?)</summary>',p,re.S)
        if not sm: continue
        head=T(sm.group(1)); cm=re.search(r'\((\d+)\)$',head); pub=int(cm.group(1)) if cm else None; head=re.sub(r'\s*\(\d+\)$','',head)
        tbs=re.findall(r'<table.*?</table>',p,re.S); date=None; matches=[]; stds=[]
        for tb in tbs:
            rr=rows_of(tb)
            if rr[0][0]=='#': stds.append([[x[0],re.sub(r'\s*\(ظهر في قبل النهائي\)$','',x[1])]+x[2:] for x in rr[1:]])
            else:
                for r in rr[1:]:
                    if len(r)==1: date=mkdate(r[0],where)
                    elif False: pass
                    elif len(r)==5: matches.append((date,r))
                    elif len(r)==4 and (r[1]=='مؤجلة' or 'لم تُضف النتيجة بعد' in r[2]): matches.append((date,r))
                    else: GAPS.append('%s: row %s'%(where,r))
        stages[head]=dict(pub=pub,matches=matches,stds=stds)
    for o,(sn,sd) in enumerate(stages.items(),1):
        sid=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,'league')",(tid,sn,o,1 if sd['stds'] else 0)).lastrowid
        sd['sid']=sid
        # groups = published estimated tables (membership)
        gids=[]; mem={}
        for k,rows in enumerate(sd['stds'],1):
            gid=n.execute('insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,0)',(sid,'مجموعة تقديرية %d'%k,k)).lastrowid; gids.append((gid,rows))
            for r in rows: mem[r[1]]=gid; n.execute('insert or ignore into group_teams values(?,?)',(gid,team(r[1])))
        if sd['pub'] is not None and sd['pub']!=len(sd['matches']): GAPS.append('%s %s: header count %s vs %s rows'%(where,sn,sd['pub'],len(sd['matches'])))
        nl=0
        for date,r in sd['matches']:
            if len(r)==4:
                if r[1]=='مؤجلة': a,bn,v,stt,tm_=r[0],r[2],r[3],'postponed',None
                else:
                    a,bn,v,stt=r[0],r[2].replace('لم تُضف النتيجة بعد','').strip(),r[3],'scheduled'; tmm=re.fullmatch(r'(\d{1,2}):(\d{2}) ([صم])',r[1]); tm_='%02d:%s'%(int(tmm.group(1))%12+(12 if tmm.group(3)=='م' else 0),tmm.group(2)) if tmm else None
                    if not tmm: GAPS.append('%s: time %s'%(where,r[1]))
                gid=mem.get(a) if mem.get(a)==mem.get(bn) else None
                c=n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,is_walkover,result_missing) values(?,?,?,?,?,?,?,?,?,0,0)",(tid,sid,gid,date,tm_,venue(4,v),team(a),team(bn),stt)).lastrowid
                n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,0,?,?,?)',(fn,' | '.join(r),'matches',c)); continue
            a,pa,pb,bn,v=r; wo=0
            if 'فوز بالانسحاب' in bn or 'فوز بالانسحاب' in a: wo=1; a=a.replace('(فوز بالانسحاب)','').strip(); bn=bn.replace('(فوز بالانسحاب)','').strip()
            try: sa,sb=int(pa),int(pb)
            except: GAPS.append('%s: score cells %s'%(where,r)); continue
            if (sa,sb) in ((20,0),(0,20)) and not wo: wo=1; nl+=1
            gid=mem.get(a) if mem.get(a)==mem.get(bn) else None
            if gid is None and sd['stds']: GAPS.append('%s %s: no common group %s v %s'%(where,sn,a,bn))
            c=n.execute("insert into matches(tournament_id,stage_id,group_id,match_date,venue_id,team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing) values(?,?,?,?,?,?,?,?,?,'finished',?,0)",(tid,sid,gid,date,venue(4,v),team(a),team(bn),sa,sb,wo))
            n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,0,?,?,?)',(fn,' | '.join(r),'matches',c.lastrowid))
        n.commit(); S.recompute(sid)
        sd['gids']=gids; sd['nolabel']=nl
    n.commit()
    ok=tot=0; rmis=0
    for sn,sd in stages.items():
        for gid,rows in sd['gids']:
            e={r[0]:r for r in n.execute('select t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts,s.rank from standings s join teams t on t.id=s.team_id where s.group_id=?',(gid,))}
            for r in rows:
                tot+=1; pub=(int(r[2]),int(r[3]),int(r[4]),int(r[5]),int(r[6]),int(r[7]),int(r[8])); c=e.get(r[1]); 
                if c and tuple(c[1:8])==pub[:7]: ok+=1
                else:
                    for j,nm in enumerate(['لعب','فوز','خسارة','له','عليه','الفارق','النقاط']):
                        if not c or c[1+j]!=pub[j]:
                            global DIFFS; DIFFS+=1
                            n.execute('insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(?,?,?,?,?,?,?,?,?)',(tid,gid,GT[(4,r[1])],nm,str(pub[j]),str(c[1+j]) if c else None,'القيمة المنشورة لا تطابق ما تحسبه نتائج المباريات المنشورة؛ لم يُحدَّد السبب.',fn,now()))
                if not c or c[8]!=int(r[0]): 
                    rmis+=1
                    n.execute('insert into published_differences(tournament_id,group_id,team_id,field,published_value,computed_value,reason,source,found_at) values(?,?,?,?,?,?,?,?,?)',(tid,gid,GT[(4,r[1])],'الترتيب',r[0],str(c[8]) if c else None,'ترتيب منشور مختلف عن (نقاط، فارق، له).',fn,now()))
    n.commit()
    REP.append(dict(t=where,matches=sum(len(sd['matches']) for sd in stages.values()),stages=len(stages),std_rows=tot,std_match=ok,rank_mis=rmis,wo_nolabel=sum(sd['nolabel'] for sd in stages.values()),wo=n.execute('select count(*) from matches where tournament_id=? and is_walkover=1',(tid,)).fetchone()[0]))
    print(REP[-1])
# ---------------- Sharqia fixtures
def sharqia(age,g):
    fn='z-shq-u%d-%s.html'%(age,g)
    if not os.path.exists(SRC+fn): return
    where='الشرقية '+fn; tid=mk_tournament('sharqia',age,g,'منطقة'); team=team_factory(6,tid); b=body(fn)
    sid=n.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,0,'league')",(tid,'مباريات')).lastrowid
    cnt=0; date=None; pub=None; st='scheduled'
    sm=re.search(r'<summary[^>]*>(.*?)</summary>',b,re.S)
    if sm: cm=re.search(r'\((\d+)\)$',T(sm.group(1))); pub=int(cm.group(1)) if cm else None
    for tb in re.findall(r'<table.*?</table>',b,re.S):
        rr=rows_of(tb)
        if rr[0][:1]!=['الوقت']: GAPS.append(where+': unexpected table '+str(rr[0])); continue
        for r in rr[1:]:
            if len(r)==1:
                m=re.match(r'^(\S+ \d{1,2}/\d{1,2})(?:\s*\|\s*(.+))?$',r[0])
                if not m: GAPS.append(where+': header '+r[0]); continue
                date=mkdate(m.group(1),where)
                if m.group(2) and m.group(2)!='لم تُضف النتيجة بعد': GAPS.append(where+': date-row note '+m.group(2))
            elif len(r)==4:
                tm=re.fullmatch(r'(\d{1,2}):(\d{2}) ([صم])',r[0]); t=None
                if tm: t='%02d:%s'%(int(tm.group(1))%12+(12 if tm.group(3)=='م' else 0),tm.group(2))
                else: GAPS.append('%s: time %s'%(where,r[0]))
                c=n.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,is_walkover,result_missing) values(?,?,?,?,?,?,?,'scheduled',0,0)",(tid,sid,date,t,venue(6,r[3]),team(r[1]),team(r[2]))).lastrowid
                n.execute('insert into legacy_rows(batch_id,source_page,source_row,raw,table_name,row_id) values(1,?,0,?,?,?)',(fn,' | '.join(r),'matches',c)); cnt+=1
            else: GAPS.append('%s: row %s'%(where,r))
    n.commit(); REP.append(dict(t=where,matches=cnt,header_count=pub,fixtures_only=True)); print(REP[-1])
# ---------------- standings only (Port Said, Beheira)
def standings_only(rk,pre,age,g):
    fn='z-%s-u%d-%s.html'%(pre,age,g)
    if not os.path.exists(SRC+fn): return
    rid=REG[rk][0]; where=REG[rk][1]+' '+fn; tid=mk_tournament(rk,age,g,'منطقة'); team=team_factory(rid,tid); s_=open(SRC+fn,encoding='utf8').read(); b=s_[s_.find('<table'):]; cnt=0
    for tb in re.findall(r'<table.*?</table>',b,re.S):
        rr=rows_of(tb)
        if rr[0][0]!='#': GAPS.append(where+': table '+str(rr[0])); continue
        hdr=rr[0]
        for r in rr[1:]:
            d=dict(zip(hdr,r)); gi=lambda k: int(d[k].replace('+','')) if k in d and d[k] not in ('','-') else None
            n.execute('insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,escalation_pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(tid,None,gi('#'),d['الفريق'],gi('لعب'),gi('فوز'),gi('خسارة'),gi('له'),gi('عليه'),gi('الفارق'),gi('النقاط'),gi('نقاط التصعيد'),fn,'جدول ترتيب منشور فقط؛ لا توجد قائمة مباريات في المصدر فلا يمكن إعادة حسابه من النتائج'))
            team(d['الفريق']); cnt+=1
    n.commit(); REP.append(dict(t=where,standings_rows=cnt,standings_only=True)); print(REP[-1])
for age in (14,16,18,20):
    for g in ('boys','girls'):
        giza(age,g); sharqia(age,g); standings_only('portsaid','ps',age,g); standings_only('beheira','bhr',age,g)
json.dump(dict(tournaments=REP,gaps=GAPS,diffs=DIFFS),open(H+'/reports/zones_import.json','w'),ensure_ascii=False,indent=1)
print('GAPS',len(GAPS),GAPS[:15])
