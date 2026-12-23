# RULE (user, 4 Dec 2026): newest published news must show on the AR homepage in the same run, automatically.
# Marked block <!--NWL-->...<!--/NWL--> prepended inside the first .news grid. Idempotent. Usage: home_latest_news.py ROOT
# Picks latest published DB news (not preview-/leader-/match- auto series), dated <= today (Cairo), newest first, max N.
import sys,re,sqlite3,html,datetime
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
N=6
PINNED=('match-4466',)  # user asked to feature this auto result news on the homepage (4 Dec 2026)
E=html.escape
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
today=(datetime.datetime.utcnow()+datetime.timedelta(hours=2)).date().isoformat()
c=sqlite3.connect('/tmp/central/multi_v3.db')
rows=c.execute("select slug,title_ar,summary_ar,published_on,image from news where status='published' and slug not like 'preview-%' and slug not like 'leader-%' and slug not like 'match-%' and published_on<=? order by published_on desc, rowid desc limit ?",(today,N)).fetchall()
for _s in PINNED:
    if _s not in [r[0] for r in rows]:
        rows+=c.execute("select slug,title_ar,summary_ar,published_on,image from news where status='published' and slug=?",(_s,)).fetchall()
boxes=''
for slug,t,sm,pd,im in rows:
    d=datetime.date.fromisoformat(pd)
    th=('<a href="p/news-%s.html"><img src="%s" alt="%s" loading="lazy" style="width:100%%;border-radius:10px;margin:0 0 8px"></a>'
        % (slug, E(im if str(im).startswith(('../','img/')) else 'img/'+str(im)), E(t))) if im else ''
    boxes+='<div class="nw">%s<small>%d %s %d</small><h3><a href="p/news-%s.html">%s</a></h3><p>%s</p></div>'%(th,d.day,MO[d.month],d.year,slug,E(t),E((sm or '')[:160]))
blk='<!--NWL-->'+boxes+'<!--/NWL-->'
p=R+'/index.html'; s=open(p,encoding='utf8').read()
if '<!--NWL-->' in s and '<!--/NWL-->' in s:
    # owner 23 Dec 2026: the newest news must be the FIRST card in the news grid, not buried under an
    # older hand-built list, so the block is always moved to the very start of the first .news grid.
    s=re.sub(r'<!--NWL-->.*?<!--/NWL-->','',s,count=1,flags=re.S)
    a='<div class="news">'; i=s.find(a)
    if i>=0:
        i+=len(a); s=s[:i]+blk+s[i:]
    else:
        s=blk+s
elif '<!--NWL-->' in s:
    i=s.index('<!--NWL-->'); k=s.find('<!--NWD-->',i)
    if k<0: k=s.find('</div>',i)
    s=s[:i]+blk+s[k:]
else:
    a='<div class="news">'; i=s.find(a)
    if i<0: print('anchor missing'); raise SystemExit(0)
    i+=len(a); s=s[:i]+blk+s[i:]
open(p,'w',encoding='utf8').write(s)
print('home latest news',len(rows),rows[0][0] if rows else '')

# Latest published 16-days campaign article (AR + EN), second card after the newest news. Idempotent <!--NWD-->.
import glob,os
def _meta(f):
    h=open(f,encoding='utf8').read()
    t=re.search(r'<title>(.*?)(?: \| 16 .*?)?</title>',h,re.S)
    t=re.sub(r' \| (ملف 16|16 Days).*$','',re.search(r'<title>(.*?)</title>',h,re.S).group(1))
    d=re.search(r'<meta name="description" content="([^"]*)',h)
    return t,(d.group(1) if d else '')
def _inject(idx,files,href,label,small):
    fs=sorted(glob.glob(files))
    if not fs: return
    f=fs[-1]; n=re.search(r'day-(\d+)',f).group(1)
    t,d=_meta(f)
    card='<!--NWD--><div class="nw"><small>%s %d</small><h3><a href="%s%s">%s</a></h3><p>%s</p></div><!--/NWD-->'%(small,int(n),href,os.path.basename(f),t,d[:160])
    s=open(idx,encoding='utf8').read()
    s=re.sub(r'<!--NWD-->.*?<!--/NWD-->','',s,count=1,flags=re.S)
    if True:
        a='<div class="news">'; i=s.find(a)
        if i<0: return
        i+=len(a)
        if '<!--NWL-->' in s:
            k=s.find('<!--NWL-->')+len('<!--NWL-->'); i=k+s[k:].find('</div>')+6  # right after the newest news card
        s=s[:i]+card+s[i:]
    open(idx,'w',encoding='utf8').write(s); print(idx,'campaign card day',n)
_inject(R+'/index.html',R+'/p/16days-day-[0-9][0-9].html','p/','','حملة الـ16 يوم، اليوم')
_inject(R+'/en/index.html',R+'/en/p/en-16days-day-[0-9][0-9].html','p/','','16 Days campaign, day')
