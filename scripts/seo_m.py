import os,re,html,datetime
ROOT='/tmp/gm'; BASE='https://egybasketball.com/'
today=datetime.date.today().isoformat(); urls=[]
for dp,dn,fn in sorted(os.walk(ROOT)):
    for f in sorted(fn):
        if not f.endswith('.html') or f=='404.html': continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if 'http-equiv="refresh"' in s[:600]: continue
        if 'content="noindex' in s: continue  # noindexed pages (hidden duplicates) stay out of the sitemap
        if '<!--seo-custom-->' in s:
            if 'content="noindex' not in s and 'rel="canonical" href="%s"'%(BASE+os.path.relpath(p,ROOT).replace(os.sep,'/')) in s: urls.append(BASE+os.path.relpath(p,ROOT).replace(os.sep,'/'))
            elif 'content="noindex' not in s and os.path.relpath(p,ROOT).replace(os.sep,'/')=='index.html': urls.append(BASE)
            continue
        rel=os.path.relpath(p,ROOT).replace(os.sep,'/')
        url=BASE+('' if rel=='index.html' else rel)
        en=rel.startswith('en/') or rel.startswith('alex-en/')
        m=re.search(r'<title>(.*?)</title>',s,re.S); t=html.unescape(m.group(1)).strip() if m else 'Egy Basketball'
        s=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',s)
        if 'Egy Basketball' not in t and m:
            nt=t+' | Egy Basketball'; s=s.replace(m.group(0),'<title>%s</title>'%html.escape(nt,quote=False),1); t=nt
        d=(t.split(' | Egy Basketball')[0]+(' - basketball results, standings and fixtures in Egypt' if en else ' - نتائج وترتيب ومباريات كرة السلة في مصر'))
        tag=('<link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s"><meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:type" content="website"><meta data-seo="1" property="og:url" content="%s"><meta data-seo="1" property="og:locale" content="%s">'
             %(url,html.escape(d),html.escape(t),url,'en_US' if en else 'ar_EG'))
        if re.search(r'(^|/)(en-)?news-',rel) and rel!='p/news.html': tag=tag.replace('og:type" content="website"','og:type" content="article"')
        s=s.replace('</head>',tag+'</head>',1)
        open(p,'w',encoding='utf8').write(s); urls.append(url)
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n'%(u,today) for u in urls)+'</urlset>\n'
open(ROOT+'/sitemap.xml','w',encoding='utf8').write(sm)
open(ROOT+'/robots.txt','w').write('User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n'%BASE)
print(len(urls))
