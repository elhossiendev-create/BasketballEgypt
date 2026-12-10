# -*- coding: utf-8 -*-
"""Build p/m-<id>.html for a whitelist of match ids using the site's own seo_pages.py machinery
(so titles/SEO match the rest of the site) without touching any other page.
Every page it builds also gets the site's share row (WhatsApp, Facebook, X, Telegram, copy link),
the same one the older match pages carry (owner via Main 2026-12-10).
Usage: mk_match_pages_only.py ROOT id1 id2 ...
"""
import os, sys, subprocess, re, io, importlib.util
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


def share_row(url, text, lang='ar'):
    """The site's share row, built by the same function the news pages use."""
    sp = importlib.util.spec_from_file_location('nl', os.path.join(ROOT, 'scripts', 'central', 'news_links.py'))
    nl = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(nl)
    except SystemExit:
        pass
    return nl.share_row(url, text, lang)


# owner via Main 2026-12-10: a match page must carry the share row, like the older ones do
added = 0
for mid in ids:
    f = os.path.join(ROOT, 'p', 'm-%s.html' % mid)
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding='utf8').read()
    if '<!--SHR-->' in s or 'class="nsh"' in s:
        continue
    t = re.search(r'<meta property="og:title" content="([^"]*)"', s) or re.search(r'<title>(.*?)</title>', s, re.S)
    if not t:
        continue
    url = 'https://egybasketball.com/p/m-%s.html' % mid
    block = '<!--SHR-->' + share_row(url, t.group(1).strip())
    i = s.find("<div class='post-bottom'>")
    if i < 0:
        continue
    io.open(f, 'w', encoding='utf8').write(s[:i] + block + s[i:])
    added += 1
print('share rows added', added)
