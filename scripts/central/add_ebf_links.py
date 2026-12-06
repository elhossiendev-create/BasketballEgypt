# -*- coding: utf-8 -*-
"""Adds an EBF block (Egypt Cups draws + Premier women / Murtabit U16 girls round 2) to p/results.html, idempotent. Usage: ROOT"""
import re,sys,os
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
L=[('z-ebf-cup-u14-girls','كأس مصر ناشئات تحت 14 سنة'),('z-ebf-cup-u14-boys','كأس مصر ناشئين تحت 14 سنة'),('z-ebf-cup-u18-girls','كأس مصر ناشئات تحت 18 سنة'),('z-ebf-cup-u20-girls','كأس مصر آنسات تحت 20 سنة'),('z-ebf-cup-u20-boys','كأس مصر شباب تحت 20 سنة'),('z-ebf-murtabit-r8','دوري المرتبط: سيدات وناشئات تحت 16 سنة - دور الـ8')]
L=[(f,n) for f,n in L if os.path.exists(R+'p/'+f+'.html')]
p=R+'p/results.html'; s=open(p,encoding='utf8').read()
s=re.sub(r'<!--EBF-->.*?<!--/EBF-->','',s,flags=re.S)
if L:
    b='<!--EBF--><details class="grp" id="e-ebf" open><summary>كأس مصر ودور الـ8 (قرعات الاتحاد 2026/27)</summary><div class="gin"><p>'+' | '.join('<a class="tl" href="%s.html">%s</a>'%x for x in L)+'</p></div></details><!--/EBF-->'
    k='<details class="grp" id="d-premier" open>'; assert k in s
    s=s.replace(k,b+k,1)
open(p,'w',encoding='utf8').write(s); print('ebf links',len(L))
