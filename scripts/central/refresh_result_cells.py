# -*- coding: utf-8 -*-
"""Refresh result cells on any page that lists matches as table rows (owner via Main, 2026-12-14).

A row like
  <tr><td>…<small>الساعة ٢:٠٠ مساءً</small></td><td class="t"><a class="tl" href="m-5031.html">…</a>…</td><td class="pt">…</td></tr>
gets its time and its score cell from the database: score with the winner in bold green and a
check, or «لم تُلعب بعد» when there is no result yet. Idempotent.
Usage: refresh_result_cells.py ROOT FILE [FILE ...]
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
FILES = sys.argv[2:]
DB = '/tmp/central/multi_v3.db'
if not os.path.exists(DB):
    DB = '/home/sandbox/basketball/central/multi_v3.db'
db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
AR_D = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def hh_ar(t):
    if not t:
        return None
    h, m = t.split(':')[:2]
    h = int(h)
    return '%s:%s %s' % (ar(h % 12 or 12), ar(m), 'صباحًا' if h < 12 else 'مساءً')


total = 0
for f in FILES:
    p = os.path.join(ROOT, f) if not os.path.isabs(f) else f
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read()
    o = s

    def rep(m):
        row = m.group(0)
        mid = int(m.group(1))
        r = db.execute("select match_time, score_a, score_b, status from matches where id=?", (mid,)).fetchone()
        if not r:
            return row
        t = hh_ar(r['match_time'])
        if t:
            row = re.sub(r'(<small>الساعة )([^<]*)(</small>)', lambda mm: mm.group(1) + t + mm.group(3), row, count=1)
        if r['score_a'] is not None and r['status'] == 'finished':
            a, b = r['score_a'], r['score_b']
            sa = '<b style="color:#0B7A3B">%s ✓</b>' % ar(a) if a > b else ar(a)
            sb = '<b style="color:#0B7A3B">%s ✓</b>' % ar(b) if b > a else ar(b)
            cell = '%s – %s' % (sa, sb)
        else:
            cell = 'لم تُلعب بعد'
        row = re.sub(r'<td class="pt">.*?</td>', lambda mm: '<td class="pt">%s</td>' % cell, row, count=1, flags=re.S)
        return row

    s = re.sub(r'<tr>(?:(?!</tr>).)*href="m-(\d+)\.html".*?</tr>', rep, s, flags=re.S)
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        total += 1
        print('updated', f)
print('files updated:', total)
