# -*- coding: utf-8 -*-
"""Drop dead steps from a merged tournament page's stage bar.

A step (<a class="pv-step" href="#stN">) that points at a stage the page does not show, or at a stage
that has no matches at all, is a link that goes nowhere. Owner rule (22 Dec 2026): no dead links.
Usage: accordion_dead_steps.py [ROOT] [--apply]
"""
import glob, io, os, re, sqlite3, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db')
nmatches = dict(c.execute('select stage_id, count(*) from matches where stage_id is not null group by stage_id'))

total = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'p', '*.html'))):
    s = io.open(f, encoding='utf8').read()
    if 'class="pv-step"' not in s:
        continue
    ids = set(re.findall(r'id="st(\d+)"', s))
    def keep(m):
        sid = int(m.group(1))
        if sid not in ids and nmatches.get(sid, 0) == 0:
            return ''
        if sid not in ids:
            return m.group(0)          # section lives elsewhere on the page; leave it
        return m.group(0)
    new = re.sub(r'<a class="pv-step" href="#st(\d+)".*?</a>', lambda m: '' if (int(m.group(1)) not in ids and nmatches.get(int(m.group(1)), 0) == 0) else m.group(0), s, flags=re.S)
    if new != s:
        total += len(re.findall(r'<a class="pv-step"', s)) - len(re.findall(r'<a class="pv-step"', new))
        if APPLY:
            io.open(f, 'w', encoding='utf8').write(new)
        print('%-42s removed %d dead step(s)' % (os.path.basename(f), len(re.findall(r'<a class="pv-step"', s)) - len(re.findall(r'<a class="pv-step"', new))))
print('total dead steps %s: %d' % ('removed' if APPLY else 'found (dry)', total))
