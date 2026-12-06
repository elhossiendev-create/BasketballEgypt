import re,glob,os
R='/tmp/gm/'
s=open(R+'index.html',encoding='utf8').read()
a=s.rfind('<script',0,s.index("googletagmanager")); i=s.index("gtag('config'"); b=s.index('</script>',i)+9
BLK=s[a:b]
n=0
for f in glob.glob(R+'**/*.html',recursive=True):
    if '/.git/' in f or 'admin-registrations' in f: continue
    t=open(f,encoding='utf8',errors='surrogateescape').read()
    if 'G-L3YSJNDV5Y' in t or '</head>' not in t: continue
    t=t.replace('</head>',BLK+'</head>',1)
    open(f,'w',encoding='utf8',errors='surrogateescape').write(t); n+=1
print('added',n)
