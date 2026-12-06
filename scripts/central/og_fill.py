# Fill missing OG/Twitter meta on pages that lack them (older club/team pages), using the page <title>. Idempotent. Usage: og_fill.py ROOT
import os,re,sys,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
n=0
for fn in os.listdir(ROOT+'/p'):
    if not fn.endswith('.html'): continue
    p=ROOT+'/p/'+fn; s=open(p,encoding='utf8').read()
    if 'og:title' in s: continue
    m=re.search(r'<title>(.*?)</title>',s,re.S)
    if not m: continue
    t=html.escape(m.group(1).strip(),quote=True)
    u='https://egybasketball.com/p/'+fn
    block=('<meta data-seo="1" property="og:title" content="%s">'
           '<meta data-seo="1" property="og:type" content="website">'
           '<meta data-seo="1" property="og:url" content="%s">'
           '<meta data-seo="1" property="og:locale" content="ar_EG">'
           '<meta data-seo="1" property="og:description" content="%s">'
           '<meta data-seo="1" property="og:image" content="https://egybasketball.com/img/og-default-ar.jpg">'
           '<meta data-seo="1" name="twitter:card" content="summary_large_image">'
           '<meta data-seo="1" name="twitter:title" content="%s">')%(t,u,t,t)
    s=s.replace('</head>',block+'</head>',1)
    open(p,'w',encoding='utf8').write(s); n+=1
print('og_fill:',n)
