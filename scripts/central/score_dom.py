# Arabic result tables: put the score in DOM order (team A score first), rendered identically (rtl run).
import re,sys,glob,os
R=sys.argv[1]
p1=re.compile(r'<span dir="ltr" style="unicode-bidi:isolate">(\d+) - (\d+)</span>')
n=0
for f in glob.glob(R+'/p/*.html'):
    s=open(f,encoding='utf8').read()
    t=p1.sub(lambda m:'<span dir="rtl" style="unicode-bidi:isolate">%s - %s</span>'%(m.group(2),m.group(1)),s)
    if t!=s: open(f,'w',encoding='utf8').write(t);n+=1
print('score_dom files',n)
