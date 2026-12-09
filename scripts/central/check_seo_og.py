# -*- coding: utf-8 -*-
"""Fail the build when a page's social meta does not carry that page's own title and description."""
import re,sys,glob
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
D=re.compile(r'<meta data-seo="1" name="description" content="([^"]*)"')
O=re.compile(r'<meta property="og:description" content="([^"]*)"')
OT=re.compile(r'<meta property="og:title" content="([^"]*)"')
TD=re.compile(r'<meta name="twitter:description" content="([^"]*)"')
TT=re.compile(r'<meta name="twitter:title" content="([^"]*)"')
TI=re.compile(r'<title>(.*?)</title>',re.S)
bad=[]
for f in glob.glob(R+'p/*.html')+glob.glob(R+'en/p/*.html'):
    s=open(f,encoding='utf-8',errors='ignore').read()
    d=D.search(s); t=TI.search(s)
    if not d or not t: continue
    desc=d.group(1); title=t.group(1).strip()
    for rx,val,label in ((O,desc,'og:description'),(TD,desc,'twitter:description'),(TT,title,'twitter:title'),(OT,title,'og:title')):
        m=rx.search(s)
        if m and m.group(1)!=val: bad.append((f,label,m.group(1)[:50],val[:50]))
print('SEO meta check: %d mismatches'%len(bad))
for f,l,got,want in bad[:15]: print('  %s [%s]'%(f,l))
sys.exit(1 if bad else 0)
