# -*- coding: utf-8 -*-
"""Keep the 12 English WBLA team videos on their pages after any regeneration of the team pages.
gen_wbla.py does not build the video block, so this runs right after it and re-inserts the block
(style + figure) before the 'Club facts' heading when the mp4 exists. Idempotent.
Usage: wbla_team_videos.py ROOT"""
import json, os, sys
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
V=json.load(open('/tmp/central/wbla_team_videos.json'))
STYLE=('<style>.wbla-video{max-width:420px;margin:2.5rem auto;text-align:center}'
       '.wbla-video video{width:100%;height:auto;aspect-ratio:9/16;display:block;border-radius:14px;'
       'background:#0d0d0f;box-shadow:0 10px 30px rgba(0,0,0,.35)}'
       '.wbla-video figcaption{margin-top:.75rem;font-size:.9rem;line-height:1.45;opacity:.75}</style>')
added=0; skipped=0
for tid, d in V.items():
    mp4=ROOT+'/media/wbla/%s-en.mp4'%d['slug']
    f=ROOT+'/en/p/wbla-team-%s.html'%tid
    if not (os.path.exists(mp4) and os.path.exists(f)): skipped+=1; continue
    s=open(f,encoding='utf-8').read()
    if '%s-en.mp4'%d['slug'] in s: continue
    fig=('<figure class="wbla-video"><video src="/media/wbla/%s-en.mp4" poster="/media/wbla/%s-en.jpg" '
         'width="1080" height="1920" controls playsinline muted loop autoplay preload="metadata" '
         'aria-label="%s"></video><figcaption>%s</figcaption></figure>')%(d['slug'],d['slug'],d['aria'],d['cap'])
    anchor='<h2>Club facts</h2>'
    if anchor not in s: skipped+=1; continue
    s=s.replace(anchor, STYLE+fig+anchor, 1)
    open(f,'w',encoding='utf-8').write(s); added+=1
print('team videos re-inserted:',added,'skipped',skipped)
