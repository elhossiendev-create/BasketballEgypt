# -*- coding: utf-8 -*-
"""Results-table pages for competitions not (yet) in the DB. Data: /tmp/central/verified_results.json (verified published results only).
Shell: the page's own live file when it exists (keeps head/share row), else p/news.html. Only the body block is rewritten.
Usage: verified_results_pages.py ROOT"""
import re,sys,json,html,sqlite3,os
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
DB=os.environ.get('CENTRAL_DB','/tmp/central/multi_v3.db')
db=sqlite3.connect(DB)
VMAP={}
def _n(x):
    x=re.sub(r'^ملعب\s+','',(x or '').strip())
    return re.sub(r'\s+',' ',x)
# map from the real venue pages (title carries the venue name) - exact match only, never a guess
import glob
for f in glob.glob(R+'/p/v-*.html'):
    m=re.search(r'v-(\d+)\.html$',f)
    if not m: continue
    t=re.search(r'<title>(.*?)</title>',open(f,encoding='utf8').read(6000),re.S)
    if not t: continue
    nm=_n(re.split(r'[:|]',t.group(1))[0])
    nm=re.sub(r'\s+لكرة السلة$','',nm).strip()
    if nm: VMAP.setdefault(nm,int(m.group(1)))
DATA=os.environ.get('VERIFIED_RESULTS_JSON','/tmp/central/verified_results.json')
if not os.path.exists(DATA):
    alt=os.path.join(os.path.dirname(os.path.abspath(__file__)),'verified_results.json')
    if os.path.exists(alt): DATA=alt
src_news=open(R+'/p/news.html',encoding='utf8').read()
sm=open(R+'/sitemap-pages.xml',encoding='utf8').read() if os.path.exists(R+'/sitemap-pages.xml') else ''
add=''
def _find(vn):
    return VMAP.get(_n(vn))   # exact only
def vcell(vname):
    vn=(vname or '').strip(); vid=_find(vn)
    if vid and os.path.exists(R+'/p/v-%d.html'%vid):
        return '<a class="vl" href="v-%d.html" style="color:#E8590C!important;text-decoration:underline dotted">%s</a>'%(vid,E(vn))
    return E(vn)
for pg in json.load(open(DATA,encoding='utf8')):
    rows=''
    for r in pg['rows']:
        sc=('%s-%s'%(r['sa'],r['sb'])) if r['sa'] is not None else 'غير معلنة'
        extra=(' <small>(%s)</small>'%E(r['note'])) if r.get('note') else ''
        when=r['date']+((' '+r['time']) if r['time'] else '')
        # a result with no news piece behind it gets an empty cell, never a dead news-.html link
        ncell=('<a href="news-%s.html">الخبر</a>'%r['news']) if r.get('news') else ''
        rows+='<tr><td>%s</td><td>%s</td><td>%s ضد %s</td><td><b>\u200e%s\u200e</b>%s</td><td>%s</td><td>%s</td></tr>'%(E(when),E(r['stage']),E(r['a']),E(r['b']),sc,extra,vcell(r['venue']),ncell)
    zl={9:'gharbia',5:'beheira'}[pg['zone_id']]
    body=('<div class="nw"><style>.vr{width:100%;border-collapse:collapse;font-size:14px;background:#fff}.vr th{background:#1B2A41;color:#fff;padding:6px}.vr td{border-bottom:1px solid #f2d9bf;padding:6px;text-align:center}.vr b{color:#E8590C}</style><p>'+E(pg['stage_note'])+'</p><div style="overflow-x:auto"><table class="vr"><tr><th>الموعد</th><th>المرحلة</th><th>المباراة</th><th>النتيجة (الفريق الأول - الثاني)</th><th>الملعب</th><th></th></tr>'+rows+'</table></div><p><a href="z-'+zl+'.html">← صفحة المنطقة</a></p></div>')
    live=os.path.join(R,'p',pg['slug'])
    src=open(live,encoding='utf8').read() if os.path.exists(live) else src_news
    # replace only the body block: <div class="nw"> ... up to the share row or post-bottom
    m=re.search(r'<div class="nw">.*?(?=<div class="nsh1?">|</div><div class=\'post-bottom\'>)',src,re.S)
    if not m: print('SKIP (no body marker)',pg['slug']); continue
    out=src[:m.start()]+body+src[m.end():]
    title='%s | Egy Basketball'%pg['title']
    cur=re.search(r'<title>(.*?)</title>',out).group(1) if re.search(r'<title>(.*?)</title>',out) else ''
    keep = 'الأخبار' not in cur and cur.strip()   # keep an existing specific title, only fix generic ones
    if not keep:
        out=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),out,count=1,flags=re.S)
        out=re.sub(r"<h1 class='post-title entry-title'>[^<]*",'<h1 class=\'post-title entry-title\'>%s'%E(pg['title']),out,count=1)
        out=re.sub(r'property="og:title" content="[^"]*"','property="og:title" content="%s"'%E(title),out,count=1)
        out=re.sub(r'name="twitter:title" content="[^"]*"','name="twitter:title" content="%s"'%E(title),out,count=1)
        out=re.sub(r'data-t="[^"]*"','data-t="%s"'%E(title),out)
    open(live,'w',encoding='utf8').write(out)
    if sm and pg['slug'] not in sm: add+='<url><loc>https://egybasketball.com/p/%s</loc></url>\n'%pg['slug']
    print('verified page',pg['slug'],len(pg['rows']))
if add and sm: open(R+'/sitemap-pages.xml','w',encoding='utf8').write(sm.replace('</urlset>',add+'</urlset>'))
