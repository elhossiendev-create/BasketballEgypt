"""Recompute standings tables on c-* pages from the results listed on the same page.
Only tables whose results list is consistent (no foreign teams) and that are not in review_tables.json are rewritten.
usage: standings_auto.py ROOT [--dry] [--mkreview]"""
import re,glob,sys,json,collections,os
ROOT=sys.argv[1].rstrip('/');DRY='--dry' in sys.argv;MK='--mkreview' in sys.argv
RV='/tmp/central/review_tables.json'
def txt(x):return re.sub(r'\s+',' ',re.sub('<[^>]+>','',x)).strip()
def num(x):
    try:return int(x)
    except:return None
def compute(res,flip):
    T=collections.defaultdict(lambda:[0,0,0,0,0,0])
    for a,b,x,y,wo in res:
        if flip:x,y=y,x
        for t,f,ag in((T[a],x,y),(T[b],y,x)):t[0]+=1;t[3]+=f;t[4]+=ag
        w,l=(T[a],T[b]) if x>y else (T[b],T[a]);w[1]+=1;l[2]+=1;w[5]+=2;l[5]+=(0 if wo else 1)
    return T
def key(page,names):return page+'|'+','.join(sorted(names))
review=set(json.load(open(RV))) if os.path.exists(RV) else set()
newreview=set();stats=collections.Counter();files=0;rank_changes=[]
for f in sorted(glob.glob(ROOT+'/p/c-u*.html')+glob.glob(ROOT+'/en/p/en-c-u*.html')):
    en='/en/p/' in f;s=open(f,encoding='utf8').read();page=os.path.basename(f)
    ms=list(re.finditer(r'<table.*?</table>',s,re.S));cur=None;groups=[]
    for m in ms:
        rows=re.findall(r'<tr.*?</tr>',m.group(0),re.S)
        if not rows:continue
        h=[txt(x) for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',rows[0],re.S)]
        if len(h)==9 and h[2] in('لعب','P'):
            cur={'m':m,'res':[]};groups.append(cur)
        elif len(h)>=3 and h[1] in('النتيجة','Score') and h[0] in('الفريق الأول','Team 1') and cur is not None:
            for r in rows[1:]:
                c=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)
                if len(c)<3:continue
                mm=re.fullmatch(r'\s*(\d+)\s*-\s*(\d+)\s*(?:\(.*\))?\s*',re.sub('<[^>]+>','',c[1]))
                if mm:cur['res'].append((txt(c[0]),txt(c[2]),int(mm.group(1)),int(mm.group(2)),'انسحاب' in c[1] or 'alk' in c[1] or 'orfeit' in c[1]))
    out=s;edits=[]
    for G in groups:
        m=G['m'];tb=m.group(0);rws=re.findall(r'<tr.*?</tr>',tb,re.S)
        st=[(r,[txt(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]) for r in rws[1:]]
        st=[(r,c) for r,c in st if len(c)==9 and num(c[2]) is not None]
        names=[c[1] for r,c in st]
        if not st or not G['res']:stats['no_results']+=1;continue
        stats['tables']+=1
        T=compute(G['res'],not en)
        k=key(page,names)
        if any(t not in names for t in T) or any(n not in T for n in names):
            stats['skip_mixed']+=1;newreview.add(k);continue
        pub=[[num(c[2]),num(c[3]),num(c[4]),num(c[5]),num(c[6]),num(c[8])] for r,c in st]
        comp=[T[n] for n in names]
        if pub!=comp:newreview.add(k)
        if k in review or (pub!=comp and MK):
            stats['review_skip']+=1;continue
        # rewrite
        oldorder=sorted(range(len(names)),key=lambda i:num(st[i][1][0]) or 99)
        order=sorted(range(len(names)),key=lambda i:(-comp[i][5],oldorder.index(i)))  # ties keep the published order (tie rule is the federation's call)
        if order!=oldorder:rank_changes.append((page,names[order[0]]))
        if pub==comp and order==oldorder:stats['already_ok']+=1;continue
        newrows=[]
        for pos,i in enumerate(order,1):
            r,c=st[i];v=comp[i];d=v[3]-v[4]
            vals=[str(pos),None,str(v[0]),str(v[1]),str(v[2]),str(v[3]),str(v[4]),str(d),str(v[5])]
            k2=[0]
            def rep(mm):
                j=k2[0];k2[0]+=1
                if vals[j] is None:return mm.group(0)
                inner=re.sub(r'(>)\s*-?\d+\s*(<)',r'\g<1>'+vals[j]+r'\2',mm.group(0)) if '<b>' in mm.group(0) else re.sub(r'(<td[^>]*>)\s*-?\d+\s*(</td>)',r'\g<1>'+vals[j]+r'\2',mm.group(0))
                return inner
            newrows.append(re.sub(r'<td[^>]*>.*?</td>',rep,r,flags=re.S))
        edits.append((st,newrows));stats['rewritten']+=1
    if edits and not DRY:
        for st,newrows in edits:
            # replace old rows (in original order of appearance) by new rows sequentially
            first=out.find(st[0][0])
            seg_end=out.find(st[-1][0],first)+len(st[-1][0])
            out=out[:first]+''.join(newrows)+out[seg_end:]
        open(f,'w',encoding='utf8').write(out);files+=1
if MK:json.dump(sorted(newreview),open(RV,'w'),ensure_ascii=False,indent=0);print('review list',len(newreview))
print(dict(stats),'files',files,'rank_changes',rank_changes[:10],len(rank_changes))
