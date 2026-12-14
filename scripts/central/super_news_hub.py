# Hub page p/super-ahly-zamalek-news.html: every news item about the Egyptian Super Cup, Al Ahly or Zamalek.
# Built from the final p/news.html (so cards keep their share buttons). Run AFTER news.html is final. Idempotent. Usage: super_news_hub.py ROOT
import re,sqlite3,sys,html
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
SLUG='super-ahly-zamalek-news.html'; TITLE='أخبار السوبر والأهلي والزمالك'
db=sqlite3.connect('/tmp/central/multi_v3.db')
def ok(t,s,k,l):
    x=' '.join([t or '',s or '',k or '']).replace('البنك الأهلي','').replace('الأهلي المصري للتأمين','')
    if (l or '')=='كأس السوبر': return True
    return bool(re.search(r'الأهلي|الزمالك|كأس السوبر|السوبر المصري',x))
slugs=[r[0] for r in db.execute("select slug,title_ar,summary_ar,keywords,label from news where status='published'") if False]
slugs=set(r[0] for r in db.execute("select slug,title_ar,summary_ar,keywords,label from news where status='published' and slug not like 'preview-%'").fetchall() if ok(r[1],r[2],r[3],r[4]))
src=open(R+'/p/news.html',encoding='utf8').read()
a=src.index('<ul class="nl">'); b=src.index('</ul>',a)+5
items=re.split(r'(?=<li><a href="news-)',src[a+len('<ul class="nl">'):b-5])
SUP=set(r[0] for r in db.execute("select slug,title_ar,label from news where status='published'").fetchall() if (r[2] or '')=='كأس السوبر' or re.search(r'كأس السوبر|السوبر المصري',r[1] or ''))
keep=[];first=[]
for it in items:
    m=re.match(r'<li><a href="news-([^"]+)\.html"',it)
    if m and m.group(1) in slugs: (first if m.group(1) in SUP else keep).append(it)
keep=first+keep  # Super Cup news first, then Ahly/Zamalek news (user 2026-12-04)
out=src[:a]+'<ul class="nl">'+''.join(keep)+'</ul>'+src[b:]
out=out.replace('<title>الأخبار | Egy Basketball','<title>%s | Egy Basketball'%TITLE,1)
out=out.replace("<h1 class='post-title entry-title'>الأخبار","<h1 class='post-title entry-title'>%s"%TITLE,1)
out=out.replace('content="أخبار كرة السلة المصرية على Egy Basketball."','content="كل أخبار كأس السوبر المصري والأهلي والزمالك في كرة السلة على Egy Basketball."')
out=out.replace('https://egybasketball.com/p/news.html','https://egybasketball.com/p/'+SLUG)
open(R+'/p/'+SLUG,'w',encoding='utf8').write(out)
print('super hub items',len(keep))
# sitemap
sm=open(R+'/sitemap-pages.xml',encoding='utf8').read()
if SLUG not in sm:
    open(R+'/sitemap-pages.xml','w',encoding='utf8').write(sm.replace('</urlset>','<url><loc>https://egybasketball.com/p/%s</loc></url>\n</urlset>'%SLUG))
# homepage links
ix=open(R+'/index.html',encoding='utf8').read(); o=ix
L='<a class="go" href="p/%s">%s</a>'%(SLUG,TITLE)
if SLUG not in ix:
    ix=ix.replace('<a class="go" href="p/super-men.html">تفاصيل المباراة</a>','<a class="go" href="p/super-men.html">تفاصيل المباراة</a>'+L,1)
    ix=ix.replace('<div class="tl2"><a class="tn" href="p/super-men.html">السوبر المصري رجال</a></div>','<div class="tl2"><a class="tn" href="p/super-men.html">السوبر المصري رجال</a><span><a href="p/%s">الأخبار</a></span></div>'%SLUG,1)
    open(R+'/index.html','w',encoding='utf8').write(ix); print('home linked',ix!=o)
