# -*- coding: utf-8 -*-
"""Owner decision 2026-12-07: where an English page has no counterpart, point the
link at the Arabic page instead of a dead English path. usage: ROOT"""
import os,re,sys,glob
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
def exists(rel): return os.path.exists(os.path.join(ROOT,rel.lstrip('/')))
n=0;links=0
for f in glob.glob(ROOT+'/en/**/*.html',recursive=True)+glob.glob(ROOT+'/alex-en/**/*.html',recursive=True):
    h=open(f,encoding='utf-8').read(); o=h
    base=os.path.dirname(f)
    def rep(m):
        global links
        href=m.group(2)
        if href.startswith(('http','#','mailto:','tel:')): return m.group(0)
        path=href.split('#')[0].split('?')[0]
        if not path.endswith('.html'): return m.group(0)
        target=os.path.normpath(os.path.join(ROOT,path.lstrip('/'))) if path.startswith('/') else os.path.normpath(os.path.join(base,path))
        rel=os.path.relpath(target,ROOT)
        if exists(rel): return m.group(0)
        if rel.startswith('en/p/'):
            name=os.path.basename(rel)
            if exists('p/'+name):
                links+=1
                frag='#'+href.split('#',1)[1] if '#' in href else ''
                return m.group(1)+'/p/'+name+frag+m.group(3)
        return m.group(0)
    h=re.sub(r'(href=["\'])([^"\']+)(["\'])',rep,h)
    if h!=o: open(f,'w',encoding='utf-8').write(h); n+=1
print('pages changed',n,'links repointed',links)
