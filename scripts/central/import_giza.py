# -*- coding: utf-8 -*-
"""Importer (pilot: Giza). READ-ONLY on src_snapshot/ (a frozen copy of the published HTML).
Parses published pages into central.db. Anything it cannot parse goes to table `unparsed`, never guessed."""
import re,glob,os,sqlite3,json,html,datetime as dt
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=HERE+'/src_snapshot/p/'; DB=HERE+'/central.db'
if os.path.exists(DB): os.remove(DB)
db=sqlite3.connect(DB); db.executescript(open(HERE+'/schema.sql',encoding='utf8').read())
T=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
def cells(r): return re.findall(r'<td([^>]*)>(.*?)</td>',r,re.S)
def mkdate(dd,mm,yy=None):
    return dt.date(yy or (2026 if int(mm)>=8 else 2027),int(mm),int(dd)).isoformat()
def split_team(name):
    name=name.strip()
    m=re.match(r'^(وادي دجلة \(الجيزة\)) ([12])$',name)
    if m: return m.group(1),m.group(2)
    m=re.match(r'^(.*?)\s*\(([^)]+)\)$',name)
    if m and m.group(2)!='الجيزة': return m.group(1).strip(),m.group(2)
    return name,''
def team_id(slug,name):
    club,sq=split_team(name); return 'gz:%s:%s'%(slug,sq),club,sq
def slug_of(cell): 
    m=re.search(r'href="t-gz-([^"]+)\.html"',cell); return m.group(1) if m else None
db.execute("insert into seasons values('2026-27','موسم 2026/2027')")
db.execute("insert into regions values('giza','منطقة الجيزة')")
CATLAB={}
for c in json.load(open('/tmp/gcats.json',encoding='utf8')):
    CATLAB[c[0]]=(c[1],c[3],'boys' if c[4]=='b' else 'girls')
def ensure_cat(cat,age,g,lab):
    if db.execute('select 1 from age_groups where id=?',(cat,)).fetchone(): return
    db.execute('insert into age_groups values(?,?,?,?,?)',(cat,age,g,lab,1 if age>=14 else 0))
    db.execute('insert into competitions(id,season_id,region_id,age_group_id,name_ar) values(?,?,?,?,?)',('gz-'+cat,'2026-27','giza',cat,'منطقة الجيزة '+lab))
def ensure_team(slug,name):
    tid,club,sq=team_id(slug,name)
    if not db.execute('select 1 from teams where id=?',(tid,)).fetchone():
        if not db.execute('select 1 from clubs where id=?',('gz:'+slug,)).fetchone(): db.execute('insert into clubs values(?,?,?)',('gz:'+slug,club,None if slug.startswith('nolink-') else 't-gz-%s.html'%slug))
        db.execute('insert into teams values(?,?,?,?)',(tid,'gz:'+slug,sq,name))
    return tid
def stage(cid,name,order):
    sid='%s:%s'%(cid,name)
    if not db.execute('select 1 from stages where id=?',(sid,)).fetchone(): db.execute('insert into stages values(?,?,?,?)',(sid,cid,name,order))
    return sid
mid=[0]; LBL={}
def add_match(**k):
    mid[0]+=1; k['id']='gzm%04d'%mid[0]; k['team_a_label']=LBL.get('a'); k['team_b_label']=LBL.get('b')
    cols=['id','competition_id','stage_id','match_date','match_time','court','venue','team_a','team_b','team_a_label','team_b_label','score_a','score_b','status','result_missing','walkover','source_page','source_row','raw']
    db.execute('insert into matches(%s) values(%s)'%(','.join(cols),','.join('?'*len(cols))),[k.get(c) for c in cols])
def unp(page,i,why,raw): db.execute('insert into unparsed values(?,?,?,?)',(page,i,why,T(raw)[:300]))
PHORD={'الدور التمهيدي':1,'الدور الثاني':2,'الدور قبل النهائي':3}
# ---------- category pages z-gz-uNN-*.html (matches with results + standings) ----------
for f in sorted(glob.glob(SRC+'z-gz-u*.html')):
    page=os.path.basename(f); cat=re.search(r'z-gz-(u\d+-(?:boys|girls))',page).group(1)
    s=open(f,encoding='utf8').read().replace('<br><small>(فوز بالانسحاب)</small>',''); b=s[s.find('id="results"'):]
    lab,age,g=CATLAB[cat]; lab=re.sub(r'^مباريات منطقة الجيزة ','',T(re.search(r'<h2 class="pt">(.*?)</h2>',s,re.S).group(1))); ensure_cat(cat,age,g,lab); cid='gz-'+cat
    phase=None;kind=None;date=None;block=0;tidx=0
    for m in re.finditer(r'<(summary|table|tr)\b[^>]*>(.*?)(?=<(?:summary|table|tr|/details)\b|$)',b,re.S):
        tag=m.group(1); raw=m.group(0)
        if tag=='summary':
            phase=re.sub(r'\s*\(\d+\)$','',T(m.group(2))); phase_n=int(re.search(r'\((\d+)\)',T(m.group(2))).group(1)); db.execute("insert or ignore into stages values(?,?,?,?)",('%s:%s'%(cid,phase),cid,phase,PHORD.get(phase,9))); 
            db.execute("create table if not exists published_counts(competition_id,stage_id,n)"); db.execute('insert into published_counts values(?,?,?)',(cid,'%s:%s'%(cid,phase),phase_n)); continue
        if tag=='table':
            kind='std' if '>#</th>' in b[m.start():m.start()+900] else 'mat'
            block=0; prevpos=0; continue
        if '<th' in raw: continue
        cs=cells(raw)
        if not cs or phase is None: unp(page,0,'row outside known table',raw); continue
        sid='%s:%s'%(cid,phase)
        if kind=='mat':
            if len(cs)==1:
                d=re.search(r'(\d{1,2})/(\d{2})',T(cs[0][1]))
                if d: date=mkdate(d.group(1),d.group(2))
                else: unp(page,0,'unreadable date row',raw)
                continue
            sl=[slug_of(c[1]) for c in cs]
            if len(cs)==5 and sl[0] and sl[3] and re.fullmatch(r'\d+',T(cs[1][1])) and re.fullmatch(r'\d+',T(cs[2][1])):
                LBL['a']=T(cs[0][1]); LBL['b']=T(cs[3][1]); a=ensure_team(sl[0],T(cs[0][1])); bb=ensure_team(sl[3],T(cs[3][1])); pa,pb=int(T(cs[1][1])),int(T(cs[2][1]))
                add_match(competition_id=cid,stage_id=sid,match_date=date,venue=T(cs[4][1]),team_a=a,team_b=bb,score_a=pa,score_b=pb,status='finished',result_missing=0,walkover=1 if (pa,pb) in((20,0),(0,20)) else 0,source_page=page,source_row=0,raw=T(raw))
            elif len(cs)==4 and sl[0] and sl[2] and 'colspan="2"' in cs[1][0]:
                mid_t=T(cs[1][1]); note=T(cs[2][1]); a=ensure_team(sl[0],T(cs[0][1])); 
                nm_b=re.sub(r'لم تُضف النتيجة بعد$','',T(cs[2][1])).strip(); bb=ensure_team(sl[2],nm_b); LBL['a']=T(cs[0][1]); LBL['b']=nm_b
                tm=re.fullmatch(r'(\d{1,2}:\d{2}) م',mid_t)
                if tm: status='scheduled'; t=tm.group(1)
                elif mid_t=='مؤجلة': status='postponed'; t=None
                else: unp(page,0,'unknown status/time cell: '+mid_t,raw); continue
                add_match(competition_id=cid,stage_id=sid,match_date=date,match_time=t,venue=T(cs[3][1]),team_a=a,team_b=bb,status=status,result_missing=1 if 'لم تُضف النتيجة بعد' in note else 0,walkover=0,source_page=page,source_row=0,raw=T(raw))
            else: unp(page,0,'match row shape not recognised (%d cells)'%len(cs),raw)
        else:
            if len(cs)!=9: unp(page,0,'standings row has %d cells'%len(cs),raw); continue
            t=[T(c[1]) for c in cs]
            try: pos=int(t[0]); nums=[int(x) for x in t[2:8]]; pts=int(t[8])
            except Exception: unp(page,0,'standings numbers unreadable',raw); continue
            if pos==1: block+=1
            note=re.search(r'\(([^)]*(?:قبل النهائي)[^)]*)\)',t[1]); nm=re.sub(r'\s*\([^)]*قبل النهائي[^)]*\)','',t[1]).strip()
            db.execute('insert into standings_published values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(cid,sid,block,pos,nm,nums[0],nums[1],nums[2],nums[3],nums[4],nums[5],pts,note.group(1) if note else None,page))
# ---------- fixtures pages matches-gz-uNN-*.html (U10-U13: fixtures only) ----------
for f in sorted(glob.glob(SRC+'matches-gz-u*.html')):
    page=os.path.basename(f); cat=re.search(r'matches-gz-(u\d+-(?:boys|girls))',page).group(1)
    s=open(f,encoding='utf8').read(); b=s[s.find('<table'):]
    age=int(re.search(r'u(\d+)',cat).group(1)); g='boys' if 'boys' in cat else 'girls'
    lab=('ناشئين' if g=='boys' else 'ناشئات')+' تحت %d سنة'%age; ensure_cat(cat,age,g,lab); cid='gz-'+cat; sid=stage(cid,'مباريات',1)
    date=None;venue=None
    for r in re.findall(r'<tr>.*?</tr>',b,re.S):
        if '<th' in r: continue
        cs=cells(r)
        if len(cs)==1:
            tx=T(cs[0][1]); d=re.search(r'(\d{2})/(\d{2})/(\d{4})',tx)
            if d: date=mkdate(d.group(1),d.group(2),int(d.group(3)))
            else: venue=tx
            continue
        parts=[p for p in re.split(r'\s×\s',cs[2][1])] if len(cs)==4 else []
        sl=[]
        for p in parts:
            mm=re.search(r'href="t-gz-([^"]+)\.html"',p); nm=T(p)
            sl.append((mm.group(1) if mm else 'nolink-'+re.sub(r'\s+','-',split_team(nm)[0]),nm))
        tm=re.fullmatch(r'(\d{1,2}):(\d{2})',T(cs[1][1])) if len(cs)==4 else None
        if len(sl)==2 and tm and date:
            LBL['a']=sl[0][1]; LBL['b']=sl[1][1]; a=ensure_team(sl[0][0],sl[0][1]); bb=ensure_team(sl[1][0],sl[1][1])
            add_match(competition_id=cid,stage_id=sid,match_date=date,match_time=T(cs[1][1]),court=T(cs[0][1]),venue=venue,team_a=a,team_b=bb,status='scheduled',source_page=page,source_row=0,raw=T(r))
        else: unp(page,0,'fixture row shape not recognised',r)
db.commit()
n=lambda q: db.execute(q).fetchone()[0]
print('matches',n('select count(*) from matches'),'teams',n('select count(*) from teams'),'clubs',n('select count(*) from clubs'),'standings rows',n('select count(*) from standings_published'),'unparsed',n('select count(*) from unparsed'))
