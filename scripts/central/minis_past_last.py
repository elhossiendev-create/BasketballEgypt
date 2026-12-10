# -*- coding: utf-8 -*-
"""Match-listing pages: upcoming match days first (ascending), completed days at the end (most recent first).
Usage: minis_past_last.py ROOT [TODAY] [page.html ...]
Reorders only runs of adjacent match cards; card text, counts and everything else stay the same.
"""
import os, re, sys, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TODAY = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date(2026, 12, 10)

MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
          'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
DATE_RE = re.compile(r'(\d{1,2})\s+(' + '|'.join(MONTHS) + r')\s+(20\d\d)')
START_RE = re.compile(r'<div class="mc[^"]*" data-mu="m-')


def card_end(h, i):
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


def spans_of(h):
    starts = [m.start() for m in START_RE.finditer(h)]
    spans = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else card_end(h, s)
        if e <= s:
            break
        spans.append((s, e))
    return spans


def fix(path):
    h = open(path, encoding='utf-8').read()
    spans = spans_of(h)
    if len(spans) < 2:
        return 0
    groups = [[spans[0]]]
    for a, b in zip(spans, spans[1:]):
        if h[a[1]:b[0]].strip() == '':
            groups[-1].append(b)
        else:
            groups.append([b])
    out = h
    changed = 0
    for g in reversed(groups):
        if len(g) < 2:
            continue
        chunks = [out[a:b] for a, b in g]
        dates = [card_date(c) for c in chunks]
        order = sorted(range(len(chunks)), key=lambda k: key(dates[k], k))
        if order == list(range(len(chunks))):
            continue
        out = out[:g[0][0]] + ''.join(chunks[k] for k in order) + out[g[-1][1]:]
        changed += 1
    if out != h:
        open(path, 'w', encoding='utf-8').write(out)
        return changed
    return 0


if __name__ == '__main__':
    only = [x for x in sys.argv[3:] if x.endswith('.html')]
    files = only or sorted(f for f in os.listdir(ROOT + '/p') if f.endswith('.html'))
    n = 0
    for f in files:
        if fix(ROOT + '/p/' + f):
            n += 1
    print('pages scanned:', len(files), '| reordered:', n)
