# -*- coding: utf-8 -*-
import re,os,glob,collections,json
R='/tmp/gm'
pages=sorted(glob.glob(R+'/**/*.html',recursive=True))
allfiles=set()
for dp,dn,fn in os.walk(R):
    if '.git' in dp.split(os.sep): continue
    for f in fn:
        allfiles.add(os.path.relpath(os.path.join(dp,f),R))
files={os.path.relpath(p,R) for p in pages}
HREF=re.compile(r'(?:href|src|xlink:href)=["\']([^"\']+)["\']')
broken=collections.Counter(); bypage=collections.defaultdict(list)
anchors_missing=collections.Counter(); selfreal=collections.Counter()
for p in pages:
    rel=os.path.relpath(p,R)
    try: h=open(p,encoding='utf8').read()
    except: continue
    for m in HREF.finditer(h):
        u=m.group(1).strip()
        if not u: continue
        if u.startswith(('mailto:','tel:','sms:','javascript:','data:')): continue
        if u.startswith(('http://','https://')):
            host=re.sub(r'^https?://','',u).split('/')[0]
            if host not in ('egybasketball.com','www.egybasketball.com'): continue
            u='/'+u.split('/',3)[3] if u.count('/')>=3 else '/'
        anch=''
        if '#' in u: u,anch=u.split('#',1)
        u=u.split('?')[0]
        if u=='' :
            if anch:
                if 'id="%s"'%anch not in h and "id='%s'"%anch not in h:
                    anchors_missing['%s#%s'%(rel,anch)]+=1; bypage[rel].append('ANCHOR #'+anch)
            continue
        if u.startswith('/'): path=u[1:]
        else: path=os.path.normpath(os.path.join(os.path.dirname(rel),u))
        if path.startswith('../'): continue
        ok = path in allfiles or path.rstrip('/')+'/index.html' in allfiles or (path in ('','.')) 
        if not ok:
            broken[path]+=1; bypage[rel].append(u+('#'+anch if anch else ''))
            continue
        if path==rel and not anch:
            selfreal[rel]+=1
        if anch:
            tgt=path if path in files else (path.rstrip('/')+'/index.html' if path.rstrip('/')+'/index.html' in files else None)
            if tgt and tgt!=rel:
                th=open(os.path.join(R,tgt),encoding='utf8').read()
                if 'id="%s"'%anch not in th and "id='%s'"%anch not in th:
                    anchors_missing['%s#%s'%(path,anch)]+=1; bypage[rel].append('ANCHOR %s#%s'%(u,anch))
def cat(u):
    if re.search(r'(^|/)t-[^/]+\.html$',u): return 'team'
    if re.search(r'club-[^/]+\.html$',u): return 'club'
    if re.search(r'(^|/)m-\d+\.html$',u): return 'match'
    if re.search(r'(^|/)st-\d+\.html$',u): return 'standing'
    if re.search(r'(^|/)c-[^/]+\.html$',u): return 'championship'
    if 'news' in u: return 'news'
    if re.search(r'\.(css|js|svg|png|jpg|ico|woff2?)$',u): return 'asset'
    return 'other'
bycat=collections.Counter(); inst=collections.Counter(); samp=collections.defaultdict(list)
for u,n in broken.items():
    c=cat(u); bycat[c]+=1; inst[c]+=n
    if len(samp[c])<15: samp[c].append((n,u))
out={'pages':len(pages),'broken_distinct':len(broken),'broken_instances':sum(broken.values()),
 'by_category':dict(bycat),'instances_by_category':dict(inst),
 'samples':{k:v for k,v in samp.items()},
 'anchors_missing':dict(anchors_missing.most_common(40)),
 'self_real_pages':len(selfreal),'self_real_total':sum(selfreal.values())}
json.dump(out,open('/tmp/audit2.json','w'),ensure_ascii=False,indent=1)
json.dump(bypage,open('/tmp/audit2_by_page.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(broken),open('/tmp/audit2_broken.json','w'),ensure_ascii=False)
print('pages',len(pages),'broken distinct',len(broken),'instances',sum(broken.values()))
print('by cat',dict(bycat)); print('inst',dict(inst))
print('anchors missing total',sum(anchors_missing.values()),'distinct',len(anchors_missing))
print('real self-link pages',len(selfreal),'total',sum(selfreal.values()))
