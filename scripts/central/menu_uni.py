# -*- coding: utf-8 -*-
"""Add "كرة السلة الجامعية" to the Arabic "البطولات" menu on every page. Idempotent. Usage: menu_uni.py ROOT"""
import re,sys,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
pat=re.compile(r"(<summary>البطولات</summary><div class=(['\"])sub\2><a href=(['\"])((?:\.\./|p/)?)tournaments\.html\3>كل البطولات</a>)")
n=0
for dp,_,fs in os.walk(ROOT):
    if '/.git' in dp: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f)
        s=open(p,encoding='utf-8',errors='surrogateescape').read()
        if 'university-basketball.html' in s.split('</nav>')[0] if '</nav>' in s else False: pass
        def rep(m):
            if 'university-basketball.html' in s[m.end():m.end()+200]: return m.group(0)
            q=m.group(3);pre=m.group(4)
            return m.group(1)+"<a href=%s%suniversity-basketball.html%s>كرة السلة الجامعية</a>"%(q,pre,q)
        t=pat.sub(rep,s,count=1)
        if t!=s:
            open(p,'w',encoding='utf-8',errors='surrogateescape').write(t);n+=1
print('menu uni updated pages',n)
