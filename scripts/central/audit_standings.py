import re,glob,sys,json,collections
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
def txt(x):return re.sub(r'\s+',' ',re.sub('<[^>]+>','',x)).strip()
def num(x):
    try:return int(x)
    except:return None
def tables(s):
    for m in re.finditer(r'<table.*?</table>',s,re.S):
        t=m.group(0);rows=[]
        for r in re.findall(r'<tr.*?</tr>',t,re.S):
            rows.append(re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S))
        yield m.start(),rows
def audit(f):
    s=open(f,encoding='utf8').read()
    en='/en/' in f or f.startswith(ROOT+'/en') or 'alex-en' in f
    groups=[];cur=None;orphan=0;pending=[];lastres=False;ax='alex' in f
    for pos,rows in tables(s):
        if not rows:continue
        h=[txt(x) for x in rows[0]]
        if len(h)==9 and h[2] in('لعب','P'):
            st=[]
            for r in rows[1:]:
                c=[txt(x) for x in r]
                if len(c)==9 and num(c[2]) is not None:st.append(c)
            cur={'st':st,'res':[],'pos':pos};groups.append(cur)
            if ax:
                if lastres:pending=[];lastres=False
                pending.append(cur)
        elif len(h)>=3 and h[1] in('النتيجة','Score') and h[0] in('الفريق الأول','Team 1'):
            rr=[]
            for r in rows[1:]:
                if len(r)<3:continue
                a=txt(r[0]);sc=re.sub('<[^>]+>','',r[1]);b=txt(r[2])
                m=re.fullmatch(r'\s*(\d+)\s*-\s*(\d+)\s*(?:\(.*\))?\s*',sc)
                if not m:continue
                x,y=int(m.group(1)),int(m.group(2))
                if cur is None:orphan+=1;continue
                rr.append((a,b,x,y,('انسحاب' in sc or 'walkover' in sc.lower() or 'forfeit' in sc.lower())))
            if ax:
                for G in pending:G['res'].extend(rr)
                lastres=True
            elif cur is not None:cur['res'].extend(rr)
    return groups,orphan,en
def compute(res,flip):
    T=collections.defaultdict(lambda:[0,0,0,0,0,0])  # p w l pf pa pts
    for a,b,x,y,wo in res:
        if flip:x,y=y,x   # AR text lists away score first
        ta,tb=T[a],T[b]
        for t,f,ag in((ta,x,y),(tb,y,x)):
            t[0]+=1;t[3]+=f;t[4]+=ag
        if x>y:w,l=ta,tb
        else:w,l=tb,ta
        w[1]+=1;l[2]+=1;w[5]+=2;l[5]+=(0 if wo else 1)
    return T
out=[]
files=sorted(glob.glob(ROOT+'/p/*.html')+glob.glob(ROOT+'/en/p/*.html')+glob.glob(ROOT+'/alex/p/*.html')+glob.glob(ROOT+'/alex-en/p/*.html'))
tot=collections.Counter()
for f in files:
    g,orph,en=audit(f)
    rel=f[len(ROOT)+1:]
    if orph:tot['orphan_results_pages']+=1
    for gi,G in enumerate(g):
        if not G['st']:continue
        tot['standings_tables']+=1
        if not G['res']:tot['no_results_tables']+=1;continue
        names=[c[1] for c in G['st']]
        if 'alex' in rel:
            G['res']=[r for r in G['res'] if r[0] in names and r[1] in names]
            if not G['res']:tot['no_results_tables']+=1;continue
        best=None
        for flip in((False,) if en else (True,False)):
            T=compute(G['res'],flip);bad=[]
            for c in G['st']:
                n=c[1];v=T.get(n)
                tab=[num(c[2]),num(c[3]),num(c[4]),num(c[5]),num(c[6]),num(c[8])]
                if v is None:
                    bad.append((n,'team missing from results',tab,None));continue
                if tab!=v:bad.append((n,'diff',tab,v))
            missing=[n for n in T if n not in names]
            if best is None or len(bad)<len(best[1]):best=(flip,bad,missing)
        flip,bad,missing=best
        tot['checked']+=1
        if bad or missing:
            tot['mismatch']+=1
            out.append({'page':rel,'table':gi,'flip':flip,'bad':bad,'extra_teams':missing,'results':len(G['res'])})
        else:
            tot['ok']+=1
            if not en and not flip:tot['ok_only_unflipped']+=1
json.dump({'totals':tot,'out':out},open('/tmp/audit/audit.json','w'),ensure_ascii=False,indent=1)
print(dict(tot))
