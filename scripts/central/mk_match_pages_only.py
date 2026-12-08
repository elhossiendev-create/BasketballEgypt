# -*- coding: utf-8 -*-
"""Build p/m-<id>.html for a whitelist of match ids using the site's own seo_pages.py machinery
(so titles/SEO match the rest of the site) without touching any other page.
Usage: mk_match_pages_only.py ROOT id1 id2 ...
"""
import os, sys, subprocess
ROOT = sys.argv[1]
ids = [x for x in sys.argv[2:] if x.isdigit()]
src = open('/tmp/central/seo_pages.py', encoding='utf8').read()
hook = "ONLY=set(int(x) for x in os.environ.get('ONLY_MIDS','').split(',') if x.strip())\n"
src = src.replace("ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'", hook + "ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'", 1)
loop = "for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:\n"
assert loop in src, 'match loop not found'
src = src.replace(loop, loop + "    if ONLY and mid not in ONLY: continue\n", 1)
src = src.replace("# groups\nng=0;titles={}", "sys.exit(0)\n# groups\nng=0;titles={}", 1)
p = '/tmp/central/seo_pages_only.py'
open(p, 'w', encoding='utf8').write(src)
env = dict(os.environ, ONLY_MIDS=','.join(ids), PYTHONPATH='/tmp/central')
r = subprocess.run([sys.executable, p, ROOT], env=env, capture_output=True, text=True)
print((r.stdout or '').strip()[-800:])
if r.returncode:
    print('STDERR', (r.stderr or '').strip()[-1200:])
print('rc', r.returncode)
