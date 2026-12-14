# -*- coding: utf-8 -*-
"""Make the winning team obvious wherever a score is shown (owner via Main, 2026-12-14).

Team order never changes. The winning side gets a green bold name, a light green score pill
and a small check mark; a draw gets no mark. Handles the two card shapes the site uses:
  <div class="vs"><span class="tb">…<b class="sv">58</b></span>…</div>   (match + day cards)
  <div class="rb"><div class="rt">…<b>58</b></div>…</div>              (results cards)
Idempotent. Usage: winner_marks.py ROOT [--dry]
"""
import glob, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
CSS = ('<!--WSTYLE--><style>.tb.win>.tl,.tb.win{color:#0B7A3B!important;font-weight:900}'
       '.tb.win>b.sv{background:#DFF3E6;border-radius:8px;padding:0 6px;color:#0B7A3B}'
       '.rt.win>span{color:#0B7A3B;font-weight:900}.rt.win>b{background:#DFF3E6;border-radius:8px;padding:0 6px;color:#0B7A3B}'
       '.wchk{font-style:normal;font-weight:900;color:#0B7A3B;margin-inline-start:4px;font-size:12px}'
       '.wt.win{color:#0B7A3B;font-weight:900}tr.lead>td{background:#E8F7EE!important;font-weight:800}</style><!--/WSTYLE-->')

VS = re.compile(r'<div class="vs">(.*?)</div>', re.S)
TB = re.compile(r'<span class="tb">(.*?)</span>', re.S)
RB = re.compile(r'<div class="rb">(.*?)</div></div>', re.S)
RT = re.compile(r'<div class="rt">(.*?)</div>', re.S)


def mark_vs(m):
    inner = m.group(1)
    parts = TB.findall(inner)
    if len(parts) != 2:
        return m.group(0)
    scores = []
    for p in parts:
        mm = re.search(r'<b class="sv">(\d+)</b>', p)
        scores.append(int(mm.group(1)) if mm else None)
    if None in scores or scores[0] == scores[1]:
        new_inner = re.sub(r'<span class="tb win">', '<span class="tb">', inner)
        new_inner = new_inner.replace('<i class="wchk">✓</i>', '')
        return '<div class="vs">%s</div>' % new_inner
    win = 0 if scores[0] > scores[1] else 1
    idx = [-1]

    def rep(mt):
        idx[0] += 1
        body = mt.group(1)
        body = body.replace('<i class="wchk">✓</i>', '')
        cls = 'tb win' if idx[0] == win else 'tb'
        if idx[0] == win:
            body = re.sub(r'(<b class="sv">\d+</b>)', r'\1<i class="wchk">✓</i>', body, count=1)
        return '<span class="%s">%s</span>' % (cls, body)
    new_inner = TB.sub(rep, inner)
    return '<div class="vs">%s</div>' % new_inner


def mark_rb(m):
    whole = m.group(0)
    inner = m.group(1)
    if not inner.rstrip().endswith('</div>'):
        inner = inner + '</div>'   # the block's closing </div></div> swallows the last cell's tag
        whole = '<div class="rb">' + m.group(1) + '</div></div>'
    parts = RT.findall(inner)
    if len(parts) != 2:
        return whole
    scores = []
    for p in parts:
        mm = re.search(r'<b>(\d+)</b>', p)
        scores.append(int(mm.group(1)) if mm else None)
    if None in scores or scores[0] == scores[1]:
        return whole
    win = 0 if scores[0] > scores[1] else 1
    idx = [-1]

    def rep(mt):
        idx[0] += 1
        body = mt.group(1)
        body = body.replace('<i class="wchk">✓</i>', '')
        if idx[0] == win:
            body = re.sub(r'(<b>\d+</b>)', r'\1<i class="wchk">✓</i>', body, count=1)
            return '<div class="rt win">%s</div>' % body
        return '<div class="rt">%s</div>' % body
    new_inner = RT.sub(rep, inner)
    if new_inner.rstrip().endswith('</div>') and m.group(1) + '</div>' == inner:
        new_inner = new_inner.rstrip()[:-6]
    return '<div class="rb">%s</div></div>' % new_inner


def lead_rows(s):
    """Standings tables: mark the current leader of each group (factual, top of the table)."""
    def rep(m):
        body = m.group(1)
        if 'class="lead"' in body:
            return m.group(0)
        tr = re.search(r'<tr>.*?</tr>', body, re.S)
        if not tr:
            return m.group(0)
        row = tr.group(0)
        row2 = row.replace('<tr>', '<tr class="lead">', 1)
        row2 = re.sub(r'(<td[^>]*>)([^<]*?)(</td>)\s*(<td[^>]*>)(.*?)(</td>)',
                      lambda mm: mm.group(1) + mm.group(2) + mm.group(3) + mm.group(4) +
                      mm.group(5) + ' <i class="wchk">✓</i>' + mm.group(6), row2, count=1)
        return body.replace(row, row2, 1)
    return re.sub(r'<tbody>(.*?)</tbody>', rep, s, flags=re.S)


files = []
for d in ('p', 'en/p', 'fr/p'):
    files += glob.glob(os.path.join(ROOT, d, '*.html'))
files += [os.path.join(ROOT, 'index.html'), os.path.join(ROOT, 'en/index.html')]

changed = 0
for f in files:
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding='utf8').read()
    if 'class="sv"' not in s and 'class="rb"' not in s and 'standings' not in os.path.basename(f):
        continue
    o = s
    if '<!--WSTYLE-->' in s:
        s = re.sub(r'<!--WSTYLE-->.*?<!--/WSTYLE-->', lambda _m: CSS, s, count=1, flags=re.S)
    else:
        s = s.replace('</head>', CSS + '</head>', 1)
    s = VS.sub(mark_vs, s)
    s = RB.sub(mark_rb, s)
    if 'standings' in os.path.basename(f):
        s = lead_rows(s)
    if s != o:
        changed += 1
        if not DRY:
            io.open(f, 'w', encoding='utf8').write(s)
print('pages with winner marks:', changed)
