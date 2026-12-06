import os,re
n=0
for dp,_,fs in os.walk('/tmp/gm'):
    if '/.git' in dp: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        t=re.sub(r"<span class='soon'[^>]*>.*?</span></span>","",s,flags=re.S)
        t=re.sub(r"<span style='[^']*opacity:\.5'[^>]*aria-disabled='true'[^>]*>.*?</span></span>","",t,flags=re.S)
        if t!=s: open(p,'w',encoding='utf8').write(t); n+=1
print('rm fb soon',n)
