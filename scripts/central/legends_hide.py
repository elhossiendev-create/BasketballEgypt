# -*- coding: utf-8 -*-
# Hide the legends section: strip link blocks, noindex the pages, keep files/data.
# Idempotent. Run: python3 /tmp/central/legends_hide.py [root]
import os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
META = '<meta name="robots" content="noindex, nofollow">'
LEG = {'p/legends.html'} | {'p/' + f for f in os.listdir(ROOT + '/p') if f.startswith('legend-')}

removed_blocks = 0
meta_added = 0
leftovers = []
for dirpath, dirnames, files in os.walk(ROOT):
    if '/.git' in dirpath or dirpath.endswith('/.git'):
        dirnames[:] = []
        continue
    for f in files:
        if not f.endswith('.html'):
            continue
        path = os.path.join(dirpath, f)
        rel = os.path.relpath(path, ROOT)
        s = open(path, encoding='utf8').read()
        o = s
        for mk in ('LEG', 'LEGZ'):
            s, n = re.subn(r'<!--%s-->.*?<!--/%s-->' % (mk, mk), '', s, flags=re.S)
            removed_blocks += n
        if rel in LEG:
            if 'content="noindex' not in s:
                if '</head>' in s:
                    s = s.replace('</head>', META + '</head>', 1)
                else:
                    s = META + s
                meta_added += 1
        else:
            for m in re.finditer(r'href="[^"]*(?:legends\.html|legend-[a-z0-9-]+\.html)[^"]*"', s):
                leftovers.append((rel, m.group(0)))
        if s != o:
            open(path, 'w', encoding='utf8').write(s)

print('legends_hide: blocks removed', removed_blocks, 'noindex added', meta_added, 'leftover links', len(leftovers))
for x in leftovers[:20]:
    print('  LEFTOVER', x)
