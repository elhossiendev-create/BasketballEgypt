import glob,re
pat=re.compile(r'(body\{[^}]*?)word-break:break-word;')
n=0;c=0
for f in glob.glob('/tmp/gm/p/*.html')+glob.glob('/tmp/gm/*.html'):
    s=open(f,encoding='utf-8').read()
    s2,k=pat.subn(r'\1word-break:keep-all;',s)
    if k:
        open(f,'w',encoding='utf-8').write(s2); n+=1; c+=k
print('wordwrap-fixed pages=%d rules=%d'%(n,c))
