# Homepage news boxes for DB news items flagged for the homepage. Idempotent marked block. Usage: news_hp.py ROOT
# Boxes live in a <!--NWX-->...<!--/NWX--> block prepended inside the .news grid on the AR homepage.
import sys,re,sqlite3,html,datetime
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
rows=c.execute("select slug,title_ar,image,image_alt,published_on,source_note from news where status='published' and slug='sekka-u16-super' order by published_on desc").fetchall()
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
boxes=''
for slug,t,im,alt,pd,src in rows:
    d=datetime.date.fromisoformat(pd)
    boxes+=('<div class="nw"><div class="ni" style="padding:0"><img src="img/%s" alt="%s" style="width:100%%;height:100%%;object-fit:cover;display:block"></div>'
      '<small>%s | %d %s %d</small><h3><a href="p/news-%s.html">%s</a></h3>'
      '<p><a href="p/t-el-sekka-el-hadid-el-sekka-el-hadid-u16-boys.html">السكة الحديد تحت 16</a> · <a href="p/coach-month-mohamed-ragab.html">كابتن محمد رجب</a></p></div>'
      )%(im,E(alt or t),E(src),d.day,MO[d.month],d.year,slug,E(t))
block='<!--NWX-->'+boxes+'<!--/NWX-->'
p=R+'/index.html'; s=open(p,encoding='utf8').read()
if '<!--NWX-->' in s:
    s=re.sub(r'<!--NWX-->.*<!--/NWX-->',lambda m:block,s,count=1,flags=re.S)
else:
    i=s.find('<div class="news">')
    if i<0: print('anchor missing'); raise SystemExit(0)
    i+=len('<div class="news">'); s=s[:i]+block+s[i:]
open(p,'w',encoding='utf8').write(s)
print('home news boxes',len(rows))
