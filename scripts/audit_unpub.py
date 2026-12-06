# -*- coding: utf-8 -*-
import re,glob,os,urllib.parse,json
pats=[('player','p/player-*.html'),('player-en','en/p/en-player-*.html'),
      ('record','p/record-*.html'),('record-en','en/p/en-record-*.html'),
      ('ps','p/s-port-said-*.html'),('ps-en','en/p/en-s-port-said-*.html')]
probs=[]; n=0
for kind,pat in pats:
    for f in sorted(glob.glob(pat)):
        n+=1
        h=open(f,encoding='utf8').read()
        ar = not f.startswith('en/')
        url='https://egybasketball.com/'+f
        def P(msg): probs.append((f,msg))
        title=re.search(r'<title>(.*?)</title>',h,re.S).group(1).strip()
        base=re.sub(r'\s*\|\s*Egy Basketball\s*$','',title)
        # canonical
        c=re.search(r'<link data-seo="1" rel="canonical" href="([^"]*)"',h)
        if not c or c.group(1)!=url: P('canonical=%s'%(c.group(1) if c else 'MISSING'))
        # og:url
        o=re.search(r'property="og:url" content="([^"]*)"',h)
        if not o or o.group(1)!=url: P('og:url=%s'%(o.group(1) if o else 'MISSING'))
        # hreflang
        for lang in ('ar-EG','en','x-default'):
            m=re.search(r'hreflang="%s" href="([^"]*)"'%re.escape(lang),h)
            if not m: P('hreflang %s missing'%lang)
            elif not m.group(1).startswith('https://egybasketball.com/'): P('hreflang %s not abs'%lang)
            else:
                t=m.group(1).replace('https://egybasketball.com/','')
                if not os.path.exists(t): P('hreflang %s target missing %s'%(lang,t))
        # h1
        h1=re.search(r"<h1[^>]*class='post-title entry-title'[^>]*>(.*?)</h1>",h,re.S)
        if not h1: P('h1 missing')
        elif re.sub(r'<[^>]+>','',h1.group(1)).strip()!=base: P('h1!=title')
        # share text
        si=h.find('<div class="nsh"'); sj=h.find('</div>',si)
        row=h[si:sj] if si>0 else ''
        if si<0: P('nsh missing')
        for t in re.findall(r'text=([^&"]*)',row):
            d=urllib.parse.unquote(t)
            if d!=base+' | Egy Basketball': P('share text: %s'%d[:60])
        # leftover port said / beheira
        if kind.startswith(('player','record')):
            if 's-port-said' in h: P('leftover s-port-said')
            if 'البحيرة' in h or 'Beheira' in h: P('leftover Beheira')
        # relative club link
        for m in re.finditer(r'href="(club-[^"]*)"',h): P('relative club href %s'%m.group(1))
        # broken club target
        for m in re.finditer(r'href="https://egybasketball.com/p/(club-[^"]*)"',h):
            if not os.path.exists('p/'+m.group(1)): P('club target missing %s'%m.group(1))
        # mx.js
        if 'mx.js' in h: P('mx.js present')
        # jsonld
        if 'application/ld+json' not in h: P('no jsonld')
print('checked',n,'problems',len(probs))
from collections import Counter
print(Counter(p[1].split(':')[0].split(' ')[0] for p in probs).most_common(12))
for p in probs[:25]: print(p[0],'|',p[1])
