"""Strip every robots noindex tag site-wide and make sure each page has a self-canonical.
User instruction 2026-12-03: remove all noindex (incl. deferred preview pages). Idempotent."""
import os,re,sys
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
BASE='https://egybasketball.com/'
changed=canon=0; files=0
pat=re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>',re.I)
for dp,dn,fn in os.walk(ROOT):
    if '/.' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read(); o=s
        if dp.rstrip('/').endswith('/p') and (f=='legends.html' or f.startswith('legend-')): continue  # legends section hidden (user 2026-12-04): keep noindex
        def fix(m):
            tag=m.group(0)
            if 'noindex' not in tag.lower(): return tag
            # drop the noindex directive, keep the rest if any
            new=re.sub(r'noindex\s*,?','',tag,flags=re.I)
            new=re.sub(r'content=["\']\s*,\s*',  'content="', new)
            new=re.sub(r'content=["\']\s*["\']','',new)
            return new if 'content=' in new else ''
        s=pat.sub(fix,s)
        if 'noindex' in s.lower() and 'robots' in s.lower():
            s=re.sub(r'(<meta[^>]+name=["\']robots["\'][^>]*content=["\'][^"\']*)noindex',r'\1index',s,flags=re.I)
        rel=os.path.relpath(p,ROOT).replace(os.sep,'/')
        if 'rel="canonical"' not in s and 'http-equiv="refresh"' not in s[:600]:
            s=s.replace('</head>','<link rel="canonical" href="%s%s">\n</head>'%(BASE,'' if rel=='index.html' else rel),1)
            canon+=1
        if s!=o:
            open(p,'w',encoding='utf8').write(s); changed+=1
        files+=1
print('pages scanned',files,'files changed',changed,'canonicals added',canon)
