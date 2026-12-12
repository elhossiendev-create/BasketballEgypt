# -*- coding: utf-8 -*-
"""Club pages: one canonical page per club. The slug pages (club-<slug>.html) carry the tables;
the numeric stubs (club-c<id>.html) are the thin duplicates. For every club that has a slug page,
the numeric stub gets noindex,follow and a canonical pointing at the slug page. Idempotent.
Usage: clubs_canonical.py ROOT"""
import glob, os, re, sqlite3, sys, html
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
def norm(x):
    x=re.sub(r'\(.*?\)','',x or ''); x=re.sub(r'[\u064B-\u0652]','',x)
    x=x.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    return re.sub(r'\s+',' ',x).strip()
slug_by_name={}
for f in sorted(glob.glob(ROOT+'/p/club-*.html')):
    base=os.path.basename(f)
    if re.match(r'club-c\d+\.html$',base): continue
    s=open(f,encoding='utf-8').read()
    m=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S)
    if not m: continue
    n=norm(re.sub('<[^>]+>','',m.group(1)))
    if n and n not in slug_by_name: slug_by_name[n]=base
changed=0; mapping={}
for c in db.execute("select id,name_ar from clubs"):
    slug=slug_by_name.get(norm(c['name_ar']))
    if not slug: continue
    mapping[c['id']]=slug
    p=ROOT+'/p/club-c%d.html'%c['id']
    if not os.path.exists(p): continue
    s=open(p,encoding='utf-8').read(); o=s
    s=re.sub(r'<meta name="robots" content="[^"]*">',
             '<meta name="robots" content="noindex,follow">', s, count=1)
    if 'name="robots"' not in s:
        s=s.replace('</head>','<meta name="robots" content="noindex,follow">\n</head>',1)
    s=re.sub(r'<link[^>]*rel="canonical"[^>]*>',
             '<link rel="canonical" href="https://egybasketball.com/p/%s">'%slug, s, count=1)
    if s!=o:
        open(p,'w',encoding='utf-8').write(s); changed+=1
print('slug pages',len(slug_by_name),'clubs matched',len(mapping),'numeric stubs updated',changed)
import json
json.dump({str(k):v for k,v in mapping.items()}, open('/tmp/central/club_slug_map.json','w'), ensure_ascii=False)
