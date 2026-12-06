"""Point internal links at the real file when the relative path is wrong (e.g. 'results.html' from /en/p).
Idempotent. Usage: link_fix.py ROOT"""
import os,re,sys,urllib.parse
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
href=re.compile(r'href=["\']([^"\'#?]+)')
fixed=0; pages=0
for dp,dn,fn in os.walk(ROOT):
    if '/.' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read(); o=s; base=os.path.dirname(p)
        def repl(m):
            global fixed
            h=m.group(1)
            if h.startswith(('http://','https://','mailto:','tel:','javascript:','data:','sms:','whatsapp:','viber:','//')) or not h or h.startswith('#'): return m.group(0)
            t=os.path.normpath(os.path.join(base,urllib.parse.unquote(h)))
            if not t.startswith(ROOT): return m.group(0)
            if os.path.isdir(t): t=os.path.join(t,'index.html')
            if os.path.exists(t): return m.group(0)
            name=os.path.basename(t)
            for cand in (os.path.join(ROOT,'p',name),os.path.join(ROOT,'alex','p',name),os.path.join(ROOT,'en','p',name),os.path.join(ROOT,'alex-en','p',name),os.path.join(ROOT,name)):
                if os.path.exists(cand):
                    fixed+=1
                    return 'href="%s"'%os.path.relpath(cand,base).replace(os.sep,'/')
            return m.group(0)
        s=href.sub(repl,s)
        if s!=o:
            open(p,'w',encoding='utf8').write(s); pages+=1
print('link_fix: links %d pages %d'%(fixed,pages))
