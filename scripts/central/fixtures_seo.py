import re,html,json,sys,datetime
R='/tmp/gm/'
TODAY=datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
LG={'ar':[('u20-boys','تحت 20 سنة أولاد'),('u20-girls','تحت 20 سنة بنات'),('u18-boys','تحت 18 سنة أولاد'),('u18-girls','تحت 18 سنة بنات'),('u16-boys','تحت 16 سنة أولاد'),('u16-girls','تحت 16 سنة بنات'),('u14-boys','تحت 14 سنة أولاد'),('u14-girls','تحت 14 سنة بنات')],
    'en':[('u20-boys','U20 boys'),('u20-girls','U20 girls'),('u18-boys','U18 boys'),('u18-girls','U18 girls'),('u16-boys','U16 boys'),('u16-girls','U16 girls'),('u14-boys','U14 boys'),('u14-girls','U14 girls')]}
import glob,collections
def _norm(x):
    x=re.sub(r'[\u064B-\u065F]','',x); x=x.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي')
    return re.sub(r'\s+',' ',x).strip()
TM=collections.defaultdict(list)
for _f in glob.glob(R+'p/t-*.html'):
    _s=open(_f,encoding='utf-8').read(); _t=re.search(r'<title>(.*?)</title>',_s).group(1).split('|')[0].strip()
    TM[_norm(html.unescape(_t))].append(_f.split('/')[-1])
TE=collections.defaultdict(list)
for _f in glob.glob(R+'en/p/t-*.html'):
    _s=open(_f,encoding='utf-8').read(); _t=re.search(r'<title>(.*?)</title>',_s).group(1).split('|')[0].strip()
    TE[html.unescape(_t).lower()].append(_f.split('/')[-1])
OVR={'وادي دجلة':'t-wadi-degla.html'}
OVE={'Wadi Degla':'t-wadi-degla.html','Madinet Nasr':'t-nasr-city.html'}
def tlink(n,ar):
    if not ar:
        sl=OVE.get(n) or (TE[n.lower()][0] if len(TE.get(n.lower(),[]))==1 else None)
        return '<a href="%s" style="color:#1B2A41;text-decoration:underline">%s</a>'%(sl,html.escape(n)) if sl else html.escape(n)
    sl=OVR.get(n) or (TM[_norm(n)][0] if len(TM.get(_norm(n),[]))==1 else None)
    return '<a href="%s" style="color:#1B2A41;text-decoration:underline">%s</a>'%(sl,html.escape(n)) if sl else html.escape(n)
def txt(x): return html.unescape(re.sub('<[^>]+>','',x)).strip()
def parse(lang,slug):
    f=R+('p/c-%s.html'%slug if lang=='ar' else 'en/p/en-c-%s.html'%slug)
    s=open(f,encoding='utf-8').read()
    import sys as _s; _s.path.insert(0,'/tmp/central'); from nest_comp import flat_upcoming; s=flat_upcoming(s)
    key='المباريات القادمة (' if lang=='ar' else 'Upcoming matches ('
    i=s.find(key); e=s.find('</table>',i)
    if '<!--SF-->' in s: i=s.find('<!--SF-->'); e=s.find('<!--/SF-->',i)
    out=[]; date=None
    for r in re.findall(r'<tr>(.*?)</tr>',s[i:e],re.S):
        c=[txt(x) for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)]
        if len(c)==1:
            m=re.search(r'(\d{1,2})/(\d{2})',c[0])
            if m:
                d,mo=int(m.group(1)),int(m.group(2)); date=(datetime.date(2026 if mo>=8 else 2027,mo,d),c[0])
        elif len(c)==5 and date and c[1] in ('لم تُلعب بعد','Not played yet','بدون نتيجة مسجلة','No result recorded','مباراة قادمة','Upcoming match','النتيجة غير مسجلة','Result not recorded'):
            out.append((date,c[0],c[2],c[3],c[4]))
        elif len(c)==4 and date and '<!--SF-->' in s and re.match(r'\d+:\d+',c[3]):
            out.append((date,c[0],c[1],c[2],c[3]))
    return out
def tm(t):
    m=re.match(r'(\d+):(\d+)\s*(م|ص|PM|AM)',t)
    h=int(m.group(1)); pm=m.group(3) in('م','PM')
    if pm and h<12:h+=12
    return '%02d:%s'%(h,m.group(2)), t
def build(lang):
    ar=lang=='ar'; E=html.escape
    CS='border:1px solid #bbb;padding:4px'
    allg=[]
    for slug,name in LG[lang]:
        g=[x for x in parse(lang,slug) if x[0][0]>=TODAY]
        g.sort(key=lambda x:(x[0][0],tm(x[4])[0]))
        allg.append((slug,name,g))
    H=['الوقت','الفريقان','الملعب'] if ar else ['Time','Teams','Venue']
    th=''.join('<th style="%s;background:#eee">%s</th>'%(CS,h) for h in H)
    def table(rows):
        out='<div class="tw"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>'%('rtl' if ar else 'ltr',th)
        last=None
        for d,a,b,v,t in rows:
            if d[1]!=last: out+='<tr><td colspan="3" style="border:1px solid #bbb;padding:5px 8px;background:#FFD9BF;color:#1B2A41;font-weight:800">%s</td></tr>'%E(d[1]); last=d[1]
            v=v or ('يُعلن لاحقاً' if ar else 'To be announced')
            out+='<tr>'+''.join('<td style="%s;background:#FFF3EA">%s</td>'%(CS,x) for x in (E(t),'%s × %s'%(tlink(a,ar),tlink(b,ar)),E(v)))+'</tr>'
        return out+'</tbody></table></div>'
    td=[(n,[x for x in g if x[0][0]==TODAY]) for _,n,g in allg]
    CSSX="<style>#fixtures-upcoming details.grp{margin:10px 0;border:2px solid #E8590C;border-radius:12px;overflow:hidden;background:#fff}#fixtures-upcoming details.grp>summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:8px;padding:12px 14px;font-weight:800;font-size:18px;color:#1B2A41;background:#FFF4E8;-webkit-tap-highlight-color:transparent}#fixtures-upcoming details.grp>summary::-webkit-details-marker{display:none}#fixtures-upcoming details.grp>summary::after{content:'\\25BE';color:#E8590C;font-size:22px;line-height:1;transition:transform .2s}#fixtures-upcoming details.grp[open]>summary{border-bottom:2px solid #E8590C}#fixtures-upcoming details.grp[open]>summary::after{transform:rotate(180deg)}#fixtures-upcoming details.grp>.gin{padding:10px}</style>"
    sec='<!--FX-START-->'+CSSX+'<section id="fixtures-upcoming" dir="%s" style="margin:18px 0">'%('rtl' if ar else 'ltr')
    sec+='<h2>%s</h2>'%('جدول مباريات دوري القاهرة للمراحل السنية: اليوم والقادمة' if ar else 'Cairo youth league fixtures: today and upcoming')
    sec+='<p>%s</p>'%('مباريات دوري القاهرة للمراحل السنية 2026/2027 لكل فئة: التاريخ والوقت والملعب. المباريات هنا لم تُلعب بعد.' if ar else 'Cairo youth stage fixtures for 2026/2027 by age group: date, time and venue. These matches have not been played yet.')
    sec+='<h3>%s</h3>'%(('مباريات اليوم %s'%TODAY.strftime('%d/%m/%Y')) if ar else "Today's matches %s"%TODAY.strftime('%d/%m/%Y'))
    any_t=False
    for n,rows in td:
        if rows:
            any_t=True; sec+='<details class="grp" open><summary>%s</summary><div class="gin">%s</div></details>'%(E(('دوري القاهرة ' if ar else 'Cairo ')+n),table(rows))
    if not any_t: sec+='<p>%s</p>'%('مفيش مباريات متسجلة النهارده في دوري القاهرة للمراحل السنية.' if ar else 'No Cairo youth stage matches are listed today.')
    sec+='<h3>%s</h3>'%('المباريات القادمة حسب الفئة' if ar else 'Upcoming matches by age group')
    ev=[]
    for slug,name,g in allg:
        if not g: continue
        sec+='<details class="grp"><summary><span>%s</span></summary><div class="gin">%s</div></details>'%(E(('دوري القاهرة ' if ar else 'Cairo ')+name),table(g))
        for d,a,b,v,t in g:
            if (d[0]-TODAY).days<=14:
                hhmm,_=tm(t)
                e={"@type":"SportsEvent","name":"%s - %s"%(a,b),"sport":"Basketball","startDate":"%sT%s:00+02:00"%(d[0].isoformat(),hhmm),
                   "eventStatus":"https://schema.org/EventScheduled","homeTeam":{"@type":"SportsTeam","name":a},"awayTeam":{"@type":"SportsTeam","name":b},
                   "superEvent":{"@type":"SportsEvent","name":('دوري القاهرة للمراحل السنية 2026/2027 - ' if ar else 'Cairo Youth Stages 2026/2027 - ')+name}}
                e["description"]=(('مباراة %s و%s في دوري القاهرة للمراحل السنية 2026/2027، %s.'%(a,b,name)) if ar else ('%s vs %s in the Cairo Youth Stages 2026/2027, %s.'%(a,b,name)))
                e["image"]="https://egybasketball.com/img/og-cover.webp"
                e["organizer"]={"@type":"Organization","name":"منطقة القاهرة لكرة السلة" if ar else "Cairo Basketball Region"}
                e["location"]={"@type":"Place","name":v or ('يُعلن لاحقاً' if ar else 'To be announced'),"address":{"@type":"PostalAddress","addressLocality":"Cairo","addressCountry":"EG"}}
                ev.append(e)
    sec+='<p style="font-size:13px;color:#666">%s</p>'%('مباريات تحت 13 سنة وأصغر في الأقسام فوق: مواعيد فقط بدون نتائج أو ترتيب.' if ar else 'Under-13 and younger matches are shown above as fixtures only, with no results or standings.')
    sec+='</section>'
    if ev: sec+='<script type="application/ld+json">%s</script>'%json.dumps(ev,ensure_ascii=False)
    sec+='<!--FX-END-->'
    return sec,len(ev),sum(len(g) for _,_,g in allg)
for lang,f in (('ar','p/matches.html'),('en','en/p/en-matches.html')):
    s=open(R+f,encoding='utf-8').read()
    s=re.sub(r'<!--FX-START-->.*?<!--FX-END-->','',s,flags=re.S)
    sec,ne,ng=build(lang)
    k=s.find('<script>(function(){try{var f=function(d)')
    if k<=0: print("matches marker gone, skipped",f); continue
    s=s[:k]+sec+s[k:]
    open(R+f,'w',encoding='utf-8').write(s)
    print(lang,'games',ng,'events',ne,len(sec))
