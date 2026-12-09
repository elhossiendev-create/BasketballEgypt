# -*- coding: utf-8 -*-
"""Put each team's score inside that team's own block on every match card.

A score written as one run of text between two names can be flipped by the page direction.
Here each team becomes a block holding its own name and its own number, with a plain dash
between the blocks, so no direction, dir attribute or bidi rule can swap them.

Rewrites: <div class="vs...">TEAM1 <span class="sc">a - b</span> TEAM2</div>
into:     <div class="vs..."><span class="tb">TEAM1<b class="sv">a</b></span><span class="vsm">-</span>
                         <span class="tb">TEAM2<b class="sv">b</b></span></div>
Idempotent: markup that is already in blocks does not match. Usage: blocks_score_cards.py ROOT [--dry]
"""
import re,glob,sys,os
ROOT=(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else '/tmp/gm'); DRY='--dry' in sys.argv
TEAM=r'<(?:a|span) class="tl"[^>]*>.*?</(?:a|span)>'
SIMPLE=re.compile(r'<div class="vs( mvr)?">\s*('+TEAM+r')\s*<span class="sc"[^>]*>(\d+)\s*-\s*(\d+)</span>\s*('+TEAM+r')\s*</div>',re.S)
MRM=re.compile(r'<div class="vs( mvr)?">\s*('+TEAM+r')\s*<span class="mrm"><span class="sc"[^>]*>(\d+)\s*-\s*(\d+)</span>(.*?)</span>\s*('+TEAM+r')\s*</div>',re.S)
def repl_simple(m):
    cls,t1,a,b,t2=m.groups()
    return ('<div class="vs%s"><span class="tb">%s<b class="sv">%s</b></span><span class="vsm">–</span>'
            '<span class="tb">%s<b class="sv">%s</b></span></div>'%(cls or '',t1,a,t2,b))
def repl_mrm(m):
    cls,t1,a,b,rest,t2=m.groups()
    return ('<div class="vs%s"><span class="tb">%s<b class="sv">%s</b></span><span class="vsm">–</span>'
            '<span class="tb">%s<b class="sv">%s</b></span>%s</div>'%(cls or '',t1,a,t2,b,rest))
files=0;cards=0
for f in glob.glob(ROOT+'/p/*.html')+glob.glob(ROOT+'/en/p/*.html')+glob.glob(ROOT+'/p/.hold/*.html'):
    s=open(f,encoding='utf-8',errors='ignore').read()
    if '<div class="vs' not in s: continue
    s2,k1=SIMPLE.subn(repl_simple,s)
    s2,k2=MRM.subn(repl_mrm,s2)
    if k1 or k2:
        files+=1; cards+=k1+k2
        if not DRY: open(f,'w',encoding='utf-8').write(s2)
print('cards rewritten: %d in %d files%s'%(cards,files,' (dry)' if DRY else ''))
