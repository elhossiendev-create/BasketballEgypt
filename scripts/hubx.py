# -*- coding: utf-8 -*-
import re
import os as _os, sys as _sys
_sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__)))
try:
    import stages as _st
except ImportError as e:
    print('ALERT hubx: helper scripts/stages.py missing (%s) - hub blocks not rebuilt' % e)
    raise SystemExit(0)
from stages import *
if not REG:
    print('ALERT hubx: REG is empty in scripts/stages.py - hub blocks not rebuilt')
    raise SystemExit(0)
NA='لم تضف بعد'; NE='Not added yet'
def block(rk,ar,src):
    b='<!--RH--><h2>%s</h2>'%('المراحل والجداول' if ar else 'Stages and tables')
    for age in ages(rk):
        st='p/s-%s-u%d.html'%(rk,age) if ar else 'en/p/en-s-%s-u%d.html'%(rk,age)
        b+='<h3><a href="%s" style="color:#fff!important;text-decoration:none">%s</a></h3><ul>'%(posixpath.relpath(st,posixpath.dirname(src)),('تحت %d سنة'%age) if ar else 'U%d'%age)
        for lab,pg in tables(rk,age,ar):
            b+='<li>%s: %s | %s</li>'%(lk(src,pg,lab),lk(src,pg+'#results','النتائج' if ar else 'Results'),lk(src,pg+'#standings','الترتيب' if ar else 'Standings'))
        b+='</ul>'
    if rk!='beheira': b+='<h2>%s</h2><p>%s</p>'%('الأخبار' if ar else 'News',NA if ar else NE)
    if rk in ('cairo','alexandria'):
        tp={'cairo':('p/teams.html','en/p/en-teams.html'),'alexandria':('alex/p/_4.html','alex-en/p/teams.html')}[rk]
        b+='<h2>%s</h2><p>%s</p>'%('الفرق' if ar else 'Teams',lk(src,tp[0] if ar else tp[1],'قائمة الفرق' if ar else 'Teams list'))
    cl=('p/clubs.html','en/p/en-clubs.html'); ct=('p/courts.html','en/p/en-courts.html')
    b+='<h2>%s</h2><p>%s</p>'%('الأندية' if ar else 'Clubs',lk(src,cl[0] if ar else cl[1],'كل الأندية' if ar else 'All clubs') if rk in('cairo','alexandria') else (NA if ar else NE))
    b+='<h2>%s</h2><p>%s</p>'%('الملاعب' if ar else 'Venues',lk(src,ct[0] if ar else ct[1],'كل الملاعب' if ar else 'All courts') if rk in('cairo','alexandria') else (NA if ar else NE))
    return b+'<!--/RH-->'
for f in ('p/clubs.html','en/p/en-clubs.html','p/courts.html','en/p/en-courts.html','p/teams.html','en/p/en-teams.html','alex/p/_4.html','alex-en/p/teams.html'):
    if not os.path.exists(R+f): print('MISSING',f)
# Cairo home
cb=lambda ar,src:'<h1 class="pt">%s</h1><p>%s</p><p>%s</p>'%('القاهرة' if ar else 'Cairo','كل ما يخص القاهرة في مكان واحد.' if ar else 'Everything about Cairo in one place.',lk(src,'p/competitions-2026-27.html' if ar else 'en/p/en-competitions.html','مسابقات المراحل السنية 2026/2027' if ar else 'Youth competitions 2026/2027'))+block('cairo',ar,src)
render('cat',None,'القاهرة','Cairo','القاهرة','Cairo',cb(True,'p/cairo.html'),cb(False,'en/p/en-cairo.html'),'صفحة القاهرة في كرة السلة: الفئات السنية والجداول والنتائج والترتيب والفرق والأندية والملاعب.','Cairo basketball: age groups, tables, results, standings, teams, clubs and courts.','p/cairo.html','en/p/en-cairo.html')
def inject(f,rk,ar):
    s=open(R+f,encoding='utf8').read()
    s=re.sub(r'<!--RH-->.*?<!--/RH-->','',s,flags=re.S)
    blk=block(rk,ar,f)
    if '<h2 id="teams">' in s:
        s=re.sub(r'<h2>(الفئات|Age groups)</h2>.*?(?=<h2 id="teams">)','',s,flags=re.S)
        s=s.replace('<h2 id="teams">',blk+'<h2 id="teams">',1)
    else:
        k=s.find("class='post-bottom'"); i=s.rfind('</div>',0,k); s=s[:i]+blk+s[i:]
    open(R+f,'w',encoding='utf8').write(s)
for rk,rar,ren,ha,he in REG:
    if rk=='cairo': continue
    inject(ha,rk,True); inject(he,rk,False)
print('ok')
