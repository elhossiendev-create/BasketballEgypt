# -*- coding: utf-8 -*-
import re,glob,os,urllib.parse
pats=['p/player-*.html','en/p/en-player-*.html','p/record-*.html','en/p/en-record-*.html',
      'p/s-port-said-*.html','en/p/en-s-port-said-*.html']
files=[]
for p in pats: files+=sorted(glob.glob(p))
print('files',len(files))
n_txt=n_club=0
for f in files:
    h=open(f,encoding='utf8').read(); o=h
    m=re.search(r'<title>(.*?)</title>',h,re.S)
    title=m.group(1).strip()
    base=re.sub(r'\s*\|\s*Egy Basketball\s*$','',title)
    share=base+' | Egy Basketball'
    enc=urllib.parse.quote(share,safe='')
    si=h.find('<div class="nsh"'); sj=h.find('</div>',si)
    if si>0:
        row=h[si:sj]
        new,nn=re.subn(r'text=[^&"]*','text='+enc,row)
        if nn: n_txt+=1
        h=h[:si]+new+h[sj:]
    # club links -> absolute with .html
    h,nc=re.subn(r'href="(club-[a-z0-9-]+)"',r'href="https://egybasketball.com/p/\1.html"',h)
    n_club+=nc
    if h!=o: open(f,'w',encoding='utf8').write(h)
print('share text fixed on',n_txt,'club links fixed',n_club)
