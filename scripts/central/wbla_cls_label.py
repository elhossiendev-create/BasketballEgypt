# -*- coding: utf-8 -*-
"""FIBA labels the 17 Dec knockout match as "Classification 9-10"; the site's stage is the
generic "الأدوار الإقصائية". Relabel that one card after the WBLA pages are generated.
Idempotent: run it after gen_wbla.py / wbla_hub_extra.py on every build.
Usage: wbla_cls_label.py ROOT
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
LABELS = [(5168, 'الأدوار الإقصائية', 'تحديد المركزين ٩–١٠', 'Knockout', 'Classification 9-10')]
changed = 0
for mid, ar_old, ar_new, en_old, en_new in LABELS:
    for rel, old, new in (('p/wbla-2026.html', ar_old, ar_new),
                          ('en/p/wbla-2026.html', en_old, en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf-8').read()
        pat = re.compile(r'(wbla-match-%d\.html"><span class="wb-mt">[^<]*</span><span class="wb-mg">)%s(</span>)'
                         % (mid, re.escape(old)))
        s2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), s)
        if n:
            io.open(path, 'w', encoding='utf-8').write(s2)
            changed += n
print('cls labels applied:', changed)
