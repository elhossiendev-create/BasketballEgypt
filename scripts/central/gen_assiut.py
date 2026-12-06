# -*- coding: utf-8 -*-
"""Adds the Assiut block to p/regions.html (links to the comp pages built by comp_page_gen). Idempotent."""
import re,sys,os
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
L=[('u14-boys','ناشئين تحت 14 سنة'),('u14-girls','ناشئات تحت 14 سنة'),('u16-boys','ناشئين تحت 16 سنة'),('u16-girls','ناشئات تحت 16 سنة'),('u18-boys','ناشئين تحت 18 سنة')]
links=['<a class="tl" href="z-asy-%s.html">%s</a>'%(c,n) for c,n in L if os.path.exists(R+'p/z-asy-%s.html'%c)]
if os.path.exists(R+'p/z-asy-first-b-men.html'): links.append('<a class="tl" href="z-asy-first-b-men.html">الدرجة الأولى ب رجال (المجموعة الثالثة)</a>')
r=open(R+'p/regions.html',encoding='utf8').read()
r=re.sub(r'<!--ASY-->.*?<!--/ASY-->','',r,flags=re.S)
blk='<!--ASY--><h2>منطقة أسيوط</h2><p>%s</p><!--/ASY-->'%' | '.join(links)
m=re.search(r'<!--/KFS-->',r)
r=r[:m.end()]+blk+r[m.end():]
QL=[('u16-boys','ناشئين تحت 16 سنة'),('u16-girls','ناشئات تحت 16 سنة'),('u18-boys','ناشئين تحت 18 سنة')]
ql=['<a class="tl" href="z-qlr-%s.html">%s</a>'%(c,n) for c,n in QL if os.path.exists(R+'p/z-qlr-%s.html'%c)]
r=re.sub(r'<!--QLR-->.*?<!--/QLR-->','',r,flags=re.S)
if ql:
    m=re.search(r'<!--/ASY-->',r); r=r[:m.end()]+'<!--QLR--><h2>منطقة قنا والأقصر والبحر الأحمر</h2><p>%s</p><!--/QLR-->'%' | '.join(ql)+r[m.end():]
uni=os.path.exists(R+'p/z-uni-women-a.html')
r=re.sub(r'<!--UNI-->.*?<!--/UNI-->','',r,flags=re.S)
if uni:
    m=re.search(r'<!--/QLR-->',r); r=r[:m.end()]+'<!--UNI--><h2>أولمبياد الجامعات المصرية</h2><p><a class="tl" href="z-uni-women-a.html">دوري كرة السلة طالبات المستوى الأول (A)</a></p><!--/UNI-->'+r[m.end():]
open(R+'p/regions.html','w',encoding='utf8').write(r); print('asy ok',len(links),len(ql))
