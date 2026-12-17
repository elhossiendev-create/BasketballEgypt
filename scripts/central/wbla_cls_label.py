# -*- coding: utf-8 -*-
"""FIBA labels the 17 Dec knockout match as "Classification 9-10"; the site's stage is the
generic "الأدوار الإقصائية". Relabel that one card after the WBLA pages are generated.
Idempotent: run it after gen_wbla.py / wbla_hub_extra.py on every build.
Usage: wbla_cls_label.py ROOT
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
LABELS = [(5168, 'الأدوار الإقصائية', 'تحديد المركزين ٩–١٠', 'Knockout', 'Classification 9-10'),
          (5169, 'الأدوار الإقصائية', 'ربع النهائي', 'Knockout', 'Quarter-finals'),
          (5170, 'الأدوار الإقصائية', 'ربع النهائي', 'Knockout', 'Quarter-finals'),
          (5171, 'الأدوار الإقصائية', 'ربع النهائي', 'Knockout', 'Quarter-finals'),
          (5172, 'الأدوار الإقصائية', 'ربع النهائي', 'Knockout', 'Quarter-finals')]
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
    # the match page itself carries the stage name in its title, breadcrumb and description
    mp = os.path.join(ROOT, 'p/m-%d.html' % mid)
    if os.path.exists(mp):
        s = io.open(mp, encoding='utf-8').read()
        if ar_old in s:
            io.open(mp, 'w', encoding='utf-8').write(s.replace(ar_old, ar_new))
            changed += 1
    # the WBLA match page (wbla-match-<id>.html) renders the group letter, which a knockout
    # match does not have: it showed «المجموعة —». Put the real round label there instead.
    for rel, pairs in (('p/wbla-match-%d.html' % mid, [('المجموعة —', ar_new), ('المجموعة -', ar_new)]),
                       ('en/p/wbla-match-%d.html' % mid, [('Group —', en_new), ('Group -', en_new)])):
        wp = os.path.join(ROOT, rel)
        if not os.path.exists(wp):
            continue
        s = io.open(wp, encoding='utf-8').read()
        orig = s
        for old, new in pairs:
            s = s.replace(old, new)
        if s != orig:
            io.open(wp, 'w', encoding='utf-8').write(s)
            changed += 1
print('cls labels applied:', changed)
