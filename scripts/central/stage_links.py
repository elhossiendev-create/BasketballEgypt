# -*- coding: utf-8 -*-
"""Every stage / group accordion header (details.grp and details.grp.stg) becomes a permalink: <summary><a class="shl" href="#id">title</a></summary>.
Clicking still opens/closes the section (small script) and updates the URL hash; opening a URL with the hash opens that section.
Skipped: day headers (grp dt), generic sub-headers (standings / matches / results), summaries that already hold a link. Idempotent. Usage: stage_links.py ROOT"""
import sys,os,re,hashlib,collections
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
GEN=re.compile(r'^\s*(الترتيب|المباريات|النتائج|المباريات القادمة|Standings|Matches|Results|Upcoming matches|Fixtures)\b.*$',re.I)
CSS='<style id="shl-css">a.shl{color:inherit;text-decoration:none;flex:1;display:block}a.shl:hover{text-decoration:underline}</style>'
JS=('<script id="shl-js">(function(){function op(h){if(!h)return;var e=document.getElementById(h.replace(/^#/,""));if(!e)return;'
'for(var p=e;p;p=p.parentElement){if(p.tagName==="DETAILS")p.open=true}setTimeout(function(){e.scrollIntoView({block:"start"})},50)}'
'document.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest("a.shl");if(!a)return;ev.preventDefault();'
'var d=a.closest("details");d.open=!d.open;try{history.replaceState(null,"",a.getAttribute("href"))}catch(_){}});'
'window.addEventListener("hashchange",function(){op(location.hash)});op(location.hash)})();</script>')
PAT=re.compile(r'<details(?P<at>[^>]*)>(?P<ws>\s*)<summary(?P<sa>[^>]*)>(?P<in>.*?)</summary>',re.S)
tot=0;pages=0;kinds=collections.Counter()
def fix(s):
    used=set(re.findall(r'\bid="([^"]+)"',s));cnt=collections.Counter()
    n=[0]
    def rep(m):
        at=m.group('at');cls=re.search(r'class="([^"]*)"',at)
        if not cls or cls.group(1).split()not in (['grp'],['grp','stg']): return m.group(0)
        inner=m.group('in')
        if '<a' in inner or 'shl' in inner: return m.group(0)
        txt=re.sub(r'<[^>]+>','',inner).strip()
        if not txt or GEN.match(txt): return m.group(0)
        idm=re.search(r'\bid="([^"]+)"',at)
        if idm: i=idm.group(1)
        else:
            base='g-'+hashlib.md5(txt.encode()).hexdigest()[:6];cnt[base]+=1
            i=base if cnt[base]==1 else '%s-%d'%(base,cnt[base])
            while i in used: i+='x'
            used.add(i);at=at+' id="%s"'%i
        n[0]+=1;kinds['stage' if 'stg' in cls.group(1) else 'group']+=1
        return '<details%s>%s<summary%s><a class="shl" href="#%s">%s</a></summary>'%(at,m.group('ws'),m.group('sa'),i,inner)
    out=PAT.sub(rep,s)
    if n[0] and 'id="shl-js"' not in out:
        out=out.replace('</body>',CSS+JS+'</body>',1) if '</body>' in out else out+CSS+JS
    return out,n[0]
for sub in ('p','alex/p','en/p','alex-en/p'):
    for f in os.listdir(f'{ROOT}/{sub}'):
        if not f.endswith('.html'): continue
        fp=f'{ROOT}/{sub}/{f}';s=open(fp,encoding='utf8',errors='ignore').read()
        if '<details' not in s: continue
        o,n=fix(s)
        if n: open(fp,'w',encoding='utf8').write(o);tot+=n;pages+=1
print('headers linked',tot,'on',pages,'pages',dict(kinds))
