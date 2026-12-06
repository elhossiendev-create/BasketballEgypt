# Turn the big featured murtabit-final box on the homepages into a normal .nw news card
# (same size as the other news cards, inside the 2-per-row grid). AR + EN. Idempotent (<!--NWF-->).
# Usage: news_feat.py ROOT
import sys,re
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
for f in ('index.html','en/index.html'):
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    if '<!--NWF-->' in s:
        print(f,'already'); continue
    k=s.find('id="murtabit-final"')
    if k<0: print(f,'no featured box'); continue
    i=s.rfind('<div',0,s.rfind('<div',0,k))
    d=0; j=i
    while True:
        a=s.find('<div',j); b=s.find('</div>',j)
        if a!=-1 and a<b: d+=1; j=a+4
        else: d-=1; j=b+6
        if d==0: break
    blk=s[i:j]
    small=re.search(r'<div style="color:#1B2A41[^"]*">(.*?)</div>',blk,re.S).group(1)
    title=re.search(r'<h2[^>]*>(.*?)</h2>',blk,re.S).group(1)
    firstp=re.search(r'<p[^>]*>(.*?)</p>',blk,re.S).group(1)
    links=re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>',blk,re.S)
    res=[x for x in links if 'results' in x[0]] or links[-1:]
    mat=[x for x in links if 'matches' in x[0]] or links[:1]
    card=('<div class="nw" id="murtabit-final"><!--NWF--><small>%s</small><h3><a href="%s">%s</a></h3>'
          '<p>%s <a href="%s" style="color:#E8590C!important;font-weight:700;text-decoration:none">%s</a></p></div>'
          %(small,res[0][0],title,firstp,mat[0][0],mat[0][1]))
    # the block sits right after the .news grid close: fold the card into the grid
    if s[i-6:i]=='</div>':
        s=s[:i-6]+card+'</div>'+s[j:]
    else:
        s=s[:i]+card+s[j:]
    open(p,'w',encoding='utf8').write(s)
    print(f,'featured box -> news card')
