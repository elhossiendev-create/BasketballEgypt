# -*- coding: utf-8 -*-
"""Club page titles + meta descriptions (Arabic p/club-c*.html and English
en/p/club-*.html) from DB counts. Owner-approved SEO pass 2026-12-07:
title <= 60 chars incl. brand, description 140-155 chars, real numbers only.
usage: titles_clubs.py ROOT"""
import os,re,sys,html,sqlite3
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db').cursor()
NE={}
for k,i,n in db.execute("select kind,id,name_en from names_en"): NE[(k,i)]=n
RE_=dict(db.execute("select id,name_en from regions"))
REG_AR=dict(db.execute("select id,name_ar from regions"))
def counts(path):
    h=open(path,encoding='utf-8').read()
    lis=re.findall(r'<li>(.*?)</li>',h,re.S)
    teams=set();comps=set()
    for li in lis:
        txt=re.sub(r'<[^>]+>',' ',li)
        parts=re.split(r'\s+في\s+| in ',txt)
        if len(parts)==2:
            teams.add(parts[0].strip());comps.add(parts[1].strip())
    return (len(teams),len(comps)) if teams else (len(lis),0)
def fit_desc(core,extras,lo=140,hi=155):
    d=core
    for e in extras:
        if len(d)>hi: break
        cand=d+e
        if len(cand)<=hi: d=cand
        elif lo<=len(d)<=hi: break
    return d if lo<=len(d)<=hi else None
def fit(cands,limit=60):
    for c in cands:
        if len(c)<=limit: return c
    return cands[-1][:limit]
def set_head(path,title,desc):
    h=open(path,encoding='utf-8').read(); o=h
    h=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(title,quote=False),h,count=1)
    h=re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h,count=1)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):title["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(title,quote=True)+m.group(2),h)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h)
    if h!=o: open(path,'w',encoding='utf-8').write(h); return 1
    return 0
BR=' | Egy Basketball'
n=0;bad=[]
for cid,nm_ar,reg in db.execute("select id,name_ar,region_id from clubs"):
    fa=ROOT+'/p/club-c%d.html'%cid
    fe=ROOT+'/en/p/club-c%d.html'%cid
    src=fa if os.path.exists(fa) else (fe if os.path.exists(fe) else None)
    if not src: continue
    nt,ntr=counts(src)
    if nt==0: continue
    if os.path.exists(fa):
        zone=REG_AR.get(reg,'مصر')
        t=fit(['%s: النتائج والفرق %d والبطولات%s'%(nm_ar,nt,BR),
               '%s: النتائج و%d فريق%s'%(nm_ar,nt,BR),
               '%s: النتائج والفرق%s'%(nm_ar,BR)])
        d=fit_desc('%s في كرة السلة المصرية 2026/2027: %d فريق في %d بطولة بمنطقة %s.'%(nm_ar,nt,ntr,zone),
                   [' بالنتائج والترتيب والمباريات القادمة.',' كل النتائج والترتيب والمباريات القادمة على Egy Basketball.',' كل النتائج والترتيب والمباريات القادمة لكل الفئات السنية.'])
        if d: n+=set_head(fa,t,d)
        else: bad.append(('ar',cid,len('%s: %d فريق في %d بطولة بمنطقة %s.'%(nm_ar,nt,ntr,zone))))
    if os.path.exists(fe):
        en=NE.get(('club',cid)) or nm_ar
        zone=RE_.get(reg,'Egypt')
        t=fit(['%s: teams, results and fixtures%s'%(en,BR),
               '%s: teams and results%s'%(en,BR),
               '%s: results 2026/2027%s'%(en,BR)])
        d=fit_desc('%s basketball club in the %s zone: %d teams in %d competitions in 2026/2027.'%(en,zone,nt,ntr),
                   [' Results, standings and fixtures.',' Every result, standing and fixture, updated from the league data.',' Every result, standing and fixture for all age groups.'])
        if d: n+=set_head(fe,t,d)
        else: bad.append(('en',cid,len('%s basketball club in the %s zone.'%(en,zone))))
print('pages updated',n,'skipped',len(bad),bad[:3])
