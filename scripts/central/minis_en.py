# -*- coding: utf-8 -*-
"""English "Minis Matches" page per zone (U10-U13): reuses matches_en.py's own builder, restricted to one zone's under-13 data. Usage: minis_en.py ROOT"""
import sys,re,os,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
Z={2:('cairo','Cairo'),4:('giza','Giza'),14:('dakahlia','Dakahlia and Damietta')}
base=open('/tmp/central/matches_en.py',encoding='utf-8').read()
for rid,(slug,zn) in Z.items():
    src=base
    a="where m.match_date between ? and ? and (m.status in"
    assert a in src
    src=src.replace(a,"where t.region_id=%d and ag.max_age<=13 and m.match_date between ? and ? and (m.status in"%rid,1)
    src=src.replace("((TODAY-datetime.timedelta(days=PAST)).isoformat(),end.isoformat(),TODAY.isoformat())","('2000-01-01','2100-01-01',TODAY.isoformat())",1)

    # (a) list every day that has matches, like the Arabic minis page
    src=src.replace("EN.venue(vn) if vn else None","(EN.venue(vn) or vn) if vn else None",1)
    src=src.replace("live,at,mu=vmu,pa=pa,pb=pb)","live,at,mu=(vmu or ('https://www.google.com/maps/search/?api=1&query='+_up.quote((v or '')+', Egypt') if v else None)),pa=pa,pb=pb)",1)
    src="import urllib.parse as _up\n"+src
    src=src.replace("for k in range(-PAST,DAYS):","for k in (sorted({(datetime.date.fromisoformat(x)-TODAY).days for x in M}) if M else range(0,1)):",1)
    # (b) carry the venue map url into the row so every card gets its map link, and keep the team links aligned
    src=src.replace("sc,mid,at,TL.get(ROOT,trn,ia),TL.get(ROOT,trn,ib)))","sc,mid,at,TL.get(ROOT,trn,ia),TL.get(ROOT,trn,ib),vmu))",1)
    src=src.replace("for tm,l,a,b,v,post,sc,mid,at,pa,pb in sorted(M[ds],key=lambda x:(x[0],x[1],x[2])): groups.setdefault(l,[]).append((tm,a,b,v,post,sc,mid,at,pa,pb))",
                    "for tm,l,a,b,v,post,sc,mid,at,pa,pb,vmu in sorted(M[ds],key=lambda x:(x[0],x[1],x[2])): groups.setdefault(l,[]).append((tm,a,b,v,post,sc,mid,at,pa,pb,vmu))",1)
    src=src.replace("for tm,a,b,v,post,sc,mid,at,pa,pb in items:","for tm,a,b,v,post,sc,mid,at,pa,pb,vmu in items:",1)
    src=src.replace("live,at,pa,pb)","live,at,mu=(vmu or ('https://www.google.com/maps/search/?api=1&query='+_up.quote((v or '')+', Egypt') if v else None)),pa=pa,pb=pb)",1)
    src=src.replace("TT='All basketball matches in Egypt: search and filter'","TT='%s Minis Matches'"%zn,1)
    src=src.replace("en-match-center.html","en-minis-%s.html"%slug)
    assert 'strip=[];panes=[]' in src and src.count("' on' if k==0")==2
    src=src.replace('strip=[];panes=[]','strip=[];panes=[];ON0=next((kk for kk in range(0,DAYS) if (TODAY+datetime.timedelta(days=kk)).isoformat() in M),0)',1).replace("' on' if k==0","' on' if k==ON0")
    sys.argv=['matches_en.py',ROOT]
    g={'__name__':'__main__'}
    exec(compile(src,'matches_en_minis','exec'),g)
    n=sum(len(v) for v in g['M'].values())
    p=ROOT+'/en/p/en-minis-%s.html'%slug
    s=open(p,encoding='utf-8').read()
    title='%s Minis Matches (U10 to U13)'%zn
    desc='Fixtures and venues for %s minis basketball (U10 to U13, boys and girls): matches day by day, a map link for every venue and share buttons. No results or standings for these ages.'%zn
    url='https://egybasketball.com/en/p/en-minis-%s.html'%slug
    ar='https://egybasketball.com/p/minis-%s.html'%slug
    s=re.sub(r'<meta[^>]*(?:property=.og:|name=.twitter:|name=.description)[^>]*>\s*','',s)
    s=re.sub(r"<link[^>]*rel=.(?:canonical|alternate).[^>]*>\s*",'',s)
    E=lambda x:html.escape(x,quote=True)
    meta=('<meta name="description" content="%s"><meta property="og:type" content="website"><meta property="og:locale" content="en_US"><meta property="og:site_name" content="Egy Basketball"><meta property="og:title" content="%s | Egy Basketball"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="https://egybasketball.com/img/og-default-en.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="https://egybasketball.com/img/og-default-en.jpg"><link rel="canonical" href="%s"><link rel="alternate" hreflang="ar-EG" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">')%(E(desc),E(title),E(desc),url,E(title),E(desc),url,ar,url,ar)
    s=s.replace('</head>',meta+'</head>',1)
    s=re.sub(r'<title>[^<]*</title>','<title>%s | Egy Basketball</title>'%title,s,count=1)
    s=re.sub(r"(<h1 class='post-title entry-title'>)[^<]*",lambda m:m.group(1)+title,s,count=1)
    import datetime as _dt
    _td=g['TODAY'];_first=next((( _td+_dt.timedelta(days=kk)).isoformat() for kk in range(0,40) if (_td+_dt.timedelta(days=kk)).isoformat() in g['M']),None)
    s=re.sub(r'<script data-mgo="1">.*?</script>','',s,flags=re.S)
    if _first: s=s.replace('</body>','<script data-mgo="1">window.addEventListener("load",function(){setTimeout(function(){var b=document.querySelector(\'.ms .dy[data-d="%s"]\');if(b)b.click()},50)})</script></body>'%_first,1)
    open(p,'w',encoding='utf-8').write(s)
    print('EN minis',p,n)
