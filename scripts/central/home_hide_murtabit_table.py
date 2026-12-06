# -*- coding: utf-8 -*-
"""Remove the Murtabit (men) final standings table from the homepage Standings card (AR + EN). Own pages untouched. Idempotent. Usage: home_hide_murtabit_table.py ROOT"""
import re,sys
R=sys.argv[1].rstrip('/')
n=0
for f in (R+'/index.html',R+'/en/index.html'):
    try: s=open(f,encoding='utf8').read()
    except FileNotFoundError: continue
    t=re.sub(r'<small><a href="(?:\.\./)?p/(?:en-)?standings\.html#d-premier"[^>]*>(?:دوري المرتبط|Murtabit League)[^<]*</a></small><table>.*?</table>(?:<div style="height:10px"></div>)?','',s,count=1,flags=re.S)
    if t!=s: open(f,'w',encoding='utf8').write(t); n+=1
print('murtabit table removed from',n,'pages')
