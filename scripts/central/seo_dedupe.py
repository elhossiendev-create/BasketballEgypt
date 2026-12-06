# Makes duplicate <title> (and og/twitter title) unique by adding the governorate / region, or the page's own H1 when two different entities share a name. Idempotent. Run after seo_p1 in daily.sh. Never merges pages.
import re,os,sys,html,sqlite3,collections
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
VP={i:(g,a) for i,g,a in c.execute("select id,gov,area from venue_places")}
urls=re.findall(r'<loc>([^<]+)</loc>',open(ROOT+'/sitemap.xml',encoding='utf8').read())
T=collections.defaultdict(list)
for u in urls:
    rel=u.replace('https://egybasketball.com/','') or 'index.html'
    f=os.path.join(ROOT,rel)
    if not os.path.exists(f) or rel.startswith(('alex/','alex-en/')) or rel in('index.html','en/index.html'): continue
    s=open(f,encoding='utf8').read(); m=re.search(r'<title>([^<]*)</title>',s)
    if m: T[html.unescape(m.group(1)).strip()].append(rel)
def region(s):
    m=re.search(r'(?:المنطقة|Region)[^<]{0,12}</td><td[^>]*>(?:<a[^>]*>)?([^<]+)',s) or re.search(r'(?:المنطقة|Region):\s*(?:<a[^>]*>)?([^<]+)',s)
    return html.unescape(m.group(1)).strip() if m else ''
n=0
for t,rels in T.items():
    if len(rels)<2: continue
    sfx={}
    for rel in rels:
        s=open(os.path.join(ROOT,rel),encoding='utf8').read(); b=os.path.basename(rel); d=''
        mv=re.match(r'(?:en-)?v-(\d+)\.html',b)
        if mv and int(mv.group(1)) in VP: g,a=VP[int(mv.group(1))]; d=' - '.join(x for x in (a,g) if x)
        elif b.startswith('t-') or '-t-' in b: d=region(s)
        sfx[rel]=d
    if len(set(sfx.values()))<len(rels) or '' in sfx.values():   # not enough to tell them apart: use each page's own H1
        for rel in rels:
            s=open(os.path.join(ROOT,rel),encoding='utf8').read(); h=re.search(r'<h1[^>]*>([^<]+)',s)
            if h and not sfx.get(rel): sfx[rel]=html.unescape(h.group(1)).strip()
    if len(set(sfx.values()))<len(rels) or '' in sfx.values(): print('ALERT cannot disambiguate',t[:50],rels,file=sys.stderr); continue
    for rel in rels:
        f=os.path.join(ROOT,rel); s=open(f,encoding='utf8').read()
        base=t[:-len(' | Egy Basketball')] if t.endswith(' | Egy Basketball') else t; tail=' | Egy Basketball' if t.endswith(' | Egy Basketball') else ''
        nt='%s (%s)%s'%(base,sfx[rel],tail); e=html.escape(nt,quote=False); ea=html.escape(nt,quote=True)
        s=s.replace('<title>%s</title>'%html.escape(t,quote=False),'<title>%s</title>'%e,1)
        s=re.sub(r'(property="og:title" content=")[^"]*',lambda m:m.group(1)+ea,s); s=re.sub(r'(name="twitter:title" content=")[^"]*',lambda m:m.group(1)+ea,s)
        s=re.sub(r"(<meta content=')[^']*(' property='og:title'/>)",lambda m:m.group(1)+ea+m.group(2),s)
        open(f,'w',encoding='utf8').write(s); n+=1
print('deduped titles',n)
