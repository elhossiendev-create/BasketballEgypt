# Homepage news boxes: two per row, smaller cards, AR + EN homepages. Idempotent CSS patch. Usage: news_grid.py ROOT
import sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SUBS=[
 ('.news{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:16px}',
  '.news{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px}'),
 ('.news{grid-template-columns:1fr}',
  '.news{grid-template-columns:1fr 1fr}'),
 ('.nw{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #1B2A41;border-radius:14px;padding:12px 14px}',
  '.nw{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #1B2A41;border-radius:12px;padding:8px 10px}'),
 ('.ni{height:110px;margin:-12px -14px 10px',
  '.ni{height:70px;margin:-8px -10px 8px'),
 ('.ni{height:90px}',
  '.ni{height:56px}'),
]
import sys as _s;_s.path.insert(0,'/tmp/central')
import news_links as _nl
OLD='<style data-ng="1">.nw h3{font-size:15px;margin:4px 0;line-height:1.5}.nw p{font-size:13px;margin:4px 0}.nw small{font-size:12px}</style>'
ADD=_nl.STRETCH
for f in ('index.html','en/index.html'):
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    n=0
    for a,b in SUBS:
        if a in s: s=s.replace(a,b); n+=1
    import re as _re
    if _re.search(r'<style data-ng="\d">',s):
        s2=_re.sub(r'<style data-ng="\d">.*?</style>',lambda m:ADD,s,count=1,flags=_re.S)
        if s2!=s: s=s2; n+=1
    elif '</head>' in s:
        s=s.replace('</head>',ADD+'</head>',1); n+=1
    open(p,'w',encoding='utf8').write(s)
    print(f,'news-grid subs',n)
