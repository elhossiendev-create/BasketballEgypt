# Imports Giza zone fixtures PDFs (U10-U13, amended/new versions) into the central DB, replacing prior fixtures of that tournament. Fixtures only. Usage: import_gz_pdfs.py [--apply] [DB]
import re,sys,os,glob,html,sqlite3,collections,json
sys.path.insert(0,'/tmp/central')
import gz_pdf_parse as G
APPLY='--apply' in sys.argv; args=[a for a in sys.argv[1:] if not a.startswith('--')]
DB=args[0] if args else '/tmp/central/multi_v3.db'
SRC='/tmp/gm/p/'
PDFS={'u13-girls':'file-d2f377c2','u10-girls':'file-d850be36','u12-boys':'file-3e5b749e','u12-girls':'file-a89251de','u11-girls':'file-87075b20','u11-boys':'file-89d55440','u10-boys':'file-098b85bf','u13-boys':'file-3c1924a4'}
AGN={k:(int(k[1:3]),'M' if 'boys' in k else 'F',('ناشئين' if 'boys' in k else 'ناشئات')+' تحت %s سنة'%k[1:3]) for k in ['u10-boys','u10-girls','u11-boys','u11-girls','u12-boys','u12-girls','u13-boys','u13-girls']}
def tname(cat): return 'مهرجان تحت %s سنة %s - منطقة الجيزة'%(cat[1:3],'أولاد' if 'boys' in cat else 'بنات')
c=sqlite3.connect(DB)
def key(s):
    s=re.sub(r'[\s\u200f]','',s); s=s.translate(str.maketrans('أإآىةؤ','اااءيهو'[0:3]+'يهو')); return re.sub('[الا]','',s)
# canonical club names: static pages + DB clubs region 4
CAN={}; LINK={}
T=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
def basecol(n):
    m=re.fullmatch(r'(.*?)\s*\(([^)]*)\)',n); 
    return (m.group(1),m.group(2)) if m else (n,None)
for f in glob.glob(SRC+'matches-gz-u*.html'):
    b=open(f,encoding='utf8').read()
    for a,n in re.findall(r'<a class="tl" href="(t-gz-[^"]+\.html)">([^<]*)</a>',b):
        n=T(n); bs,_=basecol(n); LINK.setdefault(bs,a); CAN.setdefault(key(bs),bs)
    for n in re.findall(r'<td[^>]*>(?:<a[^>]*>)?([^<×]+?)(?:</a>)?</td>',b): pass
for i,n in c.execute("select id,name_ar from clubs where region_id=4"):
    CAN.setdefault(key(n),n)
CAN.setdefault(key('الصيد الدقي'),'صيد الدقي')
for n_ in ('أكتوبر','الخمائل','بالم هيلز','وادي دجلة (1)','وادي دجلة (2)','مصر للتأمين أكتوبر'): CAN[key(n_)]=n_
COL={'ازرق':'أزرق','زرق':'أزرق','ارزق':'أزرق','أزرق':'أزرق','ابيض':'أبيض','اخضر':'أخضر','اصفر':'أصفر'}
unmatched=set()
def canon(raw):
    raw=re.sub(r'\s+',' ',raw).strip()
    m=re.fullmatch(r'(.*?)\s*[()]\s*([^()]+?)\s*[()]\s*',raw)
    if m: bs,cl=m.group(1).strip(),re.sub(r'\s+','',m.group(2))
    else: bs,cl=raw,None
    if cl and cl.isdigit(): bs,cl=bs+' ('+cl+')',None
    if cl:
        cl=re.sub('[\u064b-\u0652]','',cl); cl=COL.get(cl,cl)
        c2=cl.replace('أ','ا')
        if sorted(c2)==sorted('ابيض') or c2=='ابيص': cl='أبيض'
    bs=re.sub(r'^[()\s]+','',bs)
    if bs.endswith(')') and '(' not in bs: bs=bs.rstrip(') ')
    bs=re.sub(r'^واي ','وادي ',bs); bs=re.sub(r'^(و ?ادي ?د ?جل ?[ةه])\s*([12])$',lambda m:'وادي دجلة (%s)'%m.group(2),bs)
    nm=CAN.get(key(bs))
    if not nm:
        unmatched.add(bs); nm=bs
    return nm,cl
def tm_ok(t): return re.fullmatch(r'(\d{1,2}):\d{2}',t) and int(t.split(':')[0])<=12 or re.fullmatch(r'(1[0-2]|[1-9])',t)
def tm24(t):
    if ':' in t: h,m=t.split(':')
    else: h,m=t,'00'
    h=int(h); 
    if h<=8: h+=12
    return '%02d:%s'%(h,m)
def venue_of(vt):
    s=' '.join(x for _,x in vt)
    if 'أكتوبر' in s or 'اكتوبر' in s: return 88
    if 'دقى' in s or 'دقي' in s: return 87
    return None
def rows_from(pdf):
    out=[];n=int(re.search(r'Pages:\s+(\d+)',os.popen('pdfinfo %s'%pdf).read()).group(1))
    for pg in range(1,n+1):
        r=G.parse_page(pdf,pg)
        if not r: continue
        cur=[]
        for x in r:
            if 'court' in x: cur.append(x)
            else:
                vt=sorted(x['venue'])
                cl=[]
                for y,t in vt:
                    if cl and y-cl[-1][-1][0]<30: cl[-1].append((y,t))
                    else: cl.append([(y,t)])
                cls=[(sum(a for a,_ in k)/len(k),venue_of(k)) for k in cl if venue_of(k)]
                for y in cur:
                    y['venue']=min(cls,key=lambda z:abs(z[0]-y['y']))[1] if cls else None
                    out.append(y)
                cur=[]
    return out
COUNT={}
res={}
for cat,fid in PDFS.items():
    rows=rows_from('/downloads/%s.pdf'%fid); R=[]
    if cat=='u13-girls':
        dk=lambda x:tuple(x['date'][-3:]) if x.get('date') else None
        have={dk(x) for x in rows}
        extra=[x for x in rows_from('/downloads/file-211a5ed8.pdf') if dk(x) not in have]
        print('u13-girls: dates only in the original document (added):',sorted({dk(x) for x in extra}),len(extra),'rows')
        rows=rows+extra
    am=collections.Counter()
    for k_,x in enumerate(rows):
        if k_<len(rows)-(81 if cat=='u13-girls' else 0): pass
    # fix invalid time cells (highlighted cells extract garbled): take the neighbouring row's time in the same section
    for i,x in enumerate(rows):
        if x.get('time') and not tm_ok(x['time']):
            nb=[y for y in (rows[i+1:i+2]+rows[i-1:i] if i else rows[i+1:i+2]) if y.get('sec')==x.get('sec') and y.get('page')==x.get('page') and y.get('time') and tm_ok(y['time'])]
            print('TIME FIX',cat,x['page'],x['time'],'->',nb[0]['time'] if nb else None)
            x['time']=nb[0]['time'] if nb else None
    for x in rows:
        if not x['a'] or not x['b'] or not x['time'] or not x['date']: print('BAD ROW',cat,x); continue
        d,mo,y=x['date'][-3:]
        if int(mo)<8 and y=='2026': y='2027'
        R.append(dict(date='%s-%02d-%02d'%(y,int(mo),int(d)),time=tm24(x['time']),court=('ملعب '+x['court']) if x['court'] else None,venue=x['venue'],a=canon(x['a']),b=canon(x['b']),pg=x['page']))
    res[cat]=R
    ds=collections.Counter(r['date'] for r in R)
    print(cat,len(R),dict(sorted(ds.items())),'venues',collections.Counter(r['venue'] for r in R))
    # validation: team twice same date
    for d in ds:
        seen=collections.Counter()
        for r in R:
            if r['date']==d:
                for t in (r['a'],r['b']): seen[t]+=1
        dup=[t for t,k in seen.items() if k>1]
        if dup: print('  DUP same date',d,dup)
    names={t for r in R for t in (r['a'],r['b'])}
    print('  teams',len(names))
print('UNMATCHED',sorted(unmatched))
json.dump(res,open('/tmp/gzp/rows.json','w'),ensure_ascii=False)
if not APPLY: sys.exit()
def club_for(bs):
    r=c.execute("select id from clubs where region_id=4 and name_ar=? order by id limit 1",(bs,)).fetchone()
    if r: return r[0]
    c.execute("insert into clubs(name_ar,region_id) values(?,4)",(bs,)); i=c.execute("select last_insert_rowid()").fetchone()[0]; print('club added',bs,i); return i
SPECIAL={'وادي دجلة (1)':134,'وادي دجلة (2)':136}
def team_for(nm,cl):
    cid=SPECIAL.get(nm) or club_for(nm); sq=cl
    full=nm if not cl else '%s (%s)'%(nm,cl)
    r=c.execute("select id from teams where club_id=? and squad_label is ? order by id limit 1",(cid,sq)).fetchone()
    if r: t=r[0]
    else:
        c.execute("insert into teams(club_id,squad_label,name_ar) values(?,?,?)",(cid,sq,full)); t=c.execute("select last_insert_rowid()").fetchone()[0]; print('team added',full,t)
    h=LINK.get(nm)
    if h and os.path.exists(SRC+h) and not c.execute("select 1 from team_page_link where team_id=? and lang='ar'",(t,)).fetchone():
        c.execute("insert into team_page_link(team_id,lang,ctx,name,page_slug) values(?,'ar','fixtures',?,?)",(t,full,h))
    return t
for cat,R in res.items():
    mx,g,agn=AGN[cat]
    ag=c.execute("select id from age_groups where code=?",(cat,)).fetchone()
    if not ag:
        c.execute("insert into age_groups(code,max_age,gender,name_ar,results_allowed,team_level_only) values(?,?,?,?,0,1)",(cat,mx,g,agn)); ag=(c.execute("select last_insert_rowid()").fetchone()[0],)
    tn=tname(cat)
    t=c.execute("select id from tournaments where name_ar=?",(tn,)).fetchone()
    if t:
        tid=t[0]; old=c.execute("select count(*) from matches where tournament_id=?",(tid,)).fetchone()[0]
        c.execute("delete from matches where tournament_id=?",(tid,)); print('replaced',tn,tid,'old matches',old)
    else:
        c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,starts_on,status) values(1,4,?,1,?,?,'active')",(ag[0],tn,min(r['date'] for r in R)))
        tid=c.execute("select last_insert_rowid()").fetchone()[0]
        c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,'مباريات',1,0,'league')",(tid,))
    sid=c.execute("select id from stages where tournament_id=? order by ordinal limit 1",(tid,)).fetchone()[0]
    c.execute("update tournaments set starts_on=? where id=?",(min(r['date'] for r in R),tid))
    for r in sorted(R,key=lambda r:(r['date'],r['time'],r['court'] or '')):
        ta=team_for(*r['a']); tb=team_for(*r['b'])
        c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,status,is_walkover,result_missing,version) values(?,?,?,?,?,?,?,?,'scheduled',0,0,1)",(tid,sid,r['date'],r['time'],r['court'],r['venue'],ta,tb))
    print('imported',tn,tid,len(R))
c.commit()
