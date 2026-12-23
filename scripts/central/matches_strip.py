# Homepage "المباريات" section + matches page strip: date strip + match cards, generated from the central DB. Usage: matches_strip.py ROOT [YYYY-MM-DD]
import sqlite3,sys,os,re,html,datetime
from urllib.parse import quote
sys.path.insert(0,'/tmp/central')
from match_card import banner_link,card,load_coaches,label_for,load_stages,row,ROWCSS
load_coaches();load_stages()
import team_link as TL
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
TODAY=datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv)>2 else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
DAYS=21
# p/matches.html is the page for today and what is still to come: finished games live on the
# results pages, not here (user rule, 23 Dec 2026). The homepage strip keeps its own -2..+2
# window through KR below.
PAST=0
E=html.escape
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
c=sqlite3.connect('/tmp/central/multi_v3.db')
slug={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if sl and tid not in slug and os.path.exists(ROOT+'/p/'+sl): slug[tid]=sl
end=TODAY+datetime.timedelta(days=DAYS-1)
rows=c.execute("""select m.match_date,m.match_time,t.name_ar,m.team_a_id,ta.name_ar,m.slot_a,m.team_b_id,tb.name_ar,m.slot_b,v.name_ar,m.status,m.venue_id,v.map_url,m.score_a,m.score_b,m.is_walkover,t.age_group_id,t.name_ar,m.id,m.tournament_id,m.stage_id,t.region_id,ag.max_age,ag.code,sg.display_ar,sg.name_ar,m.notes,m.label_a,m.label_b
 from matches m join tournaments t on t.id=m.tournament_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id join age_groups ag on ag.id=t.age_group_id left join stages sg on sg.id=m.stage_id
 where m.match_date between ? and ? and (m.status in ('scheduled','postponed') or (m.status='finished' and m.score_a is not null and m.score_b is not null and m.match_date<=?))""",((TODAY-datetime.timedelta(days=PAST)).isoformat(),end.isoformat(),TODAY.isoformat())).fetchall()
M={}
PLACE={}
for vid,mu in c.execute("select va.venue_id,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where va.venue_id is not null and vp.map_url is not null and vp.map_url!=''"):
    PLACE.setdefault(vid,mu)
VMAP={a:m for a,m in c.execute("select va.alias,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where vp.map_url is not null and vp.map_url!=''")}
REGN=dict(c.execute('select id,name_ar from regions'))
REGN[8]='الاتحاد المصري'
PO=dict(c.execute('select id,poster_order from matches where poster_order is not null'))
def cat_of(code):
    if code=='men-senior': return 'رجال'
    if code=='women-senior': return 'سيدات'
    if code.startswith('u20'): return 'شباب' if code.endswith('boys') else 'شابات'
    return 'ناشئين' if code.endswith('boys') else 'ناشئات'
def add(d,tm,lab,a,sa,b,sb,ven,post=False,mu=None,sc=None,mid=None,tids=None,attrs=None,po=None):
    M.setdefault(d,[]).append((tm or '99:99',lab,a,sa,b,sb,ven,post,mu,sc,mid,tids,attrs,po))
for d,tm,tn,ia,na,sla,ib,nb,slb,vn,st,vid,vmu,sca,scb,wo,agid,tname,mid,trn,sid,rid,agmax,agcode,sgd,sgn,mno,la_,lb_ in rows:
    nos=(agid in (9,10,11,12,13)) or ('تأسيس' in (tname or ''))  # U13 and younger / founding categories: no score, just "انتهت"
    add(d,tm,label_for(trn,sid),(la_ or na) or sla or 'غير متاح',TL.get(ROOT,trn,ia,slug.get(ia)),(lb_ or nb) or slb or 'غير متاح',TL.get(ROOT,trn,ib,slug.get(ib)),vn,st=='postponed',vmu or PLACE.get(vid),((None,None,False) if nos else (sca,scb,wo)) if st=='finished' else None,mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None,(ia,ib),{'region':REGN.get(rid,'الاتحاد المصري'),'catg':cat_of(agcode or ''),'age':(str(agmax) if agmax and agmax<99 else ''),'comp':tn,'stage':(sgd or sgn or ''),'hl':('1' if mno=='hl' else None)},po=PO.get(mid))
for d,tm,lab,a,sla,b,slb,vt in c.execute("select match_date,match_time,label,side_a,slug_a,side_b,slug_b,venue_text from extra_fixtures where match_date between ? and ?",(TODAY.isoformat(),end.isoformat())):
    add(d,tm,lab,a,sla if sla and os.path.exists(ROOT+'/p/'+sla) else None,b,slb if slb and os.path.exists(ROOT+'/p/'+slb) else None,vt,mu=VMAP.get(vt))
def tmtxt(t):
    if t=='99:99': return ''
    h,m=map(int,t.split(':')); return '%d:%02d %s'%((h-1)%12+1,m,'م' if h>=12 else 'ص')
CSS='''<style data-ms="1">.ms{margin:0 0 6px}.ms .strip{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch;padding:4px 2px 10px;margin:0 -2px}.ms .strip::-webkit-scrollbar{height:4px}.ms .strip::-webkit-scrollbar-thumb{background:#f2d9bf;border-radius:4px}.ms .dy{flex:0 0 auto;scroll-snap-align:start;min-width:62px;border:1px solid #f2d9bf;background:#fff;border-radius:12px;padding:7px 4px 6px;text-align:center;cursor:pointer;font-family:inherit;color:#1B2A41;line-height:1.35}.ms .dy small{display:block;font-size:12px;font-weight:700;color:#666}.ms .dy b{display:block;font-size:22px;line-height:1.2}.ms .dy i{display:block;font-style:normal;font-size:11px;color:#666}.ms .dy.has:after{content:'';display:block;width:6px;height:6px;border-radius:50%;background:#E8590C;margin:3px auto 0}.ms .dy:not(.has):after{content:'';display:block;height:6px;margin:3px auto 0}.ms .dy.on{background:#E8590C;border-color:#E8590C;color:#fff}.ms .dy.on small,.ms .dy.on i{color:#FFE3D1}.ms .dy.on.has:after{background:#fff}.ms.js .pn{display:none}.ms.js .pn.on{display:block}.ms .mc{border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#FFF4E8;font-size:14px}.ms .mc small{display:block;color:#555}.ms .mc .vs{font-weight:800;color:#1B2A41;margin:2px 0}.ms .mc .vs a{color:#1B2A41!important}.ms .mc .vs .tl{color:#1B2A41}.ms .shr{display:flex;gap:8px;margin:2px 0 10px}.ms .sh{flex:1;text-align:center;padding:9px 6px;border-radius:10px;font-weight:700;font-size:14px;text-decoration:none;border:0;font-family:inherit;cursor:pointer}.ms .shr .wa{background:#25D366;color:#fff!important}.ms .shr .cp{background:#1B2A41;color:#fff}.ms .mc.done{background:#fff}.ms .sc{display:inline-block;background:#1B2A41;color:#fff;border-radius:8px;padding:0 8px;margin:0 4px;font-weight:800}.ms .fin{color:#1B2A41;font-weight:800}.ms .none{background:#FFF4E8;border-radius:10px;padding:12px;font-weight:700;color:#1B2A41}.ms .pst{color:#C24608;font-weight:800}.ms .mp{display:inline-block;margin-inline-start:6px;font-size:12px;color:#E8590C!important;font-weight:700;text-decoration:none;border-bottom:1px dotted #E8590C}.ms .mc .co{display:block;margin:1px 0 2px;font-size:12px;color:#555}.ms .mc .co a{color:#E8590C!important;font-weight:700;text-decoration:underline!important;text-underline-offset:2px}@media(min-width:701px){.ms .mc{display:inline-block;width:49%;vertical-align:top;margin-inline-end:1%}}</style>'''
CSS=CSS.replace('</style>',ROWCSS+'.ms .dh{font-weight:800;color:#1B2A41;padding:7px 10px;border-radius:8px;margin:2px 0 8px}.ms .dh0{background:#FFE3CC}.ms .dh1{background:#DCE6F2}</style>')
JS='''<script data-ms="1">(function(){if(window.__ms)return;window.__ms=1;function on(w,d){w.classList.add("js");var all=(d==='all');w.querySelectorAll('.dy').forEach(function(x){x.classList.toggle('on',all?x.dataset.d==='all':x.dataset.d===d)});w.querySelectorAll('.pn').forEach(function(x){x.classList.toggle('on',all||x.dataset.d===d)});var st=w.querySelector('.strip'),ob=w.querySelector('.dy.on');if(st&&ob)st.scrollLeft+=ob.getBoundingClientRect().left-st.getBoundingClientRect().left-(st.clientWidth-ob.offsetWidth)/2;var a=w.querySelector('a.all');if(a&&a.dataset.base)a.href=a.dataset.base+(all?'':'?d='+d)+'#ms-top';var sh=w.querySelector('.shr');if(sh){var b=w.querySelector('.dy.on'),u=new URL(a.dataset.base+(all?'':'?d='+d),location.href).href,t=all?('مباريات كرة السلة - كل الأيام:\\n'+u):('مباريات كرة السلة يوم '+b.querySelector('small').textContent+' '+b.querySelector('b').textContent+' '+b.querySelector('i').textContent+':\\n'+u);sh.querySelector('.wa').href='https://wa.me/?text='+encodeURIComponent(t);sh.querySelector('.cp').dataset.u=u}}document.addEventListener('click',function(e){var c=e.target.closest('.ms .cp');if(!c)return;var u=c.dataset.u;function ok(){c.textContent='تم نسخ الرابط ✓';setTimeout(function(){c.textContent='🔗 نسخ الرابط'},2000)}if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,function(){prompt('انسخ الرابط',u)});else prompt('انسخ الرابط',u)});document.addEventListener('click',function(e){var b=e.target.closest('.ms .dy');if(!b)return;on(b.closest('.ms'),b.dataset.d)});var q=(location.search.match(/[?&]d=(\\d{4}-\\d{2}-\\d{2}|all)/)||[])[1];document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('.ms').forEach(function(w){var d=(q&&w.querySelector('.dy[data-d="'+q+'"]'))?q:(function(){var t='';try{t=new Date().toLocaleDateString('en-CA',{timeZone:'Africa/Cairo'})}catch(e){}return w.querySelector('.dy[data-d="'+t+'"]')?t:w.querySelector('.dy.on').dataset.d})();on(w,d)})})})()</script>'''
FLT=open('/tmp/central/flt.html',encoding='utf8').read().strip()
ALLB='<button type="button" class="dy" data-d="all"><small>&#9776;</small><b>الكل</b><i>كل الأيام</i></button>'
import json as _j
_RG={2:'القاهرة',3:'الإسكندرية',4:'الجيزة',5:'البحيرة',6:'الشرقية',7:'بورسعيد',8:'الاتحاد المصري',9:'الغربية'}
_regs=[[n,_RG.get(r,'')] for n,r in c.execute("select name_ar,region_id from tournaments") if r in _RG]
_regs.sort(key=lambda x:-len(x[0]))
FLT=FLT.replace('__REGS__',_j.dumps(_regs,ensure_ascii=False))
_tn=sorted({label_for(t,s) for (t,s) in c.execute("select distinct tournament_id,stage_id from matches")})
FLT=FLT.replace('__TNAM__',_j.dumps(_tn,ensure_ascii=False))
KR=None;ON=0
def comp(pref,allbase,title_tag,cap=None):
    strip=[];panes=[]
    for k in (KR if KR is not None else range(-PAST,DAYS)):
        d=TODAY+datetime.timedelta(days=k);ds=d.isoformat();has=ds in M
        lab='اليوم' if k==0 else ('الغد' if k==1 else ('أمس' if k==-1 else WD[d.weekday()]))
        if True: strip.append('<button type="button" class="dy%s%s" data-d="%s"><small>%s</small><b>%d</b><i>%s</i></button>'%(' on' if k==ON else '',' has' if has else '',ds,lab,d.day,MO[d.month]))
        if has:
            cards='<div class="dh dh%d">%s %d %s %d</div>'%(k%2,WD[d.weekday()],d.day,MO[d.month],d.year) if title_tag=='x' else ''
            from match_rank import rank as _rank
            day=sorted(M[ds],key=lambda x:(_rank((x[12] or {}).get('catg',''),(x[12] or {}).get('comp',''),(x[12] or {}).get('stage',''),(x[12] or {}).get('age',''),ds,x[0])))
            show=day if cap is None else day[:cap]
            if title_tag in ('m','x'):
                NOWD=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
                groups={}
                for tm,l,a,sa,b,sb,v,post,mu,sc,mid,tids,at,_po in show:
                    groups.setdefault(l,[]).append((tm,a,sa,b,sb,v,post,sc,mid,at,mu))
                for l,items in groups.items():
                    cards+='<div class="mgrp"><h3 class="mgh">%s (%d)</h3>'%(banner_link(l,pref,ROOT),len(items))
                    for tm,a,sa,b,sb,v,post,sc,mid,at,mu in items:
                        live=False
                        if ds==TODAY.isoformat() and tm!='99:99' and sc is None and not post:
                            try:
                                st_=datetime.datetime.strptime(ds+' '+tm,'%Y-%m-%d %H:%M').replace(tzinfo=NOWD.tzinfo)
                                live=datetime.timedelta(0)<=NOWD-st_<=datetime.timedelta(hours=2,minutes=30)
                            except Exception: pass
                        cards+=row(l,ds,None if tm=='99:99' else tm,a,b,v,post,pref,sc,mid,live,at,mu=mu,pa=sa,pb=sb)
                    cards+='</div>'
            else:
                for tm,l,a,sa,b,sb,v,post,mu,sc,mid,tids,at,_po in show:
                    la='<a href="%s%s">%s</a>'%(pref,sa,E(a)) if sa else E(a)
                    lb='<a href="%s%s">%s</a>'%(pref,sb,E(b)) if sb else E(b)
                    cards+=card(l,ds,None if tm=='99:99' else tm,a,sa,b,sb,v,mu,post,pref,score=sc,mid=mid,tids=tids)
            if cap is not None and len(day)>cap:
                cards+='<a class="mp" href="%s?d=%s#ms-top">باقي مباريات اليوم (%d) في صفحة المباريات ←</a>'%(allbase,ds,len(day)-cap)
        else: cards='<div class="none">لا توجد مباريات مجدولة في هذا اليوم</div>'
        panes.append('<div class="pn%s" data-d="%s">%s</div>'%(' on' if k==ON else '',ds,cards))
    return '<!--MS--><div class="ms" id="ms-top"><h2 style="margin:0 0 8px;font-size:20px;color:#1B2A41;display:flex;justify-content:space-between;align-items:center;gap:8px">المباريات <a class="all" data-base="%s" href="%s?d=%s#ms-top" style="font-size:13px;color:#E8590C!important;font-weight:700;text-decoration:none">عرض الكل</a></h2><div class="strip" dir="rtl">%s</div>%s<div class="shr"><a class="sh wa" target="_blank" rel="noopener" href="#">📲 شارك مباريات اليوم</a><button type="button" class="sh cp">🔗 نسخ الرابط</button></div>%s</div><!--/MS-->'%(allbase,allbase,TODAY.isoformat(),ALLB+''.join(strip),FLT if title_tag=='m' else '',''.join(panes))
SAFE_BNR='<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">الرياضة الآمنة وحماية اللاعبات:'
def put(path,block,find_old):
    s=open(path,encoding='utf-8').read()
    # drop stale copies of the safety banner (older runs appended one per run); the fresh block carries its own
    while True:
        i=s.find(SAFE_BNR)
        if i<0: break
        j=s.find('</p>',i)
        if j<0: break
        s=s[:i]+s[j+4:]
    s=re.sub(r'<div class="cch"[^>]*>.*?</div>','',s,flags=re.S)  # strip stale coach lines; the fresh block carries its own
    if '<!--MS-->' in s:
        i=s.find('<!--MS-->');j=s.find('<!--/MS-->')+10;s=s[:i]+block+s[j:]
    else:
        i,j=find_old(s)
        if i<0: print('anchor missing',path);return
        s=s[:i]+block+s[j:]
    if 'data-ms="1"' not in s:
        s=s.replace('</head>',CSS+JS+'</head>',1) if '</head>' in s else s
    else:
        s=re.sub(r'<style data-ms="1">.*?</style>',lambda m:CSS,s,count=1,flags=re.S)
        s=re.sub(r'<script data-ms="1">.*?</script>',lambda m:JS,s,count=1,flags=re.S)
    open(path,'w',encoding='utf-8').write(s)
# homepage: replace the old card content (h2 + cards) inside the first cols2 card
def home_old(s):
    i=s.find('<div class="card"><h2>مباريات قادمة')
    if i<0: return -1,-1
    j=s.find('</div><div class="rest">',i)
    return i,j
def inner_home(s):
    return home_old(s)
KR=range(-2,3);ON=0  # homepage strip: today +-2 days, centered (permanent, user request 2026-12-01)
hb=comp('p/','p/matches.html','h',cap=3)+'<style>.ms .mc{display:block!important;width:auto!important;margin-inline-end:0!important}</style>'
KR=None;ON=0
hp=ROOT+'/index.html';s=open(hp,encoding='utf-8').read()
if '<!--MS-->' in s: put(hp,'<div class="card">'+hb+'</div>' if False else hb,None)
else:
    i,j=home_old(s)
    if i>=0:
        s=s[:i]+'<div class="card">'+hb+s[j:]
        open(hp,'w',encoding='utf-8').write(s);put(hp,hb,None)
mb=comp('','matches.html','m')
mpath=ROOT+'/p/matches.html'
put(mpath,mb,lambda s:(s.find('<h3>مباريات حسب الفئة</h3>'),s.find('<h3>مباريات حسب الفئة</h3>')))
_s=open(mpath,encoding='utf8').read()
_i=_s.find('<h3>مباريات حسب الفئة</h3>')
if _i>=0:
    _e=_s.find('<!--SHR-->',_i)
    if _e<0: _e=_s.find("<div class='post-bottom'",_i)
    if _e>_i:
        open(mpath,'w',encoding='utf8').write(_s[:_i]+_s[_e:]); print('legacy section removed')
print('strip built',TODAY,{k:len(v) for k,v in sorted(M.items())})

_p=ROOT+'/p/matches.html';_s=open(_p,encoding='utf-8').read()
_t=_s.replace('جداول مباريات كرة السلة في القاهرة','جداول مباريات كرة السلة في مصر: القاهرة والإسكندرية والشرقية')
if _t!=_s: open(_p,'w',encoding='utf-8').write(_t);print('matches H1 scope fixed')


# ---- per-competition fixtures pages (the former static matches-*.html pages): same day strip + cards, scoped to one tournament, generated from the DB ----
_names=dict(c.execute("select id,name_ar from tournaments"))
FXPAGES={}
for _cat in ('u10-boys','u10-girls','u11-boys','u11-girls','u12-boys','u12-girls','u13-boys','u13-girls'):
    _tn='مهرجان تحت %s سنة %s - منطقة الجيزة'%(_cat[1:3],'أولاد' if 'boys' in _cat else 'بنات')
    _r=c.execute("select id from tournaments where name_ar=?",(_tn,)).fetchone()
    if _r: FXPAGES['matches-gz-%s.html'%_cat]=(_r[0],_tn)
for _f,_t in (('c-u10-girls.html',100),('c-u10-boys.html',101),('c-u11-girls.html',17),('matches-u11-girls.html',17),('matches-u12-boys.html',18),('matches-u12-girls.html',19),('matches-u13-boys.html',20),('matches-u13-girls.html',21),('c-u11-boys.html',116),('c-u8-u9.html',117)): FXPAGES[_f]=(_t,None)
FXPAGES['s-alexandria-u18.html']=(10,None)
def _fx_old(s):
    i=s.find("id='post-body-")
    if i<0: return -1,-1
    i=s.find('>',i)+1
    j=s.find('<!--SHR-->',i)
    if j<0: j=s.find("<div class='post-bottom'",i)
    return i,j
for _f,(_tid,_title) in FXPAGES.items():
    _p=ROOT+'/p/'+_f
    if not os.path.exists(_p): continue
    M.clear()
    for d,tm,ct,tn,ia,na,sla,ib,nb,slb,vn,st,vid,vmu,sca,scb,wo,agid,tname,mid,trn,sid,mno,la_,lb_ in c.execute("""select m.match_date,m.match_time,m.court,t.name_ar,m.team_a_id,ta.name_ar,m.slot_a,m.team_b_id,tb.name_ar,m.slot_b,v.name_ar,m.status,m.venue_id,v.map_url,m.score_a,m.score_b,m.is_walkover,t.age_group_id,t.name_ar,m.id,m.tournament_id,m.stage_id,m.notes,m.label_a,m.label_b
 from matches m join tournaments t on t.id=m.tournament_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.status!='cancelled' and m.tournament_id=? and (m.tournament_id!=10 or m.stage_id in (select id from stages where tournament_id=10 and name_ar like 'الدور النهائي%')) """,(_tid,)).fetchall():
        add(d,tm,label_for(trn,sid),(la_ or na) or sla or 'غير متاح',TL.get(ROOT,trn,ia,slug.get(ia)),(lb_ or nb) or slb or 'غير متاح',TL.get(ROOT,trn,ib,slug.get(ib)),(vn+(' - '+(ct if ct.startswith('ملعب') else 'ملعب '+ct) if ct else '')) if vn else vn,('x' if st=='cancelled' else st=='postponed'),vmu or PLACE.get(vid),None,mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None,(ia,ib),{'hl':('1' if mno=='hl' else None)},po=PO.get(mid))
    if not M: continue
    _days=sorted(M)
    _t0=TODAY
    KR=[(datetime.date.fromisoformat(x)-_t0).days for x in _days]
    ON=next((k for k in KR if k>=0),KR[-1])
    _blk=comp('','matches.html','x')
    KR=None;ON=0
    # coaches of the competition's teams (names link to coach pages)
    _co=[]
    for _tm,_cn,_hn,_sl in c.execute("""select distinct t.name_ar,co.name,co.honorific,co.profile_slug from coach_assignments ca join coaches co on co.id=ca.coach_id join teams t on t.id=ca.team_id where ca.is_current=1 and ca.team_id in (select team_a_id from matches where tournament_id=? union select team_b_id from matches where tournament_id=?)""",(_tid,_tid)):
        _pg=(_sl or '')+('' if (_sl or '').endswith('.html') else '.html') if _sl else None
        _nm=((_hn+' ') if _hn else '')+_cn
        _co.append('%s: %s'%(E(_tm),('<a href="%s">%s</a>'%(_pg,E(_nm))) if _pg and os.path.exists(ROOT+'/p/'+_pg) else E(_nm)))
    if _co: _blk+='<div class="cch" style="margin:10px 0;font-size:14px"><b>المدربون:</b> '+' | '.join(_co)+'</div>'
    if 'girls' in _f:
        _blk+='<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">الرياضة الآمنة وحماية اللاعبات: <a href="safety-girls-code.html">مدونة السلوك 2025 لحماية اللاعبات والفتيات</a> — قواعد ملزمة وقنوات شكوى لحماية النساء والفتيات في المنشآت الرياضية.</p>'

    def _fx_ins(s):
        i=s.find("<div class='post-body entry-content")
        if i<0: return -1,-1
        i=s.find('>',i)+1
        return i,i
    if _f=='s-alexandria-u18.html': put(_p,_blk,_fx_ins)
    elif not os.path.basename(_p).startswith('c-'): put(_p,_blk,_fx_old)
    _cp=ROOT+'/p/'+{17:'c-u11-girls.html',100:'c-u10-girls.html',101:'c-u10-boys.html',18:'c-u12-boys.html',19:'c-u12-girls.html',20:'c-u13-boys.html',21:'c-u13-girls.html',116:'c-u11-boys.html',117:'c-u8-u9.html'}.get(_tid,'-none-')
    if os.path.exists(_cp):
        def _c_old(s):
            i=s.find('<h3 style="color:#1B2A41;margin:14px 0 6px">المباريات</h3>')
            if i<0: return -1,-1
            k=s.rfind('<div class="mc"');
            j=s.find('</small></div>',s.find('</div>',k))+len('</small></div>')
            return i,j
        import comp_link as _CL
        _bar=[]
        for _i2,_n2 in c.execute("select tr.id,tr.name_ar from tournaments tr join age_groups a on a.id=tr.age_group_id where tr.region_id=2 and a.max_age<=13 order by a.max_age,tr.id"):
            _f2=_CL.get(ROOT,_i2)
            if not _f2 or not os.path.exists(ROOT+'/p/'+_f2): continue
            _nm=re.sub(r' - مباريات فقط$','',_n2).replace('مباريات القاهرة ','')
            _bar.append('<a href="%s" style="display:inline-block;padding:5px 11px;margin:3px;border-radius:16px;font-size:13px;text-decoration:none;%s">%s</a>'%(_f2,'background:#E8590C;color:#fff;font-weight:700' if _i2==_tid else 'background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf',E(_nm)))
        _bh='<nav class="ubar" aria-label="فئات تحت 13" style="margin:8px 0 12px"><b style="display:block;margin-bottom:4px;color:#1B2A41">فئات تحت 13 في القاهرة - <a href="minis-cairo.html">مباريات براعم منطقة القاهرة (كل الفئات)</a></b>'+''.join(_bar)+'</nav>'
        _bh+='<p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-right:4px solid #E8590C;font-size:14px"><b>ملحوظة: مباريات تأسيس، لا تُحسب نتيجة في هذه المباراة.</b></p>'
        put(_cp,_blk.replace('<!--MS-->','<!--MS-->'+_bh,1),_c_old)
    if _title:
        _s=open(_p,encoding='utf8').read()
        _s=re.sub(r"(<h1 class='post-title entry-title'>)[^<]*",lambda m:m.group(1)+_title,_s,count=1)
        _s=re.sub(r'<title>[^<]*</title>','<title>%s | Egy Basketball</title>'%_title,_s,count=1)
        open(_p,'w',encoding='utf8').write(_s)
    print('fixtures page',_f,sum(len(v) for v in M.values()),'matches',len(M),'days')

# ---- "مباريات براعم منطقة X": one page per zone with all under-13 categories (chips filter inside); every field from the DB ----
ZSLUG={2:('cairo','القاهرة'),4:('giza','الجيزة'),14:('dakahlia','الدقهلية ودمياط')}
MINIS_CSS='<style data-minis="1">.ubar2{margin:8px 0 12px}.ubar2 button{padding:5px 11px;margin:3px;border-radius:16px;font-size:13px;border:1px solid #f2d9bf;background:#FFF4E8;color:#1B2A41;cursor:pointer;font-family:inherit}.ubar2 button.on{background:#E8590C;color:#fff;font-weight:700;border-color:#E8590C}</style>'
MINIS_JS='<script data-minis="1">(function(){document.addEventListener("click",function(e){var b=e.target.closest(".ubar2 button");if(!b)return;var w=b.closest(".ubar2");w.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===b)});var k=b.dataset.k;document.querySelectorAll(".ms .mcr").forEach(function(m){m.style.display=(!k||(m.dataset.cat||"").indexOf(k)>-1)?"":"none"});document.querySelectorAll(".ms .mgrp").forEach(function(g){var any=false;g.querySelectorAll(".mcr").forEach(function(m){if(m.style.display!=="none")any=true});g.style.display=any?"":"none"})})})()</script>'
def build_minis(rid):
    slug_,zn=ZSLUG[rid]
    tl=c.execute("select tr.id,tr.name_ar from tournaments tr join age_groups a on a.id=tr.age_group_id where tr.region_id=? and a.max_age<=13 order by a.max_age,tr.id",(rid,)).fetchall()
    if not tl: return
    M.clear()
    ids=[t[0] for t in tl]
    for d,tm,ct,ia,na,sla,ib,nb,slb,vn,st,vid,vmu,mid,trn,sid,la_,lb_ in c.execute("select m.match_date,m.match_time,m.court,m.team_a_id,ta.name_ar,m.slot_a,m.team_b_id,tb.name_ar,m.slot_b,v.name_ar,m.status,m.venue_id,v.map_url,m.id,m.tournament_id,m.stage_id,m.label_a,m.label_b from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.status!='cancelled' and m.tournament_id in (%s) and m.match_date is not null"%','.join('?'*len(ids)),ids).fetchall():
        sc=(None,None,False) if st=='finished' else None
        add(d,tm,label_for(trn,sid),(la_ or na) or sla or 'غير متاح',TL.get(ROOT,trn,ia,slug.get(ia)),(lb_ or nb) or slb or 'غير متاح',TL.get(ROOT,trn,ib,slug.get(ib)),(vn+(' - '+(ct if ct.startswith('ملعب') else 'ملعب '+ct) if ct else '')) if vn else vn,('x' if st=='cancelled' else st=='postponed'),vmu or PLACE.get(vid),sc,mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None,(ia,ib),po=PO.get(mid))
    global KR,ON
    if not M: return
    days=sorted(M);KR=[(datetime.date.fromisoformat(x)-TODAY).days for x in days];ON=next((k for k in KR if k>=0),KR[-1])
    blk=comp('','matches.html','x');KR=None;ON=0
    chips=['<button type="button" class="on" data-k="">الكل</button>']
    for _i,_n in tl:
        _nm=re.sub(r' - مباريات فقط$','',_n).replace('مباريات '+zn+' ','')
        chips.append('<button type="button" data-k="%s">%s</button>'%(E(re.sub(r' - مباريات فقط$','',_n),quote=True),E(_nm)))
    blk=blk.replace('<!--MS-->','<!--MS--><nav class="ubar2" aria-label="الفئات">'+''.join(chips)+'</nav><p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-right:4px solid #E8590C;font-size:14px"><b>ملحوظة: مباريات تأسيس، لا تُحسب نتيجة في هذه المباراة.</b></p>',1)
    _pref={}
    for _f2,(_t2,_) in FXPAGES.items():
        if _t2 in ids and os.path.exists(ROOT+'/p/'+_f2) and (_t2 not in _pref or _f2.startswith('matches-')):
            _pref[_t2]=_f2
    _lk=[]
    for _i,_n in tl:
        _f2=_pref.get(_i)
        if not _f2: continue
        _nm=re.sub(r' - مباريات فقط$','',_n).replace('مباريات '+zn+' ','')
        _lk.append('<a href="%s" style="display:inline-block;padding:5px 11px;margin:3px;border-radius:16px;font-size:13px;text-decoration:none;background:#1B2A41;color:#fff;font-weight:700">%s</a>'%(_f2,E(_nm)))
    if _lk: blk=blk.replace('</nav><p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-right:4px solid #E8590C;font-size:14px"><b>ملحوظة:','</nav><nav class="ubar2" aria-label="صفحات الجداول" style="margin:4px 0 8px"><b style="display:block;margin-bottom:4px;color:#1B2A41">صفحات الجداول لكل فئة:</b>'+''.join(_lk)+'</nav><p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-right:4px solid #E8590C;font-size:14px"><b>ملحوظة:',1)
    title='مباريات براعم منطقة '+zn
    desc='مواعيد وأماكن مباريات براعم منطقة %s (تحت 10 إلى تحت 13، أولاد وبنات): مباريات كل يوم، وملعب كل مباراة على الخريطة، وروابط المشاركة. بدون نتائج أو ترتيب لهذه الأعمار.'%zn
    url='https://egybasketball.com/p/minis-%s.html'%slug_
    s=open(ROOT+'/p/matches-u12-boys.html',encoding='utf-8').read()
    s=re.sub(r'<meta[^>]*(?:property=.og:|name=.twitter:|name=.description)[^>]*>\s*','',s)
    s=re.sub(r'<link[^>]*rel=.(?:canonical|alternate).[^>]*>\s*','',s)
    en_url='https://egybasketball.com/en/p/en-minis-%s.html'%slug_
    meta=('<meta name="description" content="%s"><meta property="og:type" content="website"><meta property="og:locale" content="ar_EG"><meta property="og:site_name" content="Egy Basketball"><meta property="og:title" content="%s | Egy Basketball"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="https://egybasketball.com/img/og-default-ar.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="https://egybasketball.com/img/og-default-ar.jpg"><link rel="canonical" href="%s"><link rel="alternate" hreflang="ar-EG" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">')%(E(desc,quote=True),E(title,quote=True),E(desc,quote=True),url,E(title,quote=True),E(desc,quote=True),url,url,en_url,url)
    s=s.replace('</head>',meta+'</head>',1)
    s=re.sub(r'<title>[^<]*</title>','<title>%s | Egy Basketball</title>'%title,s,count=1)
    s=re.sub(r"(<h1 class='post-title entry-title'>)[^<]*",lambda m:m.group(1)+title,s,count=1)
    s=re.sub(r'<style data-minis="1">.*?</style>|<script data-minis="1">.*?</script>','',s,flags=re.S)
    s=s.replace('</head>',MINIS_CSS+MINIS_JS+'</head>',1)
    p=ROOT+'/p/minis-%s.html'%slug_
    open(p,'w',encoding='utf-8').write(s)
    put(p,blk,_fx_old)
    _s=open(p,encoding='utf-8').read()
    # lead paragraph after block: link back to the zone page
    print('minis page',p,sum(len(v) for v in M.values()),'matches')
for _rid in ZSLUG: build_minis(_rid)
