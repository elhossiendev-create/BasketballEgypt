# -*- coding: utf-8 -*-
"""Add the per-zone minis links to the "Matches" menu on every page (Arabic + English). Idempotent. Usage: menu_minis.py ROOT"""
import re,sys,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
AR=[('cairo','مباريات براعم القاهرة'),('giza','مباريات براعم الجيزة'),('dakahlia','مباريات براعم الدقهلية ودمياط')]
EN=[('cairo','Cairo minis matches'),('giza','Giza minis matches'),('dakahlia','Dakahlia and Damietta minis matches')]
pat=re.compile(r"<a href=(['\"])((?:\.\./|p/|en/p/)?)(en-)?matches\.html\1>(المباريات القادمة|Upcoming matches)</a>")
n=0
for dp,_,fs in os.walk(ROOT):
    if '/.git' in dp: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f)
        s=open(p,encoding='utf-8',errors='surrogateescape').read()
        if 'summary>' not in s or 'matches.html' not in s: continue
        def rep(m):
            q,pre,en,_t=m.groups()
            if m.string.startswith('minis',m.end()) : return m.group(0)
            L=EN if en else AR
            add=''.join("<a href=%s%s%s%s.html%s>%s</a>"%(q,pre.replace('p/','p/') ,('en-minis-' if en else 'minis-'),z,q,t) for z,t in L)
            return m.group(0)+add
        t=pat.sub(lambda m: m.group(0) if ('minis-cairo' in s[m.end():m.end()+120]) else rep(m),s)
        if t!=s:
            open(p,'w',encoding='utf-8',errors='surrogateescape').write(t);n+=1
print('menu updated pages',n)
