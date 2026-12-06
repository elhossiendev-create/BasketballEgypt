# Remove existing social footer blocks/styles so they can be regenerated. Usage: social_clean.py ROOT
import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
n=0
for dp,dn,fn in os.walk(R):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if "data-soc" not in s: continue
        t=re.sub(r"<style data-soc='1'>.*?</style>","",s,flags=re.S)
        t=re.sub(r"<div class='soc'[^>]*>.*?</div>","",t,flags=re.S)
        t=re.sub(r"(?<!<)/div>","",t)
        if t!=s:
            open(p,'w',encoding='utf8').write(t); n+=1
print('cleaned',n)
