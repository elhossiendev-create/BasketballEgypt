import re,glob,os,urllib.parse
pats=['p/player-*.html','en/p/en-player-*.html','p/record-*.html','en/p/en-record-*.html',
      'p/s-port-said-*.html','en/p/en-s-port-said-*.html']
probs=[];n=0
for p in pats:
    for f in sorted(glob.glob(p)):
        n+=1
        h=open(f,encoding='utf8').read(); ar=not f.startswith('en/')
        url='https://egybasketball.com/'+f
        def P(m): probs.append((f,m))
        title=re.search(r'<title>(.*?)</title>',h,re.S).group(1).strip()
        base=re.sub(r'\s*\|\s*Egy Basketball\s*$','',title)
        c=re.search(r'<link data-seo="1" rel="canonical" href="([^"]*)"',h)
        if not c or c.group(1)!=url: P('canonical')
        o=re.search(r'property="og:url" content="([^"]*)"',h)
        if not o or o.group(1)!=url: P('og:url')
        for lang in ('ar-EG','en','x-default'):
            m=re.search(r'hreflang="%s" href="([^"]*)"'%re.escape(lang),h)
            if not m or not m.group(1).startswith('https://egybasketball.com/'): P('hreflang '+lang)
            elif not os.path.exists(m.group(1).replace('https://egybasketball.com/','')): P('hreflang target missing '+lang)
        si=h.find('<div class="nsh"'); sj=h.find('</div>',si); row=h[si:sj] if si>0 else ''
        if si<0: P('nsh missing')
        for t in re.findall(r'text=([^&"]*)',row):
            if urllib.parse.unquote(t)!=base+' | Egy Basketball': P('share text')
        if 's-port-said' in h and 'port-said' not in f: P('leftover port said')
        for m in re.finditer(r'href="(club-[^"]*)"',h): P('relative club href')
        for m in re.finditer(r'href="https://egybasketball.com/p/(club-[^"]*)"',h):
            if not os.path.exists('p/'+m.group(1)): P('club target missing '+m.group(1))
        if 'application/ld+json' not in h: P('no jsonld')
print('checked',n,'problems',len(probs))
from collections import Counter
print(Counter(p[1] for p in probs).most_common(10))
for p in probs[:10]: print(p)
