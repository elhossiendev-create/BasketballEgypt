#!/usr/bin/env python3
"""Move past-dated rows out of 'المباريات القادمة' on AR team pages into a separate section. usage: past_fixtures.py ROOT [YYYY-MM-DD]"""
import re,glob,sys,datetime,html
ROOT=sys.argv[1].rstrip('/')
TODAY=datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv)>2 else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
MO={'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'مايو':5,'يونيو':6,'يوليو':7,'أغسطس':8,'سبتمبر':9,'أكتوبر':10,'نوفمبر':11,'ديسمبر':12}
def rdate(r):
    m=re.search(r'#day-(\d{4})-(\d\d)-(\d\d)',r)
    if m: return datetime.date(int(m[1]),int(m[2]),int(m[3]))
    m=re.search(r'(\d{1,2}) (%s) (\d{4})'%'|'.join(MO),r)
    if m: return datetime.date(int(m[3]),MO[m[2]],int(m[1]))
    m=re.search(r'(\d{2})/(\d{2})/(\d{4})',r)
    if m: return datetime.date(int(m[3]),int(m[2]),int(m[1]))
    m=re.search(r'(?:^|[>\s])(\d{1,2})/(\d{1,2})(?=[<\s])',r)
    if m: return datetime.date(2026 if int(m[2])>=8 else 2027,int(m[2]),int(m[1]))
UP=re.compile(r'<h2>المباريات القادمة</h2>(?:<div class="tw">(<table[^>]*>)(<thead>.*?</thead>)<tbody>(.*?)</tbody></table></div>|<p>[^<]*</p>)',re.S)
PS=re.compile(r'<!--PASTFX-->.*?<!--/PASTFX-->',re.S)
NOTE_K='مباريات انتهى موعدها. فئات تحت 13 سنة وأصغر تُنشر مواعيدها فقط بدون نتائج.'
NOTE_P='مباريات مضى موعدها المسجل ولم تُسجَّل نتيجتها بعد.'
n=0;rows_moved=0
for f in sorted(glob.glob(ROOT+'/p/t-*.html')):
    s=open(f,encoding='utf-8').read()
    m=UP.search(s)
    if not m or not m[2]: continue
    rows=re.findall(r'<tr>.*?</tr>',m[3],re.S)
    keep=[r for r in rows if not(rdate(r) and rdate(r)<TODAY)]
    gone=[r for r in rows if r not in keep]
    if not gone: continue
    old=PS.search(s); oldrows=[]
    if old: oldrows=re.findall(r'<tr>.*?</tr>',old[0],re.S); s=s.replace(old[0],'')
    allp=sorted(oldrows+gone,key=lambda r:rdate(r) or datetime.date.min)
    tag,head=m[1],m[2]
    def kid(r):
        a=re.search(r'تحت (\d+) سنة',r); return bool(a) and int(a[1])<=13
    def lab(r):
        return r if 'BDG' in r else r.replace('</td>','<br><small class="BDG"><b>انتهت</b></small></td>',1)
    kids=[lab(r) for r in allp if kid(r)]; pend=[r for r in allp if not kid(r)]
    keepx=('<h2>المباريات القادمة</h2><div class="tw">%s%s<tbody>%s</tbody></table></div>'%(tag,head,''.join(keep))) if keep else '<h2>المباريات القادمة</h2><p>لا توجد مباريات قادمة مسجلة حالياً.</p>'
    up=keepx
    ps='<!--PASTFX-->'
    if kids: ps+='<h2>مباريات انتهت</h2><p><small>%s</small></p><div class="tw">%s%s<tbody>%s</tbody></table></div>'%(NOTE_K,tag,head,''.join(kids))
    if pend: ps+='<h2>مباريات بانتظار النتيجة</h2><p><small>%s</small></p><div class="tw">%s%s<tbody>%s</tbody></table></div>'%(NOTE_P,tag,head,''.join(pend))
    ps+='<!--/PASTFX-->'
    s=s[:m.start()]+up+ps+s[m.end():]
    open(f,'w',encoding='utf-8').write(s); n+=1; rows_moved+=len(gone)
print('pages',n,'rows',rows_moved)
