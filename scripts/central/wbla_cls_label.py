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

# 20 Dec 2026: the four final-day matches carry a real placement label instead of the generic
# «الأدوار الإقصائية» (owner decision via Main, 20 Dec 2026): the three placement games read
# «تحديد المراكز» and the final reads «النهائي».
FINAL_DAY = [(5177, 'تحديد المراكز', 'Classification'),
             (5178, 'تحديد المراكز', 'Classification'),
             (5179, 'تحديد المراكز', 'Classification'),
             (5180, 'النهائي', 'Final')]
for mid, ar_new, en_new in FINAL_DAY:
    for rel, old, new in (('p/wbla-2026.html', 'الأدوار الإقصائية', ar_new),
                          ('en/p/wbla-2026.html', 'Knockout', en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        pat = re.compile(r'(wbla-match-%d\.html">[^<]*</a></td><td>)%s(</td>)' % (mid, re.escape(old)))
        t2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), t)
        if n:
            io.open(path, 'w', encoding='utf-8').write(t2)
            changed += n
    for rel, old, new in (('p/wbla-match-%d.html' % mid, 'الأدوار الإقصائية', ar_new),
                          ('en/p/wbla-match-%d.html' % mid, 'Knockout', en_new),
                          ('fr/p/wbla-match-%d.html' % mid, 'Phase finale', 'Classement'),
                          ('fr/p/wbla-2026.html', 'Phase finale', 'Classement')):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        if old in t:
            io.open(path, 'w', encoding='utf-8').write(t.replace(old, new))
            changed += 1
print('wbla_cls_label: %d edits' % changed)

# Same labels in the schedule table rows (the card pattern above only matches the hub cards).
for mid, ar_old, ar_new, en_old, en_new in LABELS:
    for rel, old, new in (('p/wbla-2026.html', ar_old, ar_new),
                          ('en/p/wbla-2026.html', en_old, en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        pat = re.compile(r'(wbla-match-%d\.html">[^<]*</a></td><td>)%s(</td>)' % (mid, re.escape(old)))
        t2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), t)
        if n:
            io.open(path, 'w', encoding='utf-8').write(t2)
            changed += n
print('table rows relabelled: %d' % changed)

# 19 Dec 2026 (owner decision via Main, 20 Dec 2026): the two 5th-8th placement games read
# «تحديد المراكز» and the two semi-finals read «قبل النهائي» (English stays Semi-finals).
DAY_19 = [(5173, 'تحديد المراكز', 'Classification'),
          (5174, 'تحديد المراكز', 'Classification'),
          (5175, 'قبل النهائي', 'Semi-finals'),
          (5176, 'قبل النهائي', 'Semi-finals')]
for mid, ar_new, en_new in DAY_19:
    for rel, old, new in (('p/wbla-2026.html', 'الأدوار الإقصائية', ar_new),
                          ('en/p/wbla-2026.html', 'Knockout', en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        pat = re.compile(r'(wbla-match-%d\.html">[^<]*</a></td><td>)%s(</td>)' % (mid, re.escape(old)))
        t2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), t)
        if n:
            io.open(path, 'w', encoding='utf-8').write(t2)
            changed += n
    for rel, old, new in (('p/wbla-match-%d.html' % mid, 'الأدوار الإقصائية', ar_new),
                          ('en/p/wbla-match-%d.html' % mid, 'Knockout', en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        if old in t:
            io.open(path, 'w', encoding='utf-8').write(t.replace(old, new))
            changed += 1
print('19 Dec rows relabelled: %d' % changed)

# Group-stage rows (11-16 Dec 2026) were showing the knockout stage name because the hub renderer
# falls back to the stage when it cannot place the group. Label them from the DB instead.
try:
    import sqlite3
    _db = sqlite3.connect('/tmp/central/multi_v3.db')
    _rows = _db.execute("""select m.id, g.ordinal from matches m join groups g on g.id=m.group_id
                           where m.tournament_id=115 and m.group_id is not null""").fetchall()
    AR_G = {1: 'المجموعة أ', 2: 'المجموعة ب', 3: 'المجموعة ج'}
    EN_G = {1: 'Group A', 2: 'Group B', 3: 'Group C'}
    for mid, ordinal in _rows:
        if ordinal not in AR_G:
            continue
        for rel, new in (('p/wbla-2026.html', AR_G[ordinal]), ('en/p/wbla-2026.html', EN_G[ordinal])):
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                continue
            t = io.open(path, encoding='utf-8').read()
            pat = re.compile(r'(wbla-match-%d\.html">[^<]*</a></td><td>)(?:الأدوار الإقصائية|Knockout)(</td>)' % mid)
            t2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), t)
            if n:
                io.open(path, 'w', encoding='utf-8').write(t2)
                changed += n
    print('group-stage rows labelled: %d' % changed)
except Exception as e:
    print('group labels skipped:', e)

# Same labels on the hub match cards (the <span class="wb-mg"> form) for 19-20 Dec.
for mid, ar_new, en_new in list(FINAL_DAY) + list(DAY_19):
    for rel, old, new in (('p/wbla-2026.html', 'الأدوار الإقصائية', ar_new),
                          ('en/p/wbla-2026.html', 'Knockout', en_new)):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        t = io.open(path, encoding='utf-8').read()
        pat = re.compile(r'(wbla-match-%d\.html"><span class="wb-mt">[^<]*</span><span class="wb-mg">)%s(</span>)' % (mid, re.escape(old)))
        t2, n = pat.subn(lambda m: m.group(1) + new + m.group(2), t)
        if n:
            io.open(path, 'w', encoding='utf-8').write(t2)
            changed += n
print('hub cards relabelled: %d' % changed)
