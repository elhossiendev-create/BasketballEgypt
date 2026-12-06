# -*- coding: utf-8 -*-
"""PREVIEW ONLY: club record page (Zamalek, Giza) + its team pages, from the central DB, in the live page template."""
import os,re,html,sqlite3,json,sys
os.environ['TEAM_OUT']='/tmp/central/club_out'; os.makedirs('/tmp/central/club_out',exist_ok=True)
sys.path.insert(0,'/tmp/central'); import team_pages as tp
E=html.escape; db=tp.db
CLUB=127; LIVE='t-gz-zamalek'   # live slug read from the existing live page (p/t-gz-zamalek.html); not guessed
assert os.path.exists('/tmp/gm/p/%s.html'%LIVE)
ents=db.execute("select tr.id,a.code,a.name_ar,a.max_age,t.id,t.name_ar,t.squad_label from tournament_teams tt join teams t on t.id=tt.team_id join tournaments tr on tr.id=tt.tournament_id join age_groups a on a.id=tr.age_group_id where t.club_id=? and tr.region_id=4 order by a.max_age,a.code,t.squad_label",(CLUB,)).fetchall()
def slug(tid_,team_id):
    code,sq=[(e[1],e[6]) for e in ents if e[0]==tid_ and e[4]==team_id][0]
    return '%s-%s%s.html'%(LIVE,code,('-'+{'أ':'a','ب':'b','ج':'c'}[sq]) if sq else '')
# team pages
for tid_,code,aname,mx,team_id,tname,sq in ents:
    tp.tid=tid_; tp.age=(mx,aname); tp.BACK=['z-gz-%s.html'%code,'مباريات منطقة الجيزة '+aname]
    tp.SAMPLES=[tname]; tp.slug=(lambda n,_t=tid_,_i=team_id: slug(_t,_i))
    tp.page(tname)
# club page
CS=tp.CS;HS=tp.HS
def table(head,rows): return tp.table(head,rows)
rows=[];tot=dict(p=0,w=0,l=0,pf=0,pa=0,pts=0)
for tid_,code,aname,mx,team_id,tname,sq in ents:
    for sname,gord,rk,pl,w,l,pf,pa,pts,gsize in db.execute("select st.name_ar,g.ordinal,s.rank,s.played,s.wins,s.losses,s.pf,s.pa,s.pts,(select count(*) from standings s2 where s2.group_id=g.id) from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id where st.tournament_id=? and s.team_id=? order by st.ordinal",(tid_,team_id)):
        rows.append('<tr><td style="%s">%s</td><td style="%s"><a class="tl" href="%s">%s</a></td><td style="%s">%d / %d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s"><b>%d</b></td></tr>'%(CS,E(aname),CS,slug(tid_,team_id),E(tname),CS,rk,gsize,CS,w,CS,l,CS,pts))
        for k,v in zip(('p','w','l','pf','pa','pts'),(pl,w,l,pf,pa,pts)): tot[k]+=v
ntour=len({e[0] for e in ents}); nteam=len(ents)
import base64
LOGO='data:image/webp;base64,'+base64.b64encode(open('/tmp/central/logos/zamalek.webp','rb').read()).decode()
EMPTY='<span style="color:#888;font-style:italic">لم تُضف بعد</span>'
info=[('المنطقة','<a href="z-giza.html">منطقة الجيزة</a>'),('عدد الفرق المسجلة (فريق × بطولة)',str(nteam)),('البطولات المشارَك فيها',str(ntour)),('سنة التأسيس',EMPTY),('الشعار','<img src="'+LOGO+'" alt="شعار نادي الزمالك" width="56" height="56" style="object-fit:contain;vertical-align:middle"><br><small>المصدر: <a href="https://www.zamaleksc.com/" rel="nofollow noopener">الموقع الرسمي للنادي (zamaleksc.com)</a></small>'),('الملعب الرئيسي',EMPTY),('التواصل (هاتف / بريد / موقع)',EMPTY),('الإداريون',EMPTY),('المدربون',EMPTY)]
body=('<div dir="rtl" style="text-align:right"><h1 class="pt">الزمالك</h1><p><small>سجل النادي · منطقة الجيزة · موسم 2026/2027</small></p>'
 +'<h2>بيانات النادي</h2><div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><tbody>'+''.join('<tr><td style="%s;font-weight:700;width:42%%">%s</td><td style="%s">%s</td></tr>'%(CS,k,CS,v) for k,v in info)+'</tbody></table></div>'
 +'<h2>ملخص النتائج (كل الفرق، موسم 2026/2027)</h2><p>لعب <b>%d</b>، فوز <b>%d</b>، خسارة <b>%d</b>، له %d، عليه %d، مجموع النقاط <b>%d</b> (الفوز نقطتان، الخسارة نقطة، الانسحاب صفر).</p>'%(tot['p'],tot['w'],tot['l'],tot['pf'],tot['pa'],tot['pts'])
 +'<h2>الفرق والبطولات</h2>'+table(['الفئة','الفريق','المركز','ف','خ','نقاط'],rows)
 +'<p><small>الفئات تحت 18 سنة: بيانات على مستوى الفريق فقط، ولا تُنشر قوائم لاعبين. اضغط اسم الفريق لصفحته.</small></p>'
 +'<h2>الحكام والمدربون</h2><p>تُضاف لاحقاً من مصادر رسمية أو منشورة فقط.</p>'
 +'<p><a href="z-giza.html">← منطقة الجيزة</a></p>')
T=tp.TPL; h=T[:tp.i0]+body+T[tp.i1:]
from urllib.parse import urljoin
def fix(m):
    v=m.group(2)
    if v.startswith(('http','#','mailto:','tel:','data:','javascript:','//')) or not v or v.startswith(LIVE+'-'): return m.group(0)
    return '%s="%s"'%(m.group(1),urljoin(tp.BASE,v))
h=re.sub(r'\b(href|src)="([^"]*)"',fix,h)
h=re.sub(r'<title>.*?</title>','<title>سجل النادي: الزمالك (معاينة)</title>',h,count=1,flags=re.S)
h=re.sub(r'<link[^>]*rel="canonical"[^>]*>|<link[^>]*hreflang[^>]*>','',h)
h=h.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
k=h.find('>',h.find('<body'))+1
h=h[:k]+'<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة: سجل النادي من قاعدة البيانات الجديدة، وليس الموقع المنشور</div>'+h[k:]
open('/tmp/central/club_out/club-zamalek-giza.html','w',encoding='utf8').write(h)
print(len(ents),'team pages;',len(rows),'rows;',tot)
print(sorted(os.listdir('/tmp/central/club_out')))
