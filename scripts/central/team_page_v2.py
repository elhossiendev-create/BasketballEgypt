# -*- coding: utf-8 -*-
"""PREVIEW ONLY: team page v2 (basics block, clearer results table, indicative-standings wording). Sample: Zamalek (A) U16 boys, Giza."""
import os,re,html,sys,datetime as dt,glob
os.environ['TEAM_OUT']='/tmp/central/enh_out'
sys.path.insert(0,'/tmp/central'); import team_pages as tp
db=tp.db; E=html.escape; CS=tp.CS; HS=tp.HS; HL=tp.HL
TID=30; TEAM=257; CLUB='t-gz-zamalek'
WD=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def dfull(i):
    if not i: return 'التاريخ غير محدد'
    d=dt.date.fromisoformat(i); return '%s %02d/%02d/%d'%(WD[d.weekday()],d.day,d.month,d.year)
ABS='https://egybasketball.com/p/'
file={}
for f in glob.glob('/tmp/gm/p/t-gz-*-u16-boys*.html'):
    x=open(f,encoding='utf8').read(); h=re.search(r'<h1 class="pt">([^<]*)</h1>',x)
    if h: file[html.unescape(h.group(1)).strip()]=os.path.basename(f)
MATCHPAGE={}   # match id -> url; none exist yet, so no match-page column is shown
def tl(n,bold=False):
    t=E(n); t='<b>%s</b>'%t if bold else t
    return '<a class="tl" href="%s%s">%s</a>'%(ABS,file[n],t) if n in file else t
import base64
LOGO='data:image/webp;base64,'+base64.b64encode(open('/tmp/central/logos/zamalek.webp','rb').read()).decode()
LASTM=db.execute("select max(match_date) from matches where tournament_id=? and status='finished'",(TID,)).fetchone()[0]
PAGEURL=ABS+'t-gz-zamalek-u16-boys-a.html'
name=db.execute('select name_ar from teams where id=?',(TEAM,)).fetchone()[0]
age,gen=('ناشئين تحت 16 سنة','ناشئين')
basics=[('اسم الفريق',E(name)),('النادي','<a href="%s%s.html">%s</a>'%(ABS,CLUB,'الزمالك')),('المنطقة','منطقة الجيزة'),('الفئة العمرية','تحت 16 سنة'),('النوع','ناشئين (أولاد)'),('الموسم','2026/2027'),('البطولة','مباريات منطقة الجيزة ناشئين تحت 16 سنة')]
bt=tp.table(['البيانات الأساسية',''],['<tr><td style="%s;font-weight:700;width:38%%">%s</td><td style="%s">%s</td></tr>'%(CS,k,CS,v) for k,v in basics])
ms=db.execute("select m.id,m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,ta.name_ar,tb.name_ar,v.name_ar,s.name_ar,m.team_a_id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?) order by m.match_date,m.id",(TID,TEAM,TEAM)).fetchall()
past=[];up=[];W=L=0
for mid,d,tm,st,wo,sa,sb,na,nb,v,stg,ta in ms:
    ven=E(v or 'يُعلن لاحقاً')
    if st=='finished':
        mine,theirs=(sa,sb) if ta==TEAM else (sb,sa); win=mine>theirs; W+=win; L+=(not win)
        wn=na if sa>sb else nb
        lab='فوز بالانسحاب' if wo and win else ('انسحاب' if wo else '')
        sc='<span style="font-size:16px"><b style="color:%s">%d</b> - <b style="color:%s">%d</b></span>'%('#E8590C' if sa>sb else '#555',sa,'#E8590C' if sb>sa else '#555',sb)
        badge='<span style="display:inline-block;background:%s;color:#fff;border-radius:10px;padding:1px 8px;font-weight:800;font-size:12px">%s</span>'%('#2E8B57' if win else '#B03A2E','فوز (+2)' if win else 'خسارة (+1)')
        if lab: badge+='<br><small>%s</small>'%lab
        link=('<td style="%s"><a href="%s">تفاصيل</a></td>'%(CS,MATCHPAGE[mid])) if mid in MATCHPAGE else ''
        past.append('<tr><td style="%s">%s<br><small>%s</small></td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td>%s</tr>'%(CS,dfull(d),E(stg),CS,tl(na,sa>sb),CS,sc,CS,tl(nb,sb>sa),CS,badge,CS,ven,link))
    else:
        up.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td></tr>'%(CS,dfull(d),CS,tl(na),CS,tl(nb),CS,'مؤجلة' if st=='postponed' else (tm or 'يُعلن لاحقاً'),CS,ven))
g=db.execute('select g.id,g.ordinal from group_teams gt join groups g on g.id=gt.group_id where gt.team_id=? and g.stage_id in (select id from stages where tournament_id=?)',(TEAM,TID)).fetchone()
srows=db.execute("select s.rank,tm.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join teams tm on tm.id=s.team_id where s.group_id=? order by s.rank",(g[0],)).fetchall()
me=[r for r in srows if r[1]==name][0]
sr=[]
for r in srows:
    stl=HL if r[1]==name else CS
    c=[str(r[0]),tl(r[1]),str(r[2]),str(r[3]),str(r[4]),str(r[5]),str(r[6]),('<span dir="ltr">%+d</span>'%r[7]) if r[7] else '0','<b>%d</b>'%r[8]]
    sr.append('<tr>'+''.join('<td style="%s">%s</td>'%(stl,x) for x in c)+'</tr>')
NOTE='<p style="background:#FFF4E8;border:1px dashed #E8590C;border-radius:8px;padding:8px 10px">هذا ترتيب <b>استرشادي</b> محسوب من نتائج المباريات المتاحة فقط، وليس جدولاً رسمياً. تم تجميع الفرق التي لعبت مع بعضها في الدور التمهيدي في مجموعات استرشادية، وهذا ليس التقسيم الرسمي للمجموعات. الفوز نقطتان والخسارة نقطة، والانسحاب صفر.</p>'
import urllib.parse as ulp
_d=dt.date.fromisoformat(LASTM)
LASTU='<p style="margin:4px 0"><small>آخر تحديث للبيانات: <b>29/11/2026</b> · آخر نتيجة مسجلة: %02d/%02d/%d</small></p>'%(_d.day,_d.month,_d.year)
SHARE=('<p style="margin:8px 0"><a href="https://wa.me/?text=%s" target="_blank" rel="noopener" style="display:inline-block;background:#25D366;color:#fff;border-radius:8px;padding:7px 14px;font-weight:700;text-decoration:none">مشاركة واتساب</a> '%ulp.quote(name+' - نتائج ومباريات '+age+'\n'+PAGEURL)
 +'<button type="button" onclick="if(navigator.share){navigator.share({title:document.title,url:\'%s\'})}else{navigator.clipboard&&navigator.clipboard.writeText(\'%s\');this.textContent=\'تم نسخ الرابط\'}" style="background:#1B2A41;color:#fff;border:0;border-radius:8px;padding:7px 14px;font-weight:700;font-family:inherit;cursor:pointer">مشاركة / نسخ الرابط</button></p>'%(PAGEURL,PAGEURL))
body=('<div dir="rtl" style="text-align:right"><h1 class="pt">%s</h1><p><small>منطقة الجيزة · %s · موسم 2026/2027</small></p>'%(E(name),age)
 +'<div class="tw">'+bt.split('<div class="tw">',1)[1] if False else '<div dir="rtl" style="text-align:right"><div style="display:flex;align-items:center;gap:10px"><img src="%s" alt="شعار نادي الزمالك" width="56" height="56" style="object-fit:contain"><h1 class="pt" style="margin:0">%s</h1></div><p><small>منطقة الجيزة · %s · موسم 2026/2027</small></p>'%(LOGO,E(name),age)+SHARE+LASTU+bt
 +'<h2>الترتيب الاسترشادي للفرق وفق نتائج المباريات المتاحة</h2><p>المركز <b>%d</b> من %d في مجموعة استرشادية %d: لعب %d، فوز %d، خسارة %d، له %d، عليه %d، النقاط <b>%d</b>.</p>'%(me[0],len(srows),g[1],me[2],me[3],me[4],me[5],me[6],me[8])
 +tp.table(['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'],sr)+NOTE
 +'<h2>النتائج السابقة (%d فوز، %d خسارة)</h2>'%(W,L)+tp.table(['التاريخ','الفريق الأول','النتيجة','الفريق الثاني','الحالة','الملعب']+(['المباراة'] if MATCHPAGE else []),past)
 +('<h2>المباريات القادمة</h2>'+tp.table(['التاريخ','الفريق الأول','الفريق الثاني','الوقت','الملعب'],up) if up else '<h2>المباريات القادمة</h2><p>لا توجد مباريات قادمة مسجلة حالياً.</p>')
 +'<p><small>الفئات تحت 18 سنة: بيانات على مستوى الفريق فقط.</small></p>'
 +'<p><a href="%sz-gz-u16-boys.html">← مباريات منطقة الجيزة ناشئين تحت 16 سنة</a></p><p><small>← <a href="%s%s.html">نادي الزمالك</a> · <a href="%sz-giza.html">منطقة الجيزة</a></small></p></div>'%(ABS,ABS,CLUB,ABS))
h=tp.TPL[:tp.i0]+body+tp.TPL[tp.i1:]
from urllib.parse import urljoin
h=re.sub(r'\b(href|src)="([^"]*)"',lambda x:x.group(0) if x.group(2).startswith(('http','#','mailto:','tel:','data:','javascript:','//')) or not x.group(2) else '%s="%s"'%(x.group(1),urljoin(tp.BASE,x.group(2))),h)
h=re.sub(r'<title>.*?</title>','<title>%s %s | نتائج ومباريات منطقة الجيزة (معاينة v2)</title>'%(E(name),age),h,count=1,flags=re.S)
h=re.sub(r'<link[^>]*rel="canonical"[^>]*>|<link[^>]*hreflang[^>]*>','',h); h=h.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
k=h.find('>',h.find('<body'))+1
h=h[:k]+'<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة قالب صفحة الفريق v2 (لم يُنشر)</div>'+h[k:]
open('/tmp/central/enh_out/team-v2-zamalek-u16-a.html','w',encoding='utf8').write(h); print('ok',W,L)
