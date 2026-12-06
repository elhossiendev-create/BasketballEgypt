# -*- coding: utf-8 -*-
"""Point team links inside youth competition pages (AR) to the team's page in THAT competition/category.
Reads /tmp/central/linkmap_<region>.json written by gen_team_pages.py (page -> {team name -> slug}); only links whose target exists; U13 and younger never have team pages.
usage: relink_youth.py ROOT"""
import re,sys,json,glob,os,html
ROOT=sys.argv[1].rstrip('/'); P=ROOT+'/p/'
ch=0;pg=0;miss=[]
for lf in sorted(glob.glob('/tmp/central/linkmap_*.json')):
    for page,m in json.load(open(lf)).items():
        f=P+page
        if not os.path.exists(f): continue
        s=open(f,encoding='utf-8').read()
        def rl(x):
            global ch
            name=html.unescape(x[3]).strip(); h=x[2]
            if re.search(r'-u\d\d-(boys|girls)',h): return x[0]
            t=m.get(name)
            if t and os.path.exists(P+t) and t!=h: ch+=1; return '%s%s%s'%(x[1],t,x[4])
            if not t: miss.append((page,name))
            return x[0]
        n=re.sub(r'(<a [^>]*?href=")(t-[^"#]+\.html)("[^>]*>)([^<]*)(</a>)',lambda x:rl((x[0],x[1],x[2],x[4],x[3]+x[4].replace(x[4],'')+x[5]) ) if False else rl2(x),s) if False else None
        # simple explicit implementation
        out=[];pos=0
        for x in re.finditer(r'(<a [^>]*?href=")(t-[^"#]+\.html)("[^>]*>)([^<]*)</a>',s):
            name=html.unescape(x[4]).strip(); h=x[2]
            if re.search(r'-u\d\d-(boys|girls)',h): continue
            t=m.get(name)
            if t and os.path.exists(P+t) and t!=h:
                out.append((x.start(2),x.end(2),t)); ch+=1
            elif not t: miss.append((page,name))
        if out:
            for a,b,t in reversed(out): s=s[:a]+t+s[b:]
            open(f,'w',encoding='utf-8').write(s); pg+=1
print('pages',pg,'links changed',ch,'unmatched names',len(set(miss)))
import collections
c=collections.Counter(n for _,n in miss); print(c.most_common(12))
