# -*- coding: utf-8 -*-
"""PREVIEW ONLY: design of a single match page (Giza U16 boys: Zamalek (A) 42-31 Zayed United)."""
import os,re,html,sys,glob,datetime as dt,urllib.parse
os.environ['TEAM_OUT']='/tmp/central/enh_out'
sys.path.insert(0,'/tmp/central'); import team_pages as tp
db=tp.db; E=html.escape; CS=tp.CS; ABS='https://egybasketball.com/p/'
MID=2626; TID=30
m=db.execute("select m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,ta.id,ta.name_ar,tb.id,tb.name_ar,v.name_ar,s.name_ar,m.group_id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id where m.id=?",(MID,)).fetchone()
d,tm,st,wo,sa,sb,ia,na,ib,nb,ven,stg,gid=m
file={}
for f in glob.glob('/tmp/gm/p/t-gz-*-u16-boys*.html'):
    x=open(f,encoding='utf8').read(); h=re.search(r'<h1 class="pt">([^<]*)</h1>',x)
    if h: file[html.unescape(h.group(1)).strip()]=os.path.basename(f)
def tl(n): return '<a class="tl" href="%s%s">%s</a>'%(ABS,file[n],E(n)) if n in file else E(n)
dd=dt.date.fromisoformat(d); WD=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
datestr='%s %02d/%02d/%d'%(WD[dd.weekday()],dd.day,dd.month,dd.year)
winner=na if sa>sb else nb
def box(n,s_,win): return '<div style="flex:1;text-align:center"><div style="font-weight:800;font-size:15px">%s</div><div style="font-size:40px;font-weight:900;color:%s">%d</div></div>'%(tl(n),'#E8590C' if win else '#1B2A41',s_)
score=('<div dir="rtl" style="display:flex;align-items:center;gap:6px;background:#FFF4E8;border:2px solid #E8590C;border-radius:14px;padding:12px 8px;margin:8px 0">'+box(na,sa,sa>sb)+'<div style="font-size:24px;color:#888">-</div>'+box(nb,sb,sb>sa)+'</div>')
facts=[('الحالة','<b>انتهت</b>'),('التاريخ',datestr),('الوقت',E(tm) if tm else 'يُعلن لاحقاً'),('الملعب',E(ven or 'يُعلن لاحقاً')),('البطولة','ناشئين تحت 16 سنة، منطقة الجيزة، موسم 2026/2027'),('المرحلة',E(stg)),('الفائز',tl(winner)+' (يحصل على نقطتين، والخاسر على نقطة)')]
ft=tp.table(['البند','التفاصيل'],['<tr><td style="%s;font-weight:700">%s</td><td style="%s">%s</td></tr>'%(CS,k,CS,v) for k,v in facts])
# each team's record from finished matches of this tournament
def rec(t):
    w=l=pf=pa=0
    for ta,x,y in db.execute("select team_a_id,score_a,score_b from matches where tournament_id=? and status='finished' and (team_a_id=? or team_b_id=?)",(TID,t,t)):
        u,o=(x,y) if ta==t else (y,x); pf+=u; pa+=o
        if u>o: w+=1
        else: l+=1
    return w,l,pf,pa
rows=[]
for t,n in ((ia,na),(ib,nb)):
    w,l,pf,pa=rec(t); rows.append('<tr><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td></tr>'%(CS,tl(n),CS,w+l,CS,w,CS,l,CS,w*2+l))
rt=tp.table(['الفريق','لعب','فوز','خسارة','نقاط'],rows)
def others(t,n):
    out=[]
    for mid,dx,ta,x,y,tb_,stt,nn in db.execute("select m.id,m.match_date,m.team_a_id,m.score_a,m.score_b,m.team_b_id,m.status,case when m.team_a_id=? then tb.name_ar else ta.name_ar end from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?) and m.id<>? order by m.match_date",(t,TID,t,t,MID)):
        dx_=dt.date.fromisoformat(dx); u,o=(x,y) if ta==t else (y,x)
        res=('فوز' if u>o else 'خسارة')+' %d-%d'%(u,o) if stt=='finished' else 'مؤجلة'
        out.append('<tr><td style="%s">%02d/%02d</td><td style="%s">%s</td><td style="%s">%s</td></tr>'%(CS,dx_.day,dx_.month,CS,tl(nn),CS,res))
    return '<h3>مباريات %s الأخرى في البطولة</h3>'%E(n)+tp.table(['التاريخ','الخصم','النتيجة'],out)
wa='https://wa.me/?text='+urllib.parse.quote('%s %d-%d %s\nناشئين تحت 16 سنة، الجيزة\nhttps://egybasketball.com/p/m-gz-u16-boys-20261016-zamalek-a-vs-zayed-united.html'%(na,sa,sb,nb))
body=('<div dir="rtl" style="text-align:right"><h1 class="pt">%s %d - %d %s</h1><p><small>مباراة · ناشئين تحت 16 سنة · منطقة الجيزة · %s</small></p>'%(E(na),sa,sb,E(nb),datestr)
 +score+'<p><a class="chip" href="%s" style="display:inline-block;background:#25D366;color:#fff;padding:6px 14px;border-radius:14px;text-decoration:none;font-weight:700">شارك النتيجة على واتساب</a></p>'%wa
 +'<h2>تفاصيل المباراة</h2>'+ft+'<h2>سجل الفريقين في البطولة</h2>'+rt+others(ia,na)+others(ib,nb)
 +'<p><small>الفئات تحت 18 سنة: بيانات على مستوى الفريق فقط. النتائج كما أُدخلت حتى الآن.</small></p>'
 +'<p><a href="%sz-gz-u16-boys.html">← مباريات منطقة الجيزة ناشئين تحت 16 سنة</a> · <a href="%s%s">صفحة %s</a> · <a href="%s%s">صفحة %s</a></p></div>'%(ABS,ABS,file[na],E(na),ABS,file[nb],E(nb)))
h=tp.TPL[:tp.i0]+body+tp.TPL[tp.i1:]
from urllib.parse import urljoin
h=re.sub(r'\b(href|src)="([^"]*)"',lambda x:x.group(0) if x.group(2).startswith(('http','#','mailto:','tel:','data:','javascript:','//')) or not x.group(2) else '%s="%s"'%(x.group(1),urljoin(tp.BASE,x.group(2))),h)
h=re.sub(r'<title>.*?</title>','<title>%s %d-%d %s | ناشئين تحت 16 سنة (معاينة)</title>'%(E(na),sa,sb,E(nb)),h,count=1,flags=re.S)
h=re.sub(r'<link[^>]*rel="canonical"[^>]*>|<link[^>]*hreflang[^>]*>','',h); h=h.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
k=h.find('>',h.find('<body'))+1
h=h[:k]+'<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة تصميم صفحة مباراة (لم تُنشر)</div>'+h[k:]
open('/tmp/central/enh_out/match-gz-u16-boys-2626.html','w',encoding='utf8').write(h); print('ok')
