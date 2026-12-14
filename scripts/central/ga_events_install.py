# -*- coding: utf-8 -*-
"""Load js/ga4-events.js on every page that already carries the GA4 tag (owner via Main, 14 Dec 2026).
Idempotent: the marker <!--GA4EV--> keeps a second run from adding it twice.
Usage: ga_events_install.py ROOT [--apply]
"""
import os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
SKIP = {'.git', 'bk', 'node_modules', 'scripts'}

done = skipped = 0
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith('.')]
    for fn in files:
        if not fn.endswith('.html'):
            continue
        p = os.path.join(base, fn)
        try:
            s = open(p, encoding='utf8').read()
        except Exception:
            continue
        if 'GA4EV' in s or 'gtag/js?id=' not in s or '</head>' not in s:
            skipped += 1
            continue
        depth = os.path.relpath(base, ROOT).count(os.sep) + (0 if os.path.relpath(base, ROOT) == '.' else 1)
        src = ('../' * depth) + 'js/ga4-events.js'
        tag = '<script defer src="%s"></script><!--GA4EV-->' % src
        s = s.replace('</head>', tag + '</head>', 1)
        done += 1
        if APPLY:
            open(p, 'w', encoding='utf8').write(s)
print('%s: %d pages get the tag, %d skipped' % ('applied' if APPLY else 'would change', done, skipped))
