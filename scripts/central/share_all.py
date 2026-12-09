# -*- coding: utf-8 -*-
# Universal share controls (owner rule via Main 2026-11-30): every shareable page gets a share row
# (WhatsApp, Facebook, X, Telegram, copy link) + SHARE_CSS/SHARE_JS. Idempotent via <!--SHR--> marker
# and the presence of class="nsh" / window.__nsh. Skips redirect stubs and pages that already have
# a share row. Both languages. Usage: share_all.py ROOT
import os,sys,re
sys.path.insert(0,'/tmp/central')
import news_links as NL
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
BASE='https://egybasketball.com/'
n_row=n_css=0
def proc(path,url,lang):
    global n_row,n_css
    s=open(path,encoding='utf8').read(); o=s
    if 'http-equiv="refresh"' in s or "http-equiv='refresh'" in s: return  # redirect stub
    if '<!--SHR-->' not in s and 'class="nsh"' not in s:
        m=re.search(r'<title>(.*?)</title>',s,re.S)
        t=re.sub(r'\s+',' ',m.group(1)).strip() if m else url
        row='<!--SHR-->'+NL.share_row(url,t,lang)
        byc=re.search(r'<div class="byc"[^>]*>.*?</div>',s,re.S)
        if byc:  # card pages: keep the share row inside the article card, after the contact line
            s=s[:byc.end()]+row+s[byc.end():]
        elif "<div class='post-bottom'" in s:
            s=s.replace("<div class='post-bottom'",row+"<div class='post-bottom'",1)
        elif '</body>' in s:
            s=s.replace('</body>',row+'</body>',1)
        else: return
        n_row+=1
    if 'class="nsh"' in s or '<!--SHR-->' in s:
        if '.nsh{' not in s and '</head>' in s:
            s=s.replace('</head>','<style>'+NL.SHARE_CSS+'</style></head>',1); n_css+=1
        if 'window.__nsh' not in s and '</body>' in s:
            s=s.replace('</body>',NL.SHARE_JS+'</body>',1)
    if s!=o: open(path,'w',encoding='utf8').write(s)
for d,pre in ((ROOT+'/p','p/'),(ROOT+'/en/p','en/p/')):
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if f.endswith('.html'): proc(os.path.join(d,f),BASE+pre+f,'en' if pre.startswith('en') else 'ar')
for f,u in ((ROOT+'/index.html',BASE),(ROOT+'/en/index.html',BASE+'en/')):
    if os.path.exists(f): proc(f,u,'en' if '/en/' in f else 'ar')
print('share rows added',n_row,'css',n_css)
