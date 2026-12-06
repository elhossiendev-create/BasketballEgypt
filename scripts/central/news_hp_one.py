# Add one DB news item as a card at the top of the AR homepage .news grid. Idempotent by slug.
# Usage: news_hp_one.py SLUG [ROOT]
import sys,re,sqlite3,html,datetime
slug=sys.argv[1]; R=sys.argv[2] if len(sys.argv)>2 else '/tmp/gm'
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
r=c.execute("select slug,title_ar,image,image_alt,published_on,source_note from news where slug=?",(slug,)).fetchone()
if not r: print('no row'); raise SystemExit(0)
slug,t,im,alt,pd,src=r
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
d=datetime.date.fromisoformat(pd)
extra=sys.argv[3] if len(sys.argv)>3 else ''
card=('<!--NWH-->' if False else '')+'<div class="nw" data-nwh="%s"><small>%s | %d %s %d</small><h3><a href="p/news-%s.html">%s</a></h3>%s</div>'%(
    slug,E(src or ''),d.day,MO[d.month],d.year,slug,E(t),extra)
p=R+'/index.html'; s=open(p,encoding='utf8').read()
if 'data-nwh="%s"'%slug in s:
    print('already'); raise SystemExit(0)
i=s.find('<div class="news">')
if i<0: print('anchor missing'); raise SystemExit(0)
i+=len('<div class="news">'); s=s[:i]+card+s[i:]
open(p,'w',encoding='utf8').write(s); print('home card added')
