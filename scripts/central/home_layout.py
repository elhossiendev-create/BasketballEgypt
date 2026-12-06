# Homepage desktop layout: honor row (.mo) fills its row with the visible cards (no dead column
# when a card is hidden), and an odd last news card spans the full row. AR + EN homepages.
# Idempotent. Usage: home_layout.py ROOT
import sys,re
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SUBS=[
 ('.hm .mo{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}',
  '.hm .mo{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}'),
]
# data-hl v1 (odd last news card spans full row) removed: he wants ALL news boxes the same size.
STRIP=re.compile(r'<style data-hl="1">.*?</style>',re.S)
for f in ('index.html','en/index.html'):
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    n=0
    for a,b in SUBS:
        if a in s: s=s.replace(a,b); n+=1
    if 'data-hl="1"' in s:
        s2=STRIP.sub('',s); n+= (s2!=s); s=s2
    open(p,'w',encoding='utf8').write(s)
    print(f,'home-layout subs',n)
