# -*- coding: utf-8 -*-
"""يشيل من الـsitemaps أي لينك بيرجع لصفحة redirect أو صفحة عليها noindex أو ملف مش موجود.
السبب اللي جوجل بيقول عليه Excluded by noindex / Page with redirect. dry-run افتراضياً."""
import glob, os, re, sys, collections
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); APPLY='--apply' in sys.argv
os.chdir(ROOT)
locs=[]
for sm in sorted(glob.glob('sitemap*.xml')):
    for m in re.finditer(r'<loc>([^<]+)</loc>', open(sm,encoding='utf8').read()):
        locs.append((sm,m.group(1)))
drop=collections.defaultdict(set); why={}
for sm,u in locs:
    if 'egybasketball.com/' not in u: continue
    p=u.split('egybasketball.com/',1)[1]
    if p.endswith('/'): p+='index.html'
    if not os.path.exists(p): drop[sm].add(u); why[u]='missing'; continue
    s=open(p,encoding='utf8',errors='ignore').read()
    if re.search(r'name=["\']robots["\'][^>]*noindex',s): drop[sm].add(u); why[u]='noindex'
    elif 'http-equiv="refresh"' in s or '<title>Redirect' in s: drop[sm].add(u); why[u]='redirect'
tot=0
for sm,urls in drop.items():
    s=open(sm,encoding='utf8').read()
    for u in urls:
        s=re.sub(r'<url>\s*<loc>'+re.escape(u)+r'</loc>.*?</url>\s*','',s,flags=re.S)
        tot+=1
    if APPLY: open(sm,'w',encoding='utf8').write(s)
    print(('pruned ' if APPLY else 'would prune ')+sm, len(urls), collections.Counter(why[u] for u in urls))
print(tot,'urls')
