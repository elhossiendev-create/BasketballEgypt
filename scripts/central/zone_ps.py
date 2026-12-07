# -*- coding: utf-8 -*-
"""Port Said zone standings pages, generated from data/portsaid-standings.json.
usage: zone_ps.py [ROOT]   (default /tmp/gm)   Idempotent: rewrites the post-body region only."""
import os,sys,json,html
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=html.escape
D=json.load(open(R+'/data/portsaid-standings.json',encoding='utf-8'))
CLUBS=D['clubs']; CATS=D['categories']; BY={c['k']:c for c in CATS}
CS='border:1px solid #bbb;padding:4px'
def td(x,bg='#FFF3EA'): return '<td style="%s;background:%s">%s</td>'%(CS,bg,x)
def table(ar,cols,rows):
    h=''.join('<th style="%s;background:#eee">%s</th>'%(CS,c) for c in cols)
    return '<div class="tw"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%('rtl' if ar else 'ltr',h,rows)
def disp(r,ar):
    c=CLUBS[r['club']]
    if ar: return r.get('name') or (r['club']+(' '+r['sq'] if r.get('sq') else ''))
    return c['en']+(' '+('A' if r.get('sq')=='أ' else 'B') if r.get('sq') else '')
def slug(r,ar,k):
    base='t-ps-'+CLUBS[r['club']]['slug']
    if ar:
        cand=[]
        if r.get('sq'): cand.append('%s-%s-%s.html'%(base,k,'a' if r['sq']=='أ' else 'b'))
        if r.get('sq') in (None,'أ'): cand.append('%s-%s.html'%(base,k))
        cand.append(base+'.html')
        for f in cand:
            if os.path.exists(R+'/p/'+f): return f
    else:
        f=base+'.html'
        if os.path.exists(R+'/p/'+f): return f
    return None
def cell(r,ar,k):
    f=slug(r,ar,k); t=E(disp(r,ar))
    return '<a class="tl" href="%s">%s</a>'%(f,t) if f else t
def chips(ar,cur):
    o=''
    for c in CATS:
        pre='z-ps-' if ar else 'en-z-ps-'
        o+='<a class="chip" href="%s%s.html"%s>%s</a>'%(pre,c['k'],' style="outline:3px solid #1B2A41"' if c['k']==cur else '',E(c['ar'] if ar else c['en']))
    return '<p>'+o+'</p>'
def body(c,ar):
    k=c['k']
    if ar:
        head='<h2 class="pt">%s</h2><p>الفوز نقطتان والخسارة نقطة. البيانات على مستوى الفرق فقط.</p>'%E('ترتيب منطقة بورسعيد '+c['ar'])
        cols=['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']; sub='<h2>%s</h2>'%E(c['ar'])
    else:
        head='<h2 class="pt">%s</h2><p>A win is 2 points and a loss is 1 point. Team-level data only.</p>'%E('Port Said zone standings: '+c['en'])
        cols=['#','Team','P','W','L','PF','PA','Diff','Pts']; sub='<h2>%s</h2>'%E(c['en'])
    rows=''
    for i,r in enumerate(c['rows'],1):
        diff=r['pf']-r['pa']
        ds=('+%d'%diff) if diff>0 else ('0' if diff==0 else '\u200e%d\u200e'%diff)
        rows+='<tr>'+td(i)+td(cell(r,ar,k))+''.join(td(x) for x in (r['p'],r['w'],r['l'],r['pf'],r['pa']))+td(ds)+td('<b>%d</b>'%r.get('pts',2*r['w']+r['l']))+'</tr>'
    inner=head+chips(ar,k)+sub+table(ar,cols,rows)
    return '<div dir="%s" style="text-align:%s">'%('rtl' if ar else 'ltr','right' if ar else 'left')+inner+'</div></div>\n'
def setbody(s,new):
    i=s.find("<div class='post-body"); assert i>0
    ea=s.find('</style>',i)+len('</style>'); assert ea>i
    shr=s.find('<!--SHR-->',ea)
    if shr<0:
        d=s.find('data-u=',ea); assert d>0; shr=s.rfind('<div',ea,d)
    return s[:ea]+new+s[shr:]
made=[]
for c in CATS:
    k=c['k']
    for fa,ar in (('p/z-ps-%s.html'%k,True),('en/p/en-z-ps-%s.html'%k,False)):
        p=R+'/'+fa
        if os.path.exists(p):
            src=open(p,encoding='utf-8').read()
            open(p,'w',encoding='utf-8').write(setbody(src,body(c,ar))); made.append(fa)
new=BY['u20-girls']
if not os.path.exists(R+'/p/z-ps-u20-girls.html'):
    s=open(R+'/p/z-ps-u20-boys.html',encoding='utf-8').read()
    for a,b in (('شباب تحت 20','شابات تحت 20'),('z-ps-u20-boys','z-ps-u20-girls')):
        assert a in s,('missing',a); s=s.replace(a,b)
    open(R+'/p/z-ps-u20-girls.html','w',encoding='utf-8').write(setbody(s,body(new,True))); made.append('p/z-ps-u20-girls.html')
if not os.path.exists(R+'/en/p/en-z-ps-u20-girls.html'):
    s=open(R+'/en/p/en-z-ps-u20-boys.html',encoding='utf-8').read()
    for a,b in (('U20 men','U20 women'),('z-ps-u20-boys','z-ps-u20-girls')):
        assert a in s,('missing',a); s=s.replace(a,b)
    open(R+'/en/p/en-z-ps-u20-girls.html','w',encoding='utf-8').write(setbody(s,body(new,False))); made.append('en/p/en-z-ps-u20-girls.html')
def save(f,s):
    open(R+'/'+f,'w',encoding='utf-8').write(s); made.append('hub:'+f)
f='p/z-portsaid.html'
if os.path.exists(R+'/'+f):
    s=open(R+'/'+f,encoding='utf-8').read()
    if 'z-ps-u20-girls.html' not in s:
        i=s.find('<tr><td><b>بنات</b></td>'); assert i>0,'girls row not found'
        j=s.find('</tr>',i); row=s[i:j]
        assert '<td style="text-align:center"></td>' in row,'empty cell not found'
        cell2='<td style="text-align:center"><a class="l" href="z-ps-u20-girls.html" title="منطقة بورسعيد شابات تحت 20 سنة">عرض</a></td>'
        save(f,s[:i]+row.replace('<td style="text-align:center"></td>',cell2,1)+s[j:])
f='en/p/en-z-portsaid.html'
if os.path.exists(R+'/'+f):
    s=open(R+'/'+f,encoding='utf-8').read()
    if 'en-z-ps-u20-girls.html' not in s:
        i=s.find('<h3><a href="en-s-portsaid-u20.html"'); assert i>0,'EN u20 block not found'
        j=s.find('</ul>',i); assert j>i
        li='<li><a class="tl" href="en-z-ps-u20-girls.html">Girls</a>: <a class="tl" href="en-z-ps-u20-girls.html#standings">Standings</a> | <a class="tl" href="en-z-ps-u20-girls.html#results">Results</a></li>'
        save(f,s[:j]+li+s[j:])
f='p/s-portsaid-u20.html'
if os.path.exists(R+'/'+f):
    s=open(R+'/'+f,encoding='utf-8').read()
    if 'z-ps-u20-girls.html' not in s:
        anc='<p><a class="tl" href="z-portsaid.html">'; assert anc in s,'back link missing'
        blk='<h2><a class="tl" href="z-ps-u20-girls.html">شابات</a></h2><p><a class="tl" href="z-ps-u20-girls.html">النتائج</a> &nbsp;|&nbsp; <a class="tl" href="z-ps-u20-girls.html">الترتيب</a></p>'
        save(f,s.replace(anc,blk+anc,1))
f='en/p/en-s-portsaid-u20.html'
if os.path.exists(R+'/'+f):
    s=open(R+'/'+f,encoding='utf-8').read()
    if 'en-z-ps-u20-girls.html' not in s:
        anc='<p><a class="tl" href="en-z-portsaid.html">'; assert anc in s,'EN back link missing'
        blk='<h2><a class="tl" href="en-z-ps-u20-girls.html">Girls</a></h2><p><a class="tl" href="en-z-ps-u20-girls.html">Results</a> &nbsp;|&nbsp; <a class="tl" href="en-z-ps-u20-girls.html">Standings</a></p>'
        save(f,s.replace(anc,blk+anc,1))
print('WROTE',len(made))
for m in made: print(' ',m)
