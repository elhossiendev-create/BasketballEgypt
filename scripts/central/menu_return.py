# -*- coding: utf-8 -*-
"""Adds the "ارجع للباسكت" link after the Arabic "الأكاديميات" menu link on every page. Idempotent. Usage: menu_return.py ROOT"""
import re,sys,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
pat=re.compile(r"<a href=(['\"])([^'\"]*?)rent-academies\.html\1>الأكاديميات</a>")
n=0
for dp,_,fs in os.walk(ROOT):
    if '/.git' in dp: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f)
        s=open(p,encoding='utf-8',errors='surrogateescape').read()
        if 'rent-academies.html' not in s: continue
        def rep(m):
            if 'return-to-basket.html' in s[m.end():m.end()+160]: return m.group(0)
            q,pre=m.groups()
            return m.group(0)+"<a href=%s%sreturn-to-basket.html%s>ارجع للباسكت</a>"%(q,pre,q)
        t=pat.sub(rep,s)
        if t!=s: open(p,'w',encoding='utf-8',errors='surrogateescape').write(t);n+=1
print('return menu pages',n)
