# -*- coding: utf-8 -*-
"""Final pass: every plain-text team name that exists in the DB becomes a link to its club page (never invented:
the target file must exist). Ambiguous names (same name, different clubs) are resolved by the page's zone, else left alone and counted.
Usage: team_links.py ROOT [--dry]"""
import sys,os,re,sqlite3,collections
sys.path.insert(0,'/tmp/central');import en_fix
nz=en_fix.nz
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
DRY='--dry' in sys.argv
d=sqlite3.connect('/tmp/central/multi_v3.db')
P=ROOT+'/p/'
def h1(f):
    m=re.search(r"<h1[^>]*>(.*?)</h1>",open(P+f,encoding='utf8').read(),re.S)
    return nz(re.sub(r'<[^>]+>','',m.group(1))) if m else None
have=collections.defaultdict(list)
for f in sorted(os.listdir(P)):
    if f.startswith('club-') and f.endswith('.html') and not re.match(r'club-c\d+\.html',f):
        k=h1(f)
        if k: have[k].append(f)
clubs={r[0]:(r[1],r[2]) for r in d.execute("select id,name_ar,region_id from clubs")}
g=collections.defaultdict(set)
for i,(n,r) in clubs.items(): 
    if d.execute("select 1 from teams where club_id=?",(i,)).fetchone(): g[nz(n)].add(r)
def page(cid):
    n,r=clubs[cid];k=nz(n);fs=have.get(k)
    if os.path.exists(P+'club-c%d.html'%cid): return 'club-c%d.html'%cid
    if not fs: return None
    if len(g[k])>1:
        if r==3: fs=[f for f in fs if f.startswith('club-alex-')]
        elif r==2: fs=[f for f in fs if not f.startswith('club-alex-')]
        else: return None
    return fs[0] if fs else None
team_club={r[0]:r[1] for r in d.execute("select id,club_id from teams")}
TOUR=collections.defaultdict(set)
for _t,_tr in d.execute('select team_id,tournament_id from tournament_teams'): TOUR[_t].add(_tr)
MT={r[0]:(r[1],r[2]) for r in d.execute('select id,team_a_id,team_b_id from matches')}
NAMES=collections.defaultdict(set);ENN=collections.defaultdict(set)
for i,n,dn in d.execute("select id,name_ar,team_display_name from teams"):
    for x in (n,dn):
        if x: NAMES[nz(x)].add(i)
for i,n in d.execute("select id,name_en from names_en where kind='team'"):
    if n: ENN[n.strip().lower()].add(i)
ZR=[('alex',3),('s-alexandria',3),('z-gz',4),('matches-gz',4),('z-giza',4),('z-bhr',5),('z-beheira',5),('z-shq',6),('z-sharqia',6),('z-ps',7),('z-portsaid',7),('z-gh',9),('z-gharbia',9),('z-kfs',10),('z-asy',11),('z-assiut',11),('z-qlr',12),('z-dk',14),('z-dakahlia',14),('z-suez',15),('c-',2),('z-cairo',2),('minis-cairo',2),('minis-giza',4),('minis-dakahlia',14),('en-minis-cairo',2),('en-minis-giza',4),('en-minis-dakahlia',14)]
MREG={r[0]:r[1] for r in d.execute("select m.id,t.region_id from matches m join tournaments t on t.id=m.tournament_id")}
REGNAMES={nz(r[0]) for r in d.execute("select name_ar from regions")}|{nz(r[0]) for r in d.execute("select distinct gov from venue_places where gov is not null")}|{nz(x) for x in ('القاهرة','الجيزة','الإسكندرية','الشرقية','البحيرة','الغربية','بورسعيد','أسيوط','الدقهلية','دمياط','السويس','الإسماعيلية','الأقصر','قنا','القليوبية')}
REGEN={'cairo','giza','alexandria','sharqia','beheira','gharbia','port said','assiut','dakahlia','damietta','suez','ismailia','luxor','qena','qalyubia'}
_RG={r[1]:r[0] for r in d.execute("select id,name_ar from regions")}
VREG={r[0]:_RG.get(r[1]) for r in d.execute("select id,gov from venue_places")}
def ctx(sub,f):
    vm=re.match(r'(?:en-)?v-(\d+)\.html$',f)
    if vm and VREG.get(int(vm.group(1))): return VREG[int(vm.group(1))]
    mm=re.match(r'(?:en-)?m-(\d+)\.html$',f)
    if mm: return MREG.get(int(mm.group(1)))
    if sub.startswith('alex'): return 3
    b=f.replace('en-','',1) if f.startswith('en-') else f
    for p,r in ZR:
        if b.startswith(p) or f.startswith(p): return r
    return None
SK=('script','style','head','title','nav','footer','h1','h2','h3','option','button','summary','textarea','select')
stats=collections.Counter();unres=collections.Counter();left=collections.Counter()
def resolve(tids,region,en,sub):
    cids={team_club[t] for t in tids if t in team_club}
    if region:
        c2={c for c in cids if clubs[c][1]==region}
        if c2: cids=c2
    pgs={page(c) for c in cids}
    if None in pgs: pgs.discard(None) if len(pgs)>1 and not region else None
    if len(pgs)!=1 or None in pgs: return None
    return pgs.pop()
from html.parser import HTMLParser
class PP(HTMLParser):
    def __init__(s,src):
        super().__init__(convert_charrefs=False);s.ina=0;s.sk=0;s.items=[];s.L=[0];s.mid=None;s.an=[]
        for m in re.finditer('\n',src): s.L.append(m.end())
    def handle_starttag(s,t,a):
        for k,v in a:
            if k in('data-mu','href') and v:
                mm=re.search(r'(?:^|/)m-(\d+)\.html',v)
                if mm: s.mid=int(mm.group(1))
        if t=='a': s.ina+=1
        elif t in SK: s.sk+=1
    def handle_endtag(s,t):
        if t=='a': s.ina=max(0,s.ina-1)
        elif t in SK: s.sk=max(0,s.sk-1)
    def handle_data(s,x):
        if s.ina and x.strip() and len(x)<80: s.an.append(x.strip())
        if s.ina or s.sk or not x.strip() or len(x)>80: return
        l,c=s.getpos();o=s.L[l-1]+c
        s.items.append((o,x,s.mid))
def proc(sub,f):
    fp=f'{ROOT}/{sub}/{f}';s=open(fp,encoding='utf8',errors='ignore').read()
    en=sub.startswith('en') or sub=='alex-en/p'
    region=ctx(sub,f);kind='en' if en else 'ar'
    pp=PP(s)
    try: pp.feed(s);pp.close()
    except Exception: return 0
    reps=[]
    UN=set()
    for x_ in pp.an:
        i_=(ENN.get(x_.lower()) if en else (NAMES.get(nz(x_)) if re.search('[\u0600-\u06FF]',x_) else None))
        if i_ and len({team_club[q] for q in i_ if q in team_club})==1: UN.add(next(iter(i_)))
    for o,x,mid in pp.items:
        t_=x.strip();i_=(ENN.get(t_.lower()) if en else (NAMES.get(nz(t_)) if re.search('[\u0600-\u06FF]',t_) else None))
        if i_ and len({team_club[q] for q in i_ if q in team_club})==1: UN.add(next(iter(i_)))
    UT=collections.Counter()
    for u in UN:
        for tr in TOUR.get(u,()): UT[tr]+=1
    def roster(ids):
        sc={}
        for t_ in ids:
            sc[t_]=sum(UT[tr] for tr in TOUR.get(t_,()))
        if not sc: return None
        b=max(sc.values())
        if b<=0: return None
        top=[t_ for t_,v in sc.items() if v==b]
        if len({team_club.get(t_) for t_ in top})!=1: return None
        rest=[v for t_,v in sc.items() if team_club.get(t_)!=team_club.get(top[0])]
        if rest and max(rest)*2>b: return None
        return {top[0]}
    base_mid=int(re.match(r'(?:en-)?m-(\d+)\.html$',f).group(1)) if re.match(r'(?:en-)?m-(\d+)\.html$',f) else None
    for o,x,mid in pp.items:
        mid=mid or base_mid
        if s[o:o+len(x)]!=x: continue
        t=x.strip()
        if (not en and nz(t) in REGNAMES) or (en and t.lower() in REGEN): continue
        if en: ids=ENN.get(t.lower())
        else: ids=NAMES.get(nz(t)) if re.search('[\u0600-\u06FF]',t) else None
        if not ids: continue
        if mid in MT and len({team_club[t] for t in ids if t in team_club})>1:
            i2={t for t in ids if t in MT[mid]}
            if i2: ids=i2
        pg=resolve(ids,region,en,sub)
        if not pg and len({team_club[t] for t in ids if t in team_club})>1:
            r_=roster(ids)
            if r_: pg=resolve(r_,None,en,sub)
        if not pg:
            left[(kind,'no club page / ambiguous')]+=1;unres[t]+=1;continue
        if en:
            if not os.path.exists(f'{ROOT}/en/p/{pg}'): left[(kind,'no English club page')]+=1;unres[t]+=1;continue
            href=('' if sub=='en/p' else '../../en/p/')+pg
        else: href=pg if sub=='p' else '../../p/'+pg
        if pg==f: continue
        i=x.index(t)
        reps.append((o+i,o+i+len(t),'<a class="tl" href="%s">%s</a>'%(href,t)))
    ch=len(reps)
    if ch:
        for a_,b_,r in sorted(reps,reverse=True): s=s[:a_]+r+s[b_:]
        stats[(sub.split('/')[0],re.sub(r'^(en-)?([a-z0-9]+)[-.].*',r'\2',f))]+=ch
        if not DRY: open(fp,'w',encoding='utf8').write(s)
    return ch
tot=0
for sub in ('p','alex/p','en/p','alex-en/p'):
    for f in os.listdir(f'{ROOT}/{sub}'):
        if f.endswith('.html'): tot+=proc(sub,f)
print('linked',tot,'| left',sum(left.values()),dict(left))
print(stats.most_common(12));print('unresolved names',len(unres),unres.most_common(12))
