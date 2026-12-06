# -*- coding: utf-8 -*-
"""Dakahlia & Damietta region hub (z-dakahlia.html): built from the central DB on every daily run. Clones the z-kfs shell. Run: gen_dakahlia.py ROOT"""
import sqlite3,sys,re,html,datetime,importlib.util
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MC=ld('match_card'); MC.load_coaches(); MC.load_stages()
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'; E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db')
rid,rn=db.execute("select id,name_ar from regions where name_ar='الدقهلية ودمياط'").fetchone()
NAME='منطقة الدقهلية ودمياط لكرة السلة'
T=db.execute("select t.id,a.code,a.name_ar,t.name_ar from tournaments t join age_groups a on a.id=t.age_group_id where t.region_id=? and t.season_id=1 and t.status='active' order by a.max_age,a.gender desc",(rid,)).fetchall()
fn=lambda code:'z-dk-%s.html'%code
today=datetime.date.today().isoformat()
body='<div dir="rtl" style="text-align:right"><h2 class="pt">%s</h2>'%E(NAME)
body+='<p>صفحة منطقة الدقهلية ودمياط في كرة السلة: المسابقات والمباريات القادمة والأندية والملاعب وأجندة المهرجانات، موسم 2026/2027. تتحدث الصفحة تلقائياً من قاعدة بيانات الموقع.</p>'
body+='<h3>المسابقات</h3><p>'+''.join('<a class="chip" href="%s">%s</a>'%(fn(c),E(n)) for _,c,n,_ in T)+'</p>'
body+='<p style="font-size:13px;color:#555">مباريات الفئات تحت 13 سنة وأصغر تُنشر مواعيد فقط، بدون نتائج أو ترتيب.</p>'
rows=db.execute("""select m.id,m.tournament_id,m.stage_id,m.match_date,m.match_time,ta.name_ar,tb.name_ar,v.name_ar,m.status from matches m join tournaments t on t.id=m.tournament_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where t.region_id=? and m.status='scheduled' and m.match_date>=? and ta.name_ar is not null and tb.name_ar is not null order by m.match_date,m.match_time,m.id limit 12""",(rid,today)).fetchall()
body+='<h3>المباريات القادمة</h3>'+MC.CSS
if rows:
    for mid,tid,sid,d,tm,a,b,v,st in rows:
        body+=MC.card(MC.label_for(tid,sid),d,tm,a,None,b,None,v or None,None,False,pref='',href=None,score=None,mid=None,tids=None)
else: body+='<p>لا توجد مباريات قادمة مجدولة حالياً.</p>'
cl=db.execute("select distinct c.name_ar from clubs c join teams t on t.club_id=c.id join tournament_teams tt on tt.team_id=t.id join tournaments tr on tr.id=tt.tournament_id where tr.region_id=? order by 1",(rid,)).fetchall()
body+='<h3>الأندية المشاركة</h3><ul>'+''.join('<li>%s</li>'%E(x[0]) for x in cl)+'</ul>'
vn=db.execute("select name_ar from venues where region_id=? order by name_ar",(rid,)).fetchall()
body+='<h3>الملاعب</h3><ul>'+''.join('<li>%s</li>'%E(x[0]) for x in vn)+'</ul>'
FEST=[('2026-10-23','الجمعة','جزيرة الورد','2015','2016'),('2026-10-30','الجمعة','نادي المنصورة','2015','2017 إلى 2020'),('2026-11-13','الجمعة','جزيرة الورد','2015','2016'),('2026-11-20','الجمعة','ستاد المنصورة','2015','2017 إلى 2020'),('2026-11-27','الجمعة','نادي الحوار','2015','2016'),('2026-12-04','الجمعة','جزيرة الورد','2015','2017 إلى 2020'),('2026-12-11','الجمعة','ستاد المنصورة','2015','2016'),('2026-12-18','الجمعة','نادي الحوار','2015','2017 إلى 2020'),('2026-12-25','الجمعة','جزيرة الورد','2015','2016')]
body+='<h3>أجندة مهرجانات الميني باسكت 2026/2027</h3><div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'+''.join('<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>'%h for h in ['التاريخ','اليوم','الملعب','المواليد'])+'</tr></thead><tbody>'
for d,dy,v,y1,y2 in FEST:
    dd=datetime.date.fromisoformat(d); body+='<tr>'+''.join('<td style="border:1px solid #bbb;padding:4px">%s</td>'%x for x in ['%d %s %d'%(dd.day,MC.MO[dd.month],dd.year),dy,E(v),'%s و%s'%(y1,y2)])+'</tr>'
body+='</tbody></table></div><p style="font-size:13px;color:#555">الأجندة وفق جدول لجنة الميني باسكت بالدقهلية. تُضاف أجندة 3×3 عند تأكيد تفاصيلها.</p>'
WK=[('السبت','راحة'),('الأحد','بنات تحت 18'),('الاثنين','بنات تحت 20 وبنين تحت 18'),('الثلاثاء','بنين تحت 20'),('الأربعاء','بنين تحت 16'),('الخميس','بنات تحت 16'),('الجمعة','بنين تحت 14 وبنات تحت 14')]
body+='<h3>أيام مراحل بطولة المنطقة خلال الأسبوع</h3><div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr><th style="border:1px solid #bbb;padding:4px;background:#eee">اليوم</th><th style="border:1px solid #bbb;padding:4px;background:#eee">المرحلة السنية</th></tr></thead><tbody>'+''.join('<tr><td style="border:1px solid #bbb;padding:4px">%s</td><td style="border:1px solid #bbb;padding:4px">%s</td></tr>'%(a,b) for a,b in WK)+'</tbody></table></div><p style="font-size:13px;color:#555">أجندة أيام اللعب للموسم 2026/2027 كما أعلنتها المنطقة.</p>'
body+='<p><a href="regions.html">← كل مناطق كرة السلة</a></p></div>'
s=open(R+'p/z-kfs.html',encoding='utf8').read()
a=s.find('<div dir="rtl" style="text-align:right">'); e=s.rfind('</ol></div>')+len('</ol></div>')
out=s[:a]+body+s[e:]
head_end=a
out=out.replace('z-kfs.html','z-dakahlia.html').replace('منطقة كفرالشيخ لكرة السلة',NAME).replace('منطقة كفرالشيخ',NAME).replace('كفرالشيخ','الدقهلية ودمياط')
out=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E('منطقة الدقهلية ودمياط لكرة السلة: المسابقات والمباريات القادمة والأندية والملاعب وأجندة مهرجانات الميني باسكت، موسم 2026/2027.'),out,count=1)
out=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',out)
open(R+'p/z-dakahlia.html','w',encoding='utf8').write(out)
r=open(R+'p/regions.html',encoding='utf8').read()
r=re.sub(r'<!--DK-->.*?<!--/DK-->','',r,flags=re.S)
blk='<!--DK--><h2><a class="tl" href="z-dakahlia.html">%s</a></h2><p>%s</p><!--/DK-->'%(E(NAME),' | '.join('<a class="tl" href="%s">%s</a>'%(fn(c),E(n)) for _,c,n,_ in T))
k=r.find('<!--/KFS-->'); assert k>0
r=r[:k+len('<!--/KFS-->')]+blk+r[k+len('<!--/KFS-->'):]
open(R+'p/regions.html','w',encoding='utf8').write(r)
print('dakahlia hub ok',len(rows),'upcoming')
