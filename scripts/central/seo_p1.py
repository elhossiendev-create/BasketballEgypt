# SEO phase 1 post-processor. Run AFTER seo_m.py (and nav4). Usage: seo_p1.py ROOT. Idempotent. Never touches visible content.
import os,re,sys,json,html,hashlib,subprocess,datetime
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'; BASE='https://egybasketball.com/'
LM_FILE='/tmp/central/seo_lastmod.json'
def esc(x): return html.escape(x,quote=True)
def is_en(rel): return rel.startswith(('en/','alex-en/'))
SEC_AR={'club':('الأندية','p/clubs.html'),'t':('الفرق','p/teams.html'),'c':('البطولات','p/tournaments.html'),'competitions':('البطولات','p/tournaments.html'),'coach':('المدربين','p/coaches.html'),'matches':('المباريات','p/matches.html'),'z':('المراحل السنية والمناطق','p/regions.html')}
SEC_EN={'club':('Clubs','en/p/en-clubs.html'),'t':('Teams','en/p/en-teams.html'),'c':('Tournaments','en/p/en-competitions.html'),'competitions':('Tournaments','en/p/en-competitions.html'),'matches':('Matches','en/p/en-matches.html')}
def klass(rel):
    f=os.path.basename(rel)
    if rel.startswith(('alex/','alex-en/')): return 'alex'
    m=re.match(r'(club|t|c|z|matches|coach|competitions)[-_.]',f)
    if m: return m.group(1)
    m=re.match(r'en-(.*)',f)
    return 'other'
def desc(rel,name,en):
    k=klass(rel);n=name
    if en:
        T={'club':'%s: basketball club in Egypt. Teams, results and upcoming fixtures.','t':'%s: results, upcoming matches and standings for this team in Egyptian basketball, 2026/2027 season.','c':'%s: standings, results and upcoming fixtures in Egyptian basketball, 2026/2027 season.','z':'%s: fixtures, results and standings for youth basketball in the region, 2026/2027.','matches':'%s: Egyptian basketball match times, venues and latest results.','alex':'%s: results, standings and fixtures of Alexandria basketball tournaments, 2026/2027.'}
        d=T.get(k,'%s on Egy Basketball: results, standings, fixtures and news for Egyptian basketball.')%n
    else:
        T={'club':'%s: صفحة النادي في كرة السلة المصرية، فرقه ونتائج مبارياته وجدول المباريات القادمة.','t':'%s: نتائج ومباريات قادمة وترتيب الفريق في كرة السلة المصرية، موسم 2026/2027.','c':'%s: ترتيب الفرق ونتائج المباريات وجدول المباريات القادمة في كرة السلة المصرية، موسم 2026/2027.','z':'%s: مباريات ونتائج وترتيب المراحل السنية في كرة السلة بالمنطقة، موسم 2026/2027.','matches':'%s: مواعيد وملاعب مباريات كرة السلة المصرية وأحدث النتائج.','alex':'%s: نتائج وترتيب ومباريات بطولات الإسكندرية لكرة السلة، موسم 2026/2027.'}
        d=T.get(k,'%s على Egy Basketball: نتائج وترتيب ومباريات وأخبار كرة السلة المصرية.')%n
    return d
GEN=('نتائج وترتيب ومباريات كرة السلة في مصر"','basketball results, standings and fixtures in Egypt"')
LEG=[r"<link href='[^']*' rel='canonical'/>",r"<meta content='[^']*' property='og:(?:title|description|url|type)'/>",r"<meta content='[^']*' name='(?:description|twitter:title|twitter:description)'/>"]
def crumbs(rel,url,title,en):
    k=klass(rel);items=[(('Home' if en else 'الرئيسية'),BASE+('en/index.html' if en else ''))]
    sec=(SEC_EN if en else SEC_AR).get(k)
    if sec and os.path.exists(os.path.join(ROOT,sec[1])) and rel!=sec[1]: items.append((sec[0],BASE+sec[1]))
    if rel not in ('index.html','en/index.html'): items.append((title,url))
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}
def strip_blogger(s):
    s=re.sub(r'/\*!\*+\n\* Blogger Template Style\n\* Name: Contempo\n\*+\*/','/* Egy Basketball base style */',s)
    s=re.sub(r'\.blogger-logo,\.svg-icon-24\.blogger-logo\{[^}]*\}\n?','',s)
    s=re.sub(r'\.Attribution \.blogger img,\.Attribution \.blogger svg\{[^}]*\}\n?','',s)
    s=re.sub(r'\.Attribution \.blogger img\{[^}]*\}\n?','',s)
    s=re.sub(r'url\(https\\?:\\?/\\?/themes\.googleusercontent\.com[^)]*\)','none',s)
    return s
def fix_ld(s,en):
    img=BASE+'img/og-default-%s.jpg'%('en' if en else 'ar')
    def one(m):
        raw=m.group(1)
        try: j=json.loads(raw)
        except Exception: return m.group(0)
        def walk(o):
            if isinstance(o,dict):
                if o.get('@type')=='Organization' and o.get('name')=='Blogger': return {"@type":"Organization","name":"Egy Basketball","url":BASE}
                if o.get('@type')=='ImageObject' and 'googleusercontent' in str(o.get('url','')): return {"@type":"ImageObject","url":img,"width":1200,"height":630}
                return {k:walk(v) for k,v in o.items()}
            if isinstance(o,list): return [walk(x) for x in o]
            return o
        n=walk(j)
        return '<script type=\'application/ld+json\'>'+json.dumps(n,ensure_ascii=False,separators=(',',':'))+'</script>' if n!=j else m.group(0)
    return re.sub(r"<script type='application/ld\+json'>(.*?)</script>",one,s,flags=re.S)
lm=json.load(open(LM_FILE)) if os.path.exists(LM_FILE) else {}
seed={}
if not lm:
    try:
        out=subprocess.run(['git','-C',ROOT,'log','--name-only','--format=@%cs'],capture_output=True,text=True,timeout=100).stdout
        d=None
        for l in out.split('\n'):
            if l.startswith('@'): d=l[1:]
            elif l and l not in seed: seed[l]=d
    except Exception: pass
today=datetime.date.today().isoformat();stats={};indexable=set()
def bump(k): stats[k]=stats.get(k,0)+1
for dp,dn,fn in os.walk(ROOT):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f);rel=os.path.relpath(p,ROOT).replace(os.sep,'/')
        s=open(p,encoding='utf8').read();o=s;en=is_en(rel)
        if 'http-equiv="refresh"' in s[:600]:
            if 'name="robots"' not in s: s=s.replace('<title>','<meta name="robots" content="noindex,follow"><title>',1);bump('redirect_noindex')
            if s!=o: open(p,'w',encoding='utf8').write(s)
            continue
        s=s.replace("<meta content='blogger' name='generator'/>",'')
        if os.path.basename(rel).startswith('t-') and '<meta name="robots" content="noindex,nofollow">' in s: s=s.replace('<meta name="robots" content="noindex,nofollow">','');bump('t_noindex_removed')
        s=fix_ld(s,en);s=strip_blogger(s)
        he=s.find('</head>');head=s[:he];body=s[he:]
        url=BASE+('' if rel=='index.html' else rel)
        tm=re.search(r'<title>(.*?)</title>',head,re.S);title=html.unescape(tm.group(1)).strip() if tm else 'Egy Basketball'
        name=title.split(' | Egy Basketball')[0].strip() or title
        if tm and len(title)>65 and title.endswith(' | Egy Basketball') and ': ' not in title:
            head=head.replace(tm.group(0),'<title>%s</title>'%html.escape(name,quote=False),1);title=name;bump('title_trimmed')
        # keyword templates: fixed phrase + DB name (idempotent: base name = text before first ' | ' / ': ')
        if tm:
            base=html.unescape(re.search(r'<title>(.*?)</title>',head,re.S).group(1)).strip()
            k0=klass(rel);bn=(base[:-len(' | Egy Basketball')] if base.endswith(' | Egy Basketball') else base).strip();nt=None
            fn0=os.path.basename(rel)
            if k0=='t' and ':' not in bn and ' - ' not in bn or (k0=='t' and ' - ' in bn and ':' not in bn):
                nt=bn+(': results, fixtures and standings' if en else ': نتائج ومباريات وترتيب كرة السلة')
            elif k0=='club' and ':' not in bn:
                nt=bn+(': teams, results and fixtures' if en else ': فرق ونتائج ومباريات كرة السلة')
            elif re.match(r'(en-)?v-\d+\.html',fn0):
                vn=bn.split(':')[0].strip()
                vn=re.sub(r'^ملعب ','',vn);vn=re.sub(r' لكرة السلة$| basketball venue$','',vn)
                nt=('%s basketball venue: location and matches'%vn) if en else ('ملعب %s لكرة السلة: الموقع والمباريات'%vn)
            elif fn0 in ('referees.html',): nt='حكام كرة السلة المصرية'
            if nt and len(nt)<=75 and bn!=nt:
                head=re.sub(r'<title>.*?</title>','<title>%s | Egy Basketball</title>'%html.escape(nt,quote=False),head,count=1,flags=re.S);bump('kw_title')
                title=nt+' | Egy Basketball';name=nt
        has_seo='data-seo="1"' in head
        if not has_seo:
            if len(re.findall(r"rel=['\"]canonical['\"]|canonical[^>]*href",head))>1: head=re.sub(r"<link href='[^']*' rel='canonical'/>",'',head);bump('legacy_canonical_dropped')
            for prop in ('og:title','og:description','og:url','og:type'):
                if len(re.findall(prop,head))>1: head=re.sub(r"<meta content='[^']*' property='%s'/>"%prop,'',head);bump('legacy_og_dropped')
        if has_seo:
            for pat in LEG: head,c=re.subn(pat,'',head); 
            # description: only replace the generic one
            dm=re.search(r'<meta data-seo="1" name="description" content="([^"]*)">',head)
            if dm and any(g in dm.group(0) for g in GEN):
                nd=desc(rel,name,en)
                if len(nd)>158: nd=nd[:155].rsplit(' ',1)[0]+'...'
                head=head.replace(dm.group(0),'<meta data-seo="1" name="description" content="%s">'%esc(nd),1);bump('desc_new')
            dm=re.search(r'<meta data-seo="1" name="description" content="([^"]*)">',head)
            dtext=html.unescape(dm.group(1)) if dm else ''
            extra=''
            if 'og:description' not in head and dm: extra+='<meta data-seo="1" property="og:description" content="%s">'%esc(dtext)
            if 'twitter:title' not in head: extra+='<meta data-seo="1" name="twitter:title" content="%s">'%esc(title)
            if 'twitter:description' not in head and dm: extra+='<meta data-seo="1" name="twitter:description" content="%s">'%esc(dtext)
            head=re.sub(r'<meta data-seo="1" property="og:title" content="[^"]*">','<meta data-seo="1" property="og:title" content="%s">'%esc(title),head)
            head=head.replace('</meta>','')
            if extra and extra not in head: head=head.rstrip()+extra
        if en: head=head.replace('og-default-ar.jpg','og-default-en.jpg')
        if 'BreadcrumbList' not in s:
            bc=crumbs(rel,url,name,en)
            head=head.rstrip()+"<script type='application/ld+json'>"+json.dumps(bc,ensure_ascii=False,separators=(',',':'))+"</script>";bump('breadcrumb')
        s=head+body
        if 'noindex' not in head and 'data-seo="1" rel="canonical"' in head: indexable.add(rel)
        if s!=o: open(p,'w',encoding='utf8').write(s)
        # lastmod by content hash (body without nav/style/head)
        mm=re.search(r'<main.*?</main>',s,re.S);core=re.sub(r"<style.*?</style>|<script.*?</script>",'',(mm.group(0) if mm else s),flags=re.S)
        h=hashlib.sha1(core.encode()).hexdigest()[:12]
        prev=lm.get(rel)
        if not prev: lm[rel]={'h':h,'d':seed.get(rel,today)}
        elif prev['h']!=h: lm[rel]={'h':h,'d':today}
# sitemap lastmod
sp=os.path.join(ROOT,'sitemap.xml')
if os.path.exists(sp):
    sm=open(sp,encoding='utf8').read()
    def sub(m):
        u=m.group(1);rel=u[len(BASE):] or 'index.html'
        return '<url><loc>%s</loc><lastmod>%s</lastmod></url>'%(u,lm.get(rel,{}).get('d',m.group(2)))
    sm=re.sub(r'<url><loc>([^<]*)</loc><lastmod>([^<]*)</lastmod></url>',sub,sm)
    have=set(re.findall(r'<loc>([^<]*)</loc>',sm));add=''
    for rel in sorted(indexable):
        u=BASE+('' if rel=='index.html' else rel)
        if u not in have and 'matches-u13-' not in rel: add+='<url><loc>%s</loc><lastmod>%s</lastmod></url>\n'%(u,lm.get(rel,{}).get('d',today));bump('sitemap_added')
    sm=sm.replace('</urlset>',add+'</urlset>')
    open(sp,'w',encoding='utf8').write(sm)
json.dump(lm,open(LM_FILE,'w'),ensure_ascii=False)
print(stats)
