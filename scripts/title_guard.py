# -*- coding: utf-8 -*-
"""Guard for the owner rule (via Main, 14 Dec 2026): a match page keeps the short title that carries
the score («وادي دجلة 59-8 الصيد | ناشئين 16 الإسكندرية 14 سبتمبر»). A title in the stuffed
«نتيجة مباراة … | بطولة …» format must never come back.

Snapshot mode records the title of every p/m-*.html before the build; check mode compares against that
snapshot and reports every match page whose title changed INTO the stuffed format (or a brand-new match
page that arrives with one). It only reports: it never edits or deletes a page.

Usage: python3 title_guard.py ROOT snapshot|check
"""
import glob
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'check'
SNAP = '/tmp/central/title_snapshot.json'
STUFFED = re.compile(r'^نتيجة مباراة .* \| بطولة ')
TAG = re.compile(r'<title>(.*?)</title>', re.S)


def titles():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'p', 'm-*.html')):
        m = TAG.search(open(f, encoding='utf8', errors='ignore').read())
        if m:
            out[os.path.basename(f)] = m.group(1).strip()
    return out


now = titles()
if MODE == 'snapshot':
    os.makedirs(os.path.dirname(SNAP), exist_ok=True)
    json.dump(now, open(SNAP, 'w', encoding='utf8'))
    print('title_guard: snapshot of %d match page titles' % len(now))
    sys.exit(0)

try:
    before = json.load(open(SNAP, encoding='utf8'))
except Exception:
    print('title_guard: no snapshot for this build, nothing compared')
    sys.exit(0)

bad = []
for page, title in sorted(now.items()):
    if not STUFFED.match(title):
        continue
    if page not in before or before[page] != title:
        bad.append((page, before.get(page, '(new page)'), title))

for page, old, new in bad[:40]:
    print('ALERT %s: title is now «%s» (was «%s»)' % (page, new[:80], (old or '')[:80]))
if len(bad) > 40:
    print('ALERT ... and %d more match pages' % (len(bad) - 40))
if bad:
    print('BUILD FAILED: %d match page title(s) changed to the stuffed «نتيجة مباراة … | بطولة …» format' % len(bad))
    sys.exit(1)
print('title_guard: no match title moved to the stuffed format (%d pages checked)' % len(now))
