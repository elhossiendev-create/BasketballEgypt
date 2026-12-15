# -*- coding: utf-8 -*-
"""Add <meta name="robots" content="noindex, follow"> to published pages whose article
body carries almost no text (<120 chars) — empty club pages and redirect stubs.
Idempotent: pages that already carry a robots meta are left alone.
Usage: apply_thin_noindex.py [--apply] [--list out.json]
"""
import re, glob, json, sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
BOILER=re.compile(r'سياسات حماية الناشئين واللاعبات.*?قنوات الشكوى الرسمية\.?|للتواصل:.*?egyptbasketballhub@gmail\.com|Contact:.*?egyptbasketballhub@gmail\.com')
NW='<div class="nw">'
THRESH=120

def nw_blocks(h):
    parts=[]; pos=0
    while True:
        i=h.find(NW,pos)
        if i<0: break
        j=i+len(NW); depth=1
        while depth>0:
            m=re.compile(r'<(/?)div\b[^>]*>').search(h,j)
            if not m: break
            depth += -1 if m.group(1) else 1
            j=m.end()
        parts.append(h[i+len(NW):j-6]); pos=j
    return parts

def strip(t):
    t=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>','',t)
    t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'&[a-z#0-9]+;',' ',t)
    return re.sub(r'\s+',' ',BOILER.sub(' ',t)).strip()

def body_text(h):
    blocks=nw_blocks(h)
    if blocks: return ' '.join(x for x in (strip(b) for b in blocks) if x)
    m=re.search(r"<div class='post-body entry-content float-container'>(.*?)<div class='post-bottom'>", h, re.S)
    return strip(m.group(1)) if m else strip(h)

META='<meta name="robots" content="noindex, follow"/>'
ROBOTS=re.compile(r'<meta[^>]*name=["\']robots["\'][^>]*>', re.I)

def set_noindex(h):
    m=ROBOTS.search(h)
    if not m:
        return h.replace('</head>', META+'</head>', 1), 'inserted'
    tag=m.group(0)
    if re.search(r'content=["\'][^"\']*noindex', tag, re.I):
        return h, 'already'
    if re.search(r'content=["\']', tag, re.I):
        new_tag=re.sub(r'content=["\'][^"\']*["\']', 'content="noindex, follow"', tag, count=1, flags=re.I)
    else:
        new_tag=tag[:-1].rstrip()+' content="noindex, follow"/>'
    return h[:m.start()]+new_tag+h[m.end():], 'rewritten'

def has_real_table(h):
    # a page whose content is a data table is not a stub, however little prose it has
    return len(re.findall(r'<tr\b', h, re.I)) > 5

def apply_one(path, apply):
    h=open(path,encoding='utf8').read()
    if len(body_text(h)) >= THRESH: return None
    if has_real_table(h): return ('table', path)
    new, how = set_noindex(h)
    if how == 'already': return ('already', path)
    if not apply: return ('thin', path)
    if new == h: return ('no-head', path)
    open(path,'w',encoding='utf8').write(new)
    return (how, path)

if __name__=='__main__':
    do= '--apply' in sys.argv
    files=sorted(glob.glob('p/*.html')+glob.glob('en/p/*.html')+glob.glob('fr/p/*.html'))
    res={}
    for f in files:
        r=apply_one(f, do)
        if r: res.setdefault(r[0],[]).append(r[1])
    print(json.dumps({k:len(v) for k,v in res.items()}, ensure_ascii=False))
    out=[i for i in sys.argv if i.startswith('--list')]
    if out:
        json.dump(res, open(out[0].split('=',1)[1],'w'), ensure_ascii=False, indent=1)
