# -*- coding: utf-8 -*-
"""Stage pages: put upcoming match days first (ascending), completed days at the end (most recent first).
Usage: minis_past_last.py ROOT [TODAY]
Reorders only the runs of consecutive match cards inside p/st-*.html; nothing else on the page changes.
"""
import os, re, sys, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TODAY = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date(2026, 12, 10)

MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
          'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
DATE_RE = re.compile(r'(\d{1,2})\s+(' + '|'.join(MONTHS) + r')\s+(20\d\d)')
CARD = '<div class="mc" data-mu="m-'


def card_end(h, i):
    """index just past the closing </div> that matches the <div ...> starting at i"""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', h[i:]):
        if m.group(0) == '</div>':
            depth -= 1
            if depth == 0:
                return i + m.end()
        else:
            depth += 1
    return -1


def card_date(chunk):
    m = DATE_RE.search(chunk)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    except ValueError:
        return None


def key(d, idx):
    if d is None:
        return (2, idx)
    if d >= TODAY:
        return (0, d.toordinal(), idx)
    return (1, -d.toordinal(), idx)


def fix(path):
    h = open(path, encoding='utf-8').read()
    spans = []
    i = 0
    while True:
        j = h.find(CARD, i)
        if j < 0:
            break
        e = card_end(h, j)
        if e < 0:
            break
        spans.append((j, e))
        i = e
    if len(spans) < 2:
        return 0
    # group consecutive cards separated only by whitespace
    groups = [[spans[0]]]
    for a, b in zip(spans, spans[1:]):
        gap = h[a[1]:b[0]]
        if gap.strip() == '':
            groups[-1].append(b)
        else:
            groups.append([b])
    out = h
    changed = 0
    for g in reversed(groups):          # right to left so earlier offsets stay valid
        if len(g) < 2:
            continue
        chunks = [out[a:b] for a, b in g]
        dates = [card_date(c) for c in chunks]
        order = sorted(range(len(chunks)), key=lambda k: key(dates[k], k))
        if order == list(range(len(chunks))):
            continue
        new = ''.join(chunks[k] for k in order)
        out = out[:g[0][0]] + new + out[g[-1][1]:]
        changed += 1
    if out != h:
        open(path, 'w', encoding='utf-8').write(out)
        return changed
    return 0


tot = 0
only = [x for x in sys.argv[3:] if x.isdigit()]
if only:
    files = ['st-%s.html' % x for x in only]
else:
    files = sorted(f for f in os.listdir(ROOT + '/p') if re.fullmatch(r'st-\d+\.html', f))
for f in files:
    n = fix(ROOT + '/p/' + f)
    if n:
        tot += 1
print('stage pages scanned:', len(files), '| reordered:', tot)
