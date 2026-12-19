# -*- coding: utf-8 -*-
import sys,re,html,datetime as dt,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from zdata import *
except ImportError as e:
    print('ALERT zone: helper scripts/zdata.py missing (%s) - zone pages not rebuilt' % e)
    raise SystemExit(0)
if not SHQ and not PS:
    print('ALERT zone: fixture data (SHQ/PS) is empty in scripts/zdata.py - zone pages not rebuilt')
    raise SystemExit(0)
R='/tmp/gm/'
TODAY=dt.date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else dt.datetime.now(dt.timezone(dt.timedelta(hours=2))).date()
E=html.escape
DAYS_AR=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
DAYS_EN=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
MON_EN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def dfmt(d,ar): return '%s %02d/%02d'%(DAYS_AR[d.weekday()],d.day,d.month) if ar else '%s, %s %d'%(DAYS_EN[d.weekday()],MON_EN[d.month-1],d.day)
def tfmt(t,ar,age_pm=True):
    h,m=t.split(':'); return ('%02d:%s م'%(int(h),m)) if ar else '%s:%s PM'%(h,m)
CS='border:1px solid #bbb;padding:4px'
TBA_AR=''; TBA_EN='To be announced'
GEND={'b':('أولاد','boys'),'g':('بنات','girls')}
ACC=re.search(r"<style data-acc='1'>.*?</style>",open(R+'p/c-u14-boys.html',encoding='utf-8').read(),flags=re.S).group(0)
SRC={('cat','ar'):('p/c-u14-boys.html','c-u14-boys.html'),('cat','en'):('en/p/en-c-u14-boys.html','en-c-u14-boys.html'),('team','ar'):('p/t-remo.html','t-remo.html'),('team','en'):('en/p/t-remo.html','t-remo.html')}
CACHE={}
def clone(kind,lang):
    if (kind,lang) not in CACHE: CACHE[(kind,lang)]=open(R+SRC[(kind,lang)][0],encoding='utf-8').read()
    return CACHE[(kind,lang)]
def mkpage(kind,lang,slugfile,title,h3,body,desc):
    s=clone(kind,lang); old=SRC[(kind,lang)][1]; ar=lang=='ar'
    # alternates: replace both lang hrefs using the pair
    other='en/p/' if ar else 'p/'
    s=s.replace('href="https://egybasketball.com/%s%s"'%('en/p/' if not ar else 'p/',''),'href="https://egybasketball.com/%s"'%'')  if False else s
    return s,old
def render(kind,pair,title_ar,title_en,h_ar,h_en,body_ar,body_en,desc_ar,desc_en,file_ar,file_en):
    """file_ar: 'p/xxx.html' ; file_en: 'en/p/yyy.html'"""
    for lang,f,title,h,body,desc,oth in (('ar',file_ar,title_ar,h_ar,body_ar,desc_ar,file_en),('en',file_en,title_en,h_en,body_en,desc_en,file_ar)):
        ar=lang=='ar'; s=clone(kind,lang); old=SRC[(kind,lang)][1]; new=os.path.basename(f)
        oldother=SRC[(kind,'en' if lang=='ar' else 'ar')][1]; newother=os.path.basename(oth)
        s=s.replace('/'+SRC[(kind,'ar')][0],'/'+file_ar).replace('/'+SRC[(kind,'en')][0],'/'+file_en)
        s=s.replace("'"+old+"'","'"+new+"'").replace('"'+old+'"','"'+new+'"')
        s=re.sub(r'<title>.*?</title>','<title>%s | Egy Basketball</title>'%E(title),s,count=1,flags=re.S)
        s=re.sub(r"(<h[13] class='post-title entry-title'>).*?(</h[13]>)",lambda m:m.group(1)+E(h)+m.group(2),s,count=1,flags=re.S)
        s=re.sub(r"(<meta content=')[^']*(' property='og:title'/>)",lambda m:m.group(1)+E(title,quote=True)+m.group(2),s)
        s=re.sub(r"(<meta content=')[^']*(' property='og:description'/>)",lambda m:m.group(1)+E(desc,quote=True)+m.group(2),s)
        s=re.sub(r"(<meta content=')[^']*(' name='description'/>)",lambda m:m.group(1)+E(desc,quote=True)+m.group(2),s)
        s=re.sub(r"data-title='[^']*'","data-title='%s'"%E(title,quote=True),s)
        s=re.sub(r"data-url='[^']*'","data-url='%s'"%new,s)
        s=re.sub(r"<script type='application/ld\+json'>.*?</script>",'',s,flags=re.S)
        i=s.find("<div class='post-body"); i2=s.find('>',i)+1; j=s.find("<div class='post-bottom'")
        if kind=='cat': body=body.replace('<h1 class="pt">','<h2 class="pt">',1).replace('</h1>','</h2>',1)
        s=s[:i2]+ACC+'<div dir="%s" style="text-align:%s">'%('rtl' if ar else 'ltr','right' if ar else 'left')+body+'</div></div>\n'+s[j:]
        s=re.sub(r"<link href='[^']*' rel='canonical'/>","<link href='%s' rel='canonical'/>"%new,s)
        s=re.sub(r"<meta content='[^']*' property='og:url'/>","<meta content='%s' property='og:url'/>"%new,s)
        open(R+f,'w',encoding='utf-8').write(s)
def th(cols): return ''.join('<th style="%s;background:#eee">%s</th>'%(CS,c) for c in cols)
def td(x,bg='#FFF3EA'): return '<td style="%s;background:%s">%s</td>'%(CS,bg,x)
def table(ar,cols,rows,ncol=None):
    return '<div class="tw"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%('rtl' if ar else 'ltr',th(cols),rows)
def daterow(txt,n): return '<tr><td colspan="%d" style="border:1px solid #bbb;padding:5px 8px;background:#FFD9BF;color:#1B2A41;font-weight:800">%s</td></tr>'%(n,txt)
def CL(n): return SF if n in (SA,SB) else n
def tn(name,ar): return name if ar else (TEAMS.get(name) or PST.get(name))[1]
def tslug(name,zone): return 't-%s-%s.html'%(zone,(TEAMS.get(CL(name)) or PST.get(name))[0])
def tl(name,zone,ar): return '<a class="tl" href="%s">%s</a>'%(tslug(name,zone),E(tn(name,ar)))
def clab(c,ar): return c['ar'] if ar else c['en']
# ---- expand Sharqia matches
def expand(c):
    out=[]  # (group_idx, date, a, b, venue)
    for gi,(gar,gen,blocks) in enumerate(c['groups']) if c['groups'][0][0] else enumerate([(None,None,c['groups'][0][1])]):
        for blk in blocks:
            d1,d2,pairs=blk
            for p in pairs:
                a,b=p[0],p[1]; v=p[2] if len(p)>2 else None
                out.append((gi,D(d1),a,b,v))
                if d2: out.append((gi,D(d2),a,b,None))
    return out
for c in SHQ: c['m']=expand(c)
def status(d,ar):
    if d<TODAY: return 'لم تُضف النتيجة بعد' if ar else 'Result not added yet'
    return 'قادمة' if ar else 'Upcoming'
INTRO_SHQ_AR='جدول مباريات منطقة الشرقية لموسم 2026/2027. البيانات على مستوى الفرق فقط. الفوز نقطتان والخسارة نقطة. النتائج تُضاف أول بأول، وترتيب الفريقين كما في الجدول المعلن وليس بالضرورة صاحب الأرض.'
INTRO_SHQ_EN='Sharqia zone fixtures for the 2026/2027 season. Team-level data only. A win is 2 points and a loss is 1 point. Results are added as they come in. The order of the two teams follows the published schedule and does not necessarily mean the home team.'
STAGES=(14,16,18,20)
def chips(kind,cats,ar,cur=None):
    pre='z-%s-'%kind if ar else 'en-z-%s-'%kind
    o=''
    for age in STAGES:
        for g in 'bg':
            for c in cats:
                if c['age']==age and c['g']==g:
                    o+='<a class="chip" href="%s%s.html"%s>%s</a>'%(pre,c['k'],' style="outline:3px solid #1B2A41"' if c['k']==cur else '',E(clab(c,ar)))
    return '<p>'+o+'</p>'
PSC=[dict(k=r[0],ar=r[1],en=r[2],age=r[3],g=r[4],rows=r[5]) for r in PS]
def hubpage(kind,zone):
    cats=SHQ if kind=='shq' else PSC
    names=[]
    for c in cats:
        for n in ([x for m in c['m'] for x in (m[2],m[3])] if kind=='shq' else [r[0] for r in c['rows']]):
            if CL(n) not in names: names.append(CL(n))
    zar,zen=('الشرقية','Sharqia') if kind=='shq' else ('بورسعيد','Port Said')
    body={}
    for lang in ('ar','en'):
        ar=lang=='ar'
        b='<h1 class="pt">%s</h1>'%(('منطقة '+zar) if ar else zen+' Zone')
        b+='<p>%s</p>'%((INTRO_SHQ_AR if kind=='shq' else 'ترتيب منطقة بورسعيد لموسم 2026/2027 للفئات من تحت 14 سنة. البيانات على مستوى الفرق فقط. الفوز نقطتان والخسارة نقطة.') if ar else (INTRO_SHQ_EN if kind=='shq' else 'Port Said zone standings for the 2026/2027 season, U14 and up. Team-level data only. A win is 2 points and a loss is 1 point.'))
        b+='<h2>%s</h2>'%('الفئات' if ar else 'Age groups')
        for age in STAGES:
            cs=[c for c in cats if c['age']==age]
            if not cs: continue
            b+='<h3>%s</h3>%s'%(('تحت %d سنة'%age) if ar else 'U%d'%age, ''.join('<a class="chip" href="%s%s-%s.html">%s</a>'%('z-' if ar else 'en-z-',kind,c['k'],E(clab(c,ar))) for c in sorted(cs,key=lambda c:c['g'])))
        b+='<h2 id="teams">%s</h2><ul>'%('الفرق' if ar else 'Teams')
        for n in names:
            labs=[]
            for age in STAGES:
                for g in 'bg':
                    for c in cats:
                        if c['age']!=age or c['g']!=g: continue
                        has=(any(n in (CL(m[2]),CL(m[3])) for m in c['m']) if kind=='shq' else any(r[0]==n for r in c['rows']))
                        if has: labs.append(clab(c,ar))
            b+='<li>%s: %s</li>'%(tl(n,kind,ar),E(('، ' if ar else ', ').join(labs)))
        b+='</ul>'
        body[lang]=b
    return body
def catpage_shq(c,ar):
    b='<h1 class="pt">%s</h1><p>%s</p>%s'%(E(('جدول مباريات منطقة الشرقية %s'%c['ar']) if ar else 'Sharqia zone fixtures: %s'%c['en']),E(INTRO_SHQ_AR if ar else INTRO_SHQ_EN),chips('shq',SHQ,ar,c['k']))
    t=c['time']
    for gi,grp in enumerate(c['groups']):
        gms=[m for m in c['m'] if (m[0]==gi)]
        gname=(grp[0] if ar else grp[1]) if grp[0] else None
        names=[]
        for m in gms:
            for x in (m[2],m[3]):
                if x not in names: names.append(x)
        gms.sort(key=lambda m:m[1])
        rows='';last=None
        for _,d,a,bb,v in gms:
            if d!=last: rows+=daterow(dfmt(d,ar)+(' | '+status(d,ar) if d<TODAY else ''),4); last=d
            vn=tn(v,ar) if v else (TBA_AR if ar else TBA_EN)
            rows+='<tr>'+td(tfmt(t,ar))+td(tl(a,'shq',ar))+td(tl(bb,'shq',ar))+td(E(vn))+'</tr>'
        cols=['الوقت','الفريق الأول','الفريق الثاني','الملعب'] if ar else ['Time','Team 1','Team 2','Venue']
        label=clab(c,ar)+((' | '+gname) if gname else '')
        b+='<details class="grp" %s><summary>%s (%d)</summary><div class="gin"><p>%s: %s</p>%s</div></details>'%('open' if gi==0 else '',E(label),len(gms),'الفرق' if ar else 'Teams',('، ' if ar else ', ').join(tl(n,'shq',ar) for n in names),table(ar,cols,rows))
    return b
def catpage_ps(c,ar):
    cols=['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'] if ar else ['#','Team','P','W','L','PF','PA','Diff','Pts']
    rows=''
    for i,r in enumerate(c['rows']):
        diff=('\u200e%+d\u200e'%r[6]) if r[6]>0 else str(r[6])
        rows+='<tr>'+td(i+1)+td(tl(r[0],'ps',ar))+''.join(td(x) for x in r[1:6])+td(diff)+td('<b>%d</b>'%r[7])+'</tr>'
    return '<h1 class="pt">%s</h1><p>%s</p>%s<h2>%s</h2>%s'%(E(('ترتيب منطقة بورسعيد %s'%c['ar']) if ar else 'Port Said zone standings: %s'%c['en']),'الفوز نقطتان والخسارة نقطة. البيانات على مستوى الفرق فقط.' if ar else 'A win is 2 points and a loss is 1 point. Team-level data only.',chips('ps',PSC,ar,c['k']),E(clab(c,ar)),table(ar,cols,rows))
def teampage(n,kind,ar):
    cats=SHQ if kind=='shq' else PSC
    zar,zen=('الشرقية','Sharqia') if kind=='shq' else ('بورسعيد','Port Said')
    mine=[]
    for age in STAGES:
        for g in 'bg':
            for c in cats:
                if c['age']==age and c['g']==g:
                    if kind=='shq' and any(n in (CL(m[2]),CL(m[3])) for m in c['m']): mine.append(c)
                    if kind=='ps' and any(r[0]==n for r in c['rows']): mine.append(c)
    b='<h1 class="pt">%s</h1><h2>%s</h2><ul><li>%s: %s</li><li>%s: %s</li></ul>'%(E(tn(n,ar)),'معلومات الفريق' if ar else 'Team info','المنطقة' if ar else 'Zone',('منطقة '+zar) if ar else zen+' Zone','المشاركات' if ar else 'Categories',E(('، ' if ar else ', ').join(clab(c,ar) for c in mine)))
    if kind=='ps':
        b+='<h2>%s</h2>'%('الترتيب' if ar else 'Standings')
        cols=['الفئة','#','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'] if ar else ['Category','#','P','W','L','PF','PA','Diff','Pts']
        rows=''
        for c in mine:
            for i,r in enumerate(c['rows']):
                if r[0]==n:
                    diff=('\u200e%+d\u200e'%r[6]) if r[6]>0 else str(r[6])
                    rows+='<tr>'+td('<a class="tl" href="%s%s-%s.html">%s</a>'%('z-' if ar else 'en-z-',kind,c['k'],E(clab(c,ar))))+td(i+1)+''.join(td(x) for x in r[1:6])+td(diff)+td('<b>%d</b>'%r[7])+'</tr>'
        b+=table(ar,cols,rows)
    else:
        b+='<h2>%s</h2>'%('المباريات' if ar else 'Fixtures')
        for c in mine:
            gms=sorted([m for m in c['m'] if n in (CL(m[2]),CL(m[3]))],key=lambda m:m[1])
            rows=''
            for _,d,a,bb,v in gms:
                opp=bb if CL(a)==n else a
                sq=a if CL(a)==n else bb
                sqn=(' ('+tn(sq,ar)+')') if sq!=n else ''
                vn=tn(v,ar) if v else (TBA_AR if ar else TBA_EN)
                rows+='<tr>'+td(dfmt(d,ar)+'<br>'+tfmt(c['time'],ar)+(('<br><small>'+status(d,ar)+'</small>') if d<TODAY else ''))+td(tl(opp,'shq',ar)+E(sqn))+td(E(vn))+'</tr>'
            cols=['الموعد','الخصم','الملعب'] if ar else ['Date and time','Opponent','Venue']
            b+='<h3>%s</h3>%s'%(E(clab(c,ar)),table(ar,cols,rows))
    b+='<h2>%s</h2><p><a href="%s%s.html">%s</a></p>'%('المنطقة' if ar else 'Zone','z-' if ar else 'en-z-','sharqia' if kind=='shq' else 'portsaid',('← منطقة '+zar) if ar else '← '+zen+' Zone')
    return b
def main():
    for kind,cats,zn in (('shq',SHQ,'sharqia'),('ps',PSC,'portsaid')):
        zar,zen=('الشرقية','Sharqia') if kind=='shq' else ('بورسعيد','Port Said')
        hb=hubpage(kind,zn)
        render('cat',None,'منطقة '+zar,zen+' Zone','منطقة '+zar,zen+' Zone',hb['ar'],hb['en'],
          ('مباريات منطقة الشرقية في كرة السلة: الفئات السنية من تحت 14 إلى تحت 20 سنة، 2026/2027.' if kind=='shq' else 'ترتيب منطقة بورسعيد في كرة السلة: الفئات من تحت 14 إلى تحت 20 سنة، 2026/2027.'),
          ('Sharqia zone basketball fixtures: U14 to U20, 2026/2027.' if kind=='shq' else 'Port Said zone basketball standings: U14 to U20, 2026/2027.'),
          'p/z-%s.html'%zn,'en/p/en-z-%s.html'%zn)
        for c in cats:
            if kind=='shq':
                ta,te='جدول مباريات منطقة الشرقية '+c['ar'],'Sharqia zone fixtures '+c['en']
                ba,be=catpage_shq(c,True),catpage_shq(c,False)
                da,de='جدول مباريات منطقة الشرقية لفئة '+c['ar']+' لموسم 2026/2027: التاريخ والوقت والفرق.','Sharqia zone fixtures for '+c['en']+', 2026/2027: dates, times and teams.'
            else:
                ta,te='ترتيب منطقة بورسعيد '+c['ar'],'Port Said zone standings '+c['en']
                ba,be=catpage_ps(c,True),catpage_ps(c,False)
                da,de='ترتيب منطقة بورسعيد لفئة '+c['ar']+' لموسم 2026/2027.','Port Said zone standings for '+c['en']+', 2026/2027.'
            render('cat',None,ta,te,ta,te,ba,be,da,de,'p/z-%s-%s.html'%(kind,c['k']),'en/p/en-z-%s-%s.html'%(kind,c['k']))
        names=[]
        for c in cats:
            for n in ([x for m in c['m'] for x in (m[2],m[3])] if kind=='shq' else [r[0] for r in c['rows']]):
                if CL(n) not in names: names.append(CL(n))
        for n in names:
            sl=tslug(n,kind)
            render('team',None,'%s - منطقة %s'%(n,zar),'%s - %s Zone'%(tn(n,False),zen),n,tn(n,False),teampage(n,kind,True),teampage(n,kind,False),
              'صفحة فريق %s في منطقة %s لكرة السلة: الفئات والمباريات.'%(n,zar) if kind=='shq' else 'صفحة فريق %s في منطقة بورسعيد لكرة السلة: الترتيب في كل فئة.'%n,
              '%s team page in the %s zone: categories and fixtures.'%(tn(n,False),zen) if kind=='shq' else '%s team page in the Port Said zone: standings by category.'%tn(n,False),
              'p/'+sl,'en/p/'+sl)
    # matches-page block (Sharqia, next 7 days)
    for lang,f in (('ar','p/matches.html'),('en','en/p/en-matches.html')):
        ar=lang=='ar'
        s=open(R+f,encoding='utf-8').read()
        s=re.sub(r'<!--SHQ-START-->.*?<!--SHQ-END-->','',s,flags=re.S)
        end=TODAY+dt.timedelta(days=6)
        sec='<!--SHQ-START--><style>#shq-fixtures details.grp{margin:10px 0;border:2px solid #E8590C;border-radius:12px;overflow:hidden;background:#fff}#shq-fixtures details.grp>summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:8px;padding:12px 14px;font-weight:800;font-size:17px;color:#1B2A41;background:#FFF4E8}#shq-fixtures details.grp>summary::-webkit-details-marker{display:none}#shq-fixtures details.grp>summary::after{content:"\\25BE";color:#E8590C;font-size:22px}#shq-fixtures details.grp>.gin{padding:10px}#shq-fixtures .tw{overflow-x:auto}</style><section id="shq-fixtures" dir="%s" style="margin:18px 0"><h2>%s</h2>'%('rtl' if ar else 'ltr','مباريات منطقة الشرقية خلال الأسبوع القادم' if ar else 'Sharqia zone fixtures this week')
        anyg=False
        for c in SHQ:
            ms=sorted([m for m in c['m'] if TODAY<=m[1]<=end],key=lambda m:m[1])
            if not ms: continue
            anyg=True;rows='';last=None
            for gi,d,a,b,v in ms:
                if d!=last: rows+=daterow(dfmt(d,ar),3); last=d
                rows+='<tr>'+td(tfmt(c['time'],ar))+td('%s × %s'%(tl(a,'shq',ar),tl(b,'shq',ar)))+td(E((tn(v,ar) if v else (TBA_AR if ar else TBA_EN))))+'</tr>'
            sec+='<details class="grp" open><summary>%s</summary><div class="gin">%s</div></details>'%(E(('منطقة الشرقية ' if ar else 'Sharqia zone ')+clab(c,ar)),table(ar,['الوقت','الفريقان','الملعب'] if ar else ['Time','Teams','Venue'],rows))
        if not anyg: sec+='<p>%s</p>'%('لا مباريات في منطقة الشرقية خلال الأسبوع القادم.' if ar else 'No Sharqia zone matches in the coming week.')
        sec+='<p><a href="%s">%s</a></p></section><!--SHQ-END-->'%('z-sharqia.html' if ar else 'en-z-sharqia.html','كل جداول منطقة الشرقية' if ar else 'All Sharqia zone fixtures')
        k=s.find('<script>(function(){try{var f=function(d)'); 
        if k<=0: print('matches marker gone, skipped',f); continue
        s=s[:k]+sec+s[k:]
        open(R+f,'w',encoding='utf-8').write(s)
main()
print('done',TODAY)
