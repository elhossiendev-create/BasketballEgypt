# -*- coding: utf-8 -*-
"""Normalise social meta so every page carries its OWN title and description."""
import re,sys,glob
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
D=re.compile(r'<meta data-seo="1" name="description" content="([^"]*)"')
O=re.compile(r'<meta property="og:description" content="([^"]*)"')
OT=re.compile(r'<meta property="og:title" content="([^"]*)"')
TD=re.compile(r'<meta name="twitter:description" content="([^"]*)"')
TT=re.compile(r'<meta name="twitter:title" content="([^"]*)"')
TI=re.compile(r'<title>(.*?)</title>',re.S)
def esc(s): return s.replace('&','&amp;').replace('"','&quot;')
changed=0; scanned=0
for f in glob.glob(R+'p/*.html')+glob.glob(R+'en/p/*.html'):
    s=open(f,encoding='utf-8',errors='ignore').read(); scanned+=1
    d=D.search(s); t=TI.search(s)
    if not d or not t: continue
    desc=d.group(1); title=t.group(1).strip(); new=s
    for rx,val,rep in ((O,desc,'<meta property="og:description" content="%s"'),(TD,desc,'<meta name="twitter:description" content="%s"'),(TT,title,'<meta name="twitter:title" content="%s"'),(OT,title,'<meta property="og:title" content="%s"')):
        m=rx.search(new)
        if m and m.group(1)!=val: new=rx.sub(lambda mm,r=rep,v=val:r%esc(v),new,count=1)
    if new!=s: open(f,'w',encoding='utf-8').write(new); changed+=1
print('scanned %d pages, normalised %d'%(scanned,changed))
