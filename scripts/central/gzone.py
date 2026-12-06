# -*- coding: utf-8 -*-
import sys,re,html,json,datetime as dt,os
src=open('/tmp/zone.py',encoding='utf-8').read().split('# ---- expand Sharqia')[0]
exec(src)
exec(open('/tmp/gnew.py').read()); exec(open('/tmp/gnew2.py').read())
G=json.load(open('/tmp/gdates.json')); K=json.load(open('/tmp/keys.json'))
HF={'1e3eba3a','6adff005','f938b001'}
def fixy(n):
    n=n.strip(); n=re.sub(r'ى(?=\s|$|\()','ي',n)
    return n
EN={'6 أكتوبر':'6th of October','أبو الهول':'Abu El Hol','الأعلاميين':'Al Elamiyeen','البطل الأولمبي':'Olympic Champion','البنك الأهلي':'Al Ahly Bank','الترسانة':'El Tersana','التوفيقية':'El Tawfiqiya','الزمالك':'Zamalek','الشرقية للدخان':'Sharqia for Tobacco','الشيخ زايد':'Sheikh Zayed','بيجاسوس':'Pegasus','حدائق الأهرام':'Hadayek El Ahram','ريمو':'Remo','زايد يونايتد':'Zayed United','سوديك':'Sodic','صيد الدقي':'Sayd El Dokki','صيد أكتوبر':'Sayd October','مصر للتأمين':'Misr Insurance','م ش الجزيرة':'Gezira Youth Center','مينا سبورتنج':'Mina Sporting','نادي النادي':'Nadi El Nadi','نيو جيزة':'New Giza','وادي دجلة':'Wadi Degla (Giza)','الخمائل':'El Khamayel','سكر الحوامدية':'Hawamdia Sugar','الصيد':'El Sayd'}
SL={'6 أكتوبر':'6-october','أبو الهول':'abu-el-hol','الأعلاميين':'elamiyeen','البطل الأولمبي':'olympic-champion','البنك الأهلي':'ahly-bank','الترسانة':'tersana','التوفيقية':'tawfiqiya','الزمالك':'zamalek','الشرقية للدخان':'sharqia-tobacco','الشيخ زايد':'sheikh-zayed','بيجاسوس':'pegasus','حدائق الأهرام':'hadayek-ahram','ريمو':'remo','زايد يونايتد':'zayed-united','سوديك':'sodic','صيد الدقي':'sayd-dokki','صيد أكتوبر':'sayd-october','مصر للتأمين':'misr-insurance','م ش الجزيرة':'gezira-yc','مينا سبورتنج':'mina-sporting','نادي النادي':'nadi-nadi','نيو جيزة':'new-giza','وادي دجلة':'wadi-degla','الخمائل':'khamayel','سكر الحوامدية':'hawamdia-sugar'}
VN={'مصر للتأمين بأكتوبر':'مصر للتأمين'}
def split(n):
    n=fixy(n); n=VN.get(n,n)
    n=n.replace('الشرقة','الشرقية').replace('ابو','أبو').replace('الاهرام','الأهرام')
    m=re.match(r'^(.*?)(?: \((أ|ب|ج)\))?$',n); club,sq=m.group(1),m.group(2) or ''
    m2=re.match(r'^(وادي دجلة) ([12])$',club)
    if m2: club,sq=m2.group(1),m2.group(2)
    return club,sq
CATS=[]
for age in (14,16,18,20):
    for g in 'bg':
        k='u%d-%s'%(age,'boys' if g=='b' else 'girls')
        if age==20: ar='شباب تحت 20 سنة' if g=='b' else 'شابات تحت 20 سنة'
        else: ar=('ناشئين' if g=='b' else 'ناشئات')+' تحت %d سنة'%age
        CATS.append(dict(k=k,ar=ar,en='U%d %s'%(age,'Boys' if g=='b' else 'Girls'),age=age,g=g))
json.dump([(c['k'],c['ar'],c['en'],c['age'],c['g']) for c in CATS],open('/tmp/gcats.json','w'),ensure_ascii=False)
CAT={c['k']:c for c in CATS}
M=[];FLAG=[]
for src_,isI in ((I,True),(I2,False)):
    for kid,((cat,phase,day),rows) in src_.items():
        dstr=(G.get(kid) or K[kid][0]) if isI else K[kid][0]
        if isI: dstr=G[kid][0] if isinstance(G.get(kid),list) else G[kid]
        dd,mm=dstr.split('-')[:2]; d=dt.date(2026,int(mm),int(dd))
        for r in rows:
            a,b,v,x=r; flag=''
            if kid in HF and re.match(r'^\d+-',x): flag='header says fixtures but boxes show scores'
            if '?' in x: flag=flag or 'doubtful digit'; x=x.replace('?','').replace('H','')
            ca,sa=split(a); cb,sb=split(b)
            if 'الصيد'==ca or 'الصيد'==cb: flag='unclear team name'
            ph=phase or 'التمهيدي'
            M.append(dict(cat=cat,phase=ph,d=d,a=(ca,sa),b=(cb,sb),v=split(v)[0],x=x,flag=flag,id=kid,nophase=(phase=='')))
# dedupe: same cat,d,teams
seen={}
for m in M:
    key=(m['cat'],m['d'],frozenset([m['a'],m['b']]))
    if key in seen:
        o=seen[key]
        if re.match(r'^\d+-',m['x']) and not re.match(r'^\d+-',o['x']): o.update(m)
        elif re.match(r'^\d+-',m['x']) and re.match(r'^\d+-',o['x']) and m['x']!=o['x']: o['flag']='two reads differ'
        continue
    seen[key]=m
M=list(seen.values())
GOOD=[m for m in M if not m['flag']]
FL=[m for m in M if m['flag']]
def ispl(m): return re.match(r'^\d+-\d+$',m['x']) is not None
# remove fixtures that have result later same teams same cat
def tkey(t): return t
res={(m['cat'],frozenset([m['a'],m['b']])) :m for m in GOOD if ispl(m)}
def tname(t,ar):
    c,s=t; nm=c if ar else EN[c]
    if c=='وادي دجلة': nm=('وادي دجلة (الجيزة)' if ar else EN[c]); s=s
    if s: nm+=(' (%s)'%s) if (ar and c!='وادي دجلة') else (' %s'%s if c=='وادي دجلة' else ' (%s)'%{'أ':'A','ب':'B','ج':'C'}[s])
    return nm
def clubname(c,ar): return ('وادي دجلة (الجيزة)' if c=='وادي دجلة' else c) if ar else EN[c]
def tlink(t,ar):
    return '<a class="tl" href="t-gz-%s.html">%s</a>'%(SL[t[0]],E(tname(t,ar)))
PH=['التمهيدي','الثاني','قبل النهائي']; PHEN={'التمهيدي':'Preliminary round','الثاني':'Second round','قبل النهائي':'Semi-finals'}
PHAR={'التمهيدي':'الدور التمهيدي','الثاني':'الدور الثاني','قبل النهائي':'الدور قبل النهائي'}
def stand(ms):
    T={}
    for m in ms:
        if not ispl(m): continue
        L,R=map(int,m['x'].split('-')); pa,pb=R,L
        for t,f,ag in ((m['a'],pa,pb),(m['b'],pb,pa)):
            r=T.setdefault(t,[0,0,0,0,0]); r[0]+=1; r[3]+=f; r[4]+=ag
            if f>ag: r[1]+=1
            else: r[2]+=1
    rows=[(t,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[1]*2+r[2]) for t,r in T.items()]
    rows.sort(key=lambda r:(-r[7],-r[6],-r[4]))
    return rows
def status2(d,ar): return 'لم تُضف النتيجة بعد' if (ar) else 'Result not added yet'
INTRO_AR='مباريات منطقة الجيزة لموسم 2026/2027. البيانات على مستوى الفرق فقط. الفوز نقطتان والخسارة نقطة. الاسم الأول في كل صف هو الفريق الأول ونقاطه تظهر بجواره.'
INTRO_EN='Giza zone matches for the 2026/2027 season. Team-level data only. A win is 2 points and a loss is 1 point. The first team in each row is shown with its own points next to it.'
def chipsG(ar,cur=None):
    pre='z-gz-' if ar else 'en-z-gz-'
    o=''
    for c in CATS:
        o+='<a class="chip" href="%s%s.html"%s>%s</a>'%(pre,c['k'],' style="outline:3px solid #1B2A41"' if c['k']==cur else '',E(c['ar'] if ar else c['en']))
    return '<p>'+o+'</p>'
def catpage(c,ar):
    ms=[m for m in GOOD if m['cat']==c['k'] and not (not ispl(m) and (m['cat'],frozenset([m['a'],m['b']])) in res)]
    b='<h1 class="pt">%s</h1><p>%s</p>%s'%(E(('مباريات منطقة الجيزة %s'%c['ar']) if ar else 'Giza zone matches: %s'%c['en']),E(INTRO_AR if ar else INTRO_EN),chipsG(ar,c['k']))
    if c['age']<=13: return b
    first=True
    for ph in PH:
        pm=sorted([m for m in ms if m['phase']==ph],key=lambda m:(m['d'],m['id']))
        if not pm: continue
        rows='';last=None
        for m in pm:
            if m['d']!=last: rows+=daterow(dfmt(m['d'],ar),6); last=m['d']
            vn=m['v'] and clubname(m['v'],ar) or (TBA_AR if ar else TBA_EN)
            if ispl(m):
                L,R=map(int,m['x'].split('-'))
                mid=td('<b>%d</b>'%R)+td('<b>%d</b>'%L)
            elif m['x']=='PP': mid='<td colspan="2" style="%s;background:#FFF3EA">%s</td>'%(CS,'مؤجلة' if ar else 'Postponed')
            else:
                h,mi=m['x'].split(':'); mid='<td colspan="2" style="%s;background:#FFF3EA">%s</td>'%(CS,('%02d:%s م'%(int(h),mi)) if ar else '%s:%s PM'%(h,mi))
            note=''
            if not ispl(m) and m['d']<TODAY and m['x']!='PP': note='<br><small>%s</small>'%status2(m['d'],ar)
            rows+='<tr>'+td(tlink(m['a'],ar))+mid+td(tlink(m['b'],ar)+note)+td(E(vn))+'</tr>'
        cols=['الفريق الأول','نقاطه','نقاط الثاني','الفريق الثاني','الملعب'] if ar else ['Team 1','Pts','Pts','Team 2','Venue']
        sec=table(ar,cols,rows)
        semi={t for m in GOOD if m['cat']==c['k'] and m['phase']=='قبل النهائي' for t in (m['a'],m['b'])}
        sc=['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'] if ar else ['#','Team','P','W','L','PF','PA','Diff','Pts']
        def stbl(rr):
            srows=''
            for i,r in enumerate(rr):
                diff=('\u200e%+d\u200e'%r[6]) if r[6]>0 else str(r[6])
                badge=(' <small>(ظهر في قبل النهائي)</small>' if ar else ' <small>(appeared in the semi-finals)</small>') if r[0] in semi else ''
                srows+='<tr>'+td(i+1)+td(tlink(r[0],ar)+badge)+''.join(td(x) for x in r[1:6])+td(diff)+td('<b>%d</b>'%r[7])+'</tr>'
            return table(ar,sc,srows)
        if ph!='قبل النهائي':
            par={}
            def fd(x):
                while par.setdefault(x,x)!=x: x=par[x]
                return x
            for m in pm: par[fd(m['a'])]=fd(m['b'])
            comps={}
            for t in list(par): comps.setdefault(fd(t),set()).add(t)
            cl=sorted(comps.values(),key=lambda v:(-len(v),sorted(v)[0]))
            if ph=='التمهيدي' and len(cl)>1 and max(len(v) for v in cl)>=3:
                sec+='<h3>%s</h3><p><small>%s</small></p>'%('الترتيب حسب المجموعات (تقديرية)' if ar else 'Standings by group (estimated)','المجموعات تقديرية: تم تجميع الفرق التي لعبت مع بعضها في الدور التمهيدي، وليست تقسيماً رسمياً.' if ar else 'Groups are estimated from which teams played each other in the preliminary round. They are not an official draw.')
                for gi,v in enumerate(cl):
                    rr=stand([m for m in pm if m['a'] in v])
                    if rr: sec+='<h4>%s</h4>%s'%(('المجموعة %d (تقديرية)'%(gi+1)) if ar else 'Group %d (estimated)'%(gi+1),stbl(rr))
            else:
                rr=stand(pm)
                if rr: sec+='<h3>%s</h3>%s'%('الترتيب' if ar else 'Standings',stbl(rr))
        lab=(PHAR[ph] if ar else PHEN[ph])+' (%d)'%len(pm)
        b+='<details class="grp" %s><summary>%s</summary><div class="gin">%s</div></details>'%('open' if first else '',E(lab),sec); first=False
    if first: b+='<p>%s</p>'%('لم تضف بعد' if ar else 'Not added yet')
    return b
clubs=[]
for m in GOOD:
    for t in (m['a'],m['b']):
        if t[0] not in clubs: clubs.append(t[0])
clubs.sort()
def clubcats(c): return [x for x in CATS if any(m['cat']==x['k'] and c in (m['a'][0],m['b'][0]) for m in GOOD)]
def hub(ar):
    b='<h1 class="pt">%s</h1><p>%s</p><h2>%s</h2>'%('منطقة الجيزة' if ar else 'Giza Zone',E(INTRO_AR if ar else INTRO_EN),'الفئات' if ar else 'Age groups')
    for age in (14,16,18,20):
        b+='<h3>%s</h3>%s'%(('تحت %d سنة'%age) if ar else 'U%d'%age,''.join('<a class="chip" href="%s%s.html">%s</a>'%('z-gz-' if ar else 'en-z-gz-',c['k'],E(c['ar'] if ar else c['en'])) for c in CATS if c['age']==age))
    b+='<h2 id="teams">%s</h2><ul>'%('الفرق' if ar else 'Teams')
    for c in clubs:
        b+='<li>%s: %s</li>'%(tlink((c,''),ar).replace('<a class="tl"','<a class="tl"'),E(('، ' if ar else ', ').join(x['ar'] if ar else x['en'] for x in clubcats(c))))
    return b+'</ul>'
def teampage(c,ar):
    cats=clubcats(c)
    if ar:
        zl='<a href="z-giza.html">منطقة الجيزة</a>'; cl=('، ').join('<a href="z-gz-%s.html">%s</a>'%(x['k'],E(x['ar'])) for x in cats)
    else:
        zl='Giza Zone'; cl=(', ').join(E(x['en']) for x in cats)
    b='<h1 class="pt">%s</h1><h2>%s</h2><ul><li>%s: %s</li><li>%s: %s</li></ul>'%(E(clubname(c,ar)),'معلومات الفريق' if ar else 'Team info','المنطقة' if ar else 'Zone',zl,'المشاركات' if ar else 'Categories',cl)
    b+='<h2>%s</h2>'%('المباريات' if ar else 'Matches')
    for x in clubcats(c):
        ms=sorted([m for m in GOOD if m['cat']==x['k'] and c in (m['a'][0],m['b'][0]) and not (not ispl(m) and (m['cat'],frozenset([m['a'],m['b']])) in res)],key=lambda m:m['d'])
        rows=''
        for m in ms:
            mine,opp=(m['a'],m['b']) if m['a'][0]==c else (m['b'],m['a'])
            if ispl(m):
                L,R=map(int,m['x'].split('-')); f,ag=(R,L) if m['a'][0]==c else (L,R)
                sc='<b>%d - %d</b>'%(f,ag) if False else ('<b>%d</b> / %d'%(f,ag))
            elif m['x']=='PP': sc='مؤجلة' if ar else 'Postponed'
            else:
                h,mi=m['x'].split(':'); sc=('%02d:%s م'%(int(h),mi)) if ar else '%s:%s PM'%(h,mi)
            sqn=''
            if mine[1]: sqn=' ('+('الفريق ' if ar else 'Squad ')+mine[1]+')' if c!='وادي دجلة' else ' (%s %s)'%('الفريق' if ar else 'Squad',mine[1])
            vn=m['v'] and clubname(m['v'],ar) or (TBA_AR if ar else TBA_EN)
            rows+='<tr>'+td(dfmt(m['d'],ar)+'<br><small>'+(PHAR[m['phase']] if ar else PHEN[m['phase']])+'</small>')+td(E(clubname(c,ar)+(' '+sqn.strip() if sqn.strip() else '')))+td(tlink(opp,ar))+td(sc)+td(E(vn))+'</tr>'
        cols=['الموعد','فريقنا','الخصم','نقاطنا / نقاط الخصم أو الوقت','الملعب'] if ar else ['Date','Our squad','Opponent','Our pts / opp pts, or time','Venue']
        b+='<h3>%s</h3>%s'%(E(x['ar'] if ar else x['en']),table(ar,cols,rows))
    return b+'<p><a href="%s">%s</a></p>'%('z-giza.html' if ar else 'en-z-giza.html','← منطقة الجيزة' if ar else '← Giza Zone')
def main():
    render('cat',None,'منطقة الجيزة','Giza Zone','منطقة الجيزة','Giza Zone',hub(True),hub(False),'مباريات منطقة الجيزة في كرة السلة: الفئات من تحت 14 إلى تحت 20 سنة، 2026/2027.','Giza zone basketball matches: U14 to U20, 2026/2027.','p/z-giza.html','en/p/en-z-giza.html')
    for c in CATS:
        ta,te='مباريات منطقة الجيزة '+c['ar'],'Giza zone matches '+c['en']
        render('cat',None,ta,te,ta,te,catpage(c,True),catpage(c,False),'مباريات ونتائج منطقة الجيزة لفئة '+c['ar']+' لموسم 2026/2027.','Giza zone matches and results for '+c['en']+', 2026/2027.','p/z-gz-%s.html'%c['k'],'en/p/en-z-gz-%s.html'%c['k'])
    for c in clubs:
        sl='t-gz-%s.html'%SL[c]
        render('team',None,'%s - منطقة الجيزة'%clubname(c,True),'%s - Giza Zone'%clubname(c,False),clubname(c,True),clubname(c,False),teampage(c,True),teampage(c,False),'صفحة فريق %s في منطقة الجيزة لكرة السلة: الفئات والمباريات.'%clubname(c,True),'%s team page in the Giza zone: categories and matches.'%clubname(c,False),'p/'+sl,'en/p/'+sl)
main()
json.dump(dict(flagged=[(m['id'],m['cat'],str(m['d']),m['a'],m['b'],m['x'],m['flag']) for m in FL]),open('/tmp/gflags.json','w'),ensure_ascii=False)
print('ok',len(M),len(GOOD),len(FL),len(clubs))
