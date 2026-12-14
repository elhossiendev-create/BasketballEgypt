# -*- coding: utf-8 -*-
"""Refresh numbers in an already-published standings table from the DB for ONE group,
without rebuilding the page. Single pass; refuses to write unless the page's team order for
that group matches the DB rank order exactly.

Usage: patch_standings_rows.py PAGE GROUP_ID [--check]
"""
import re, sqlite3, sys
page, gid = sys.argv[1], int(sys.argv[2])
check = '--check' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db')
slug2team = {r[0]: r[1] for r in c.execute('select slug,id from teams')}
rows = c.execute('select team_id,played,wins,losses,pts,rank from standings where group_id=? order by rank', (gid,)).fetchall()
db = {r[0]: r for r in rows}
order_db = [r[0] for r in rows]
s = open(page, encoding='utf8').read()
TL = re.compile(r'href="t-(tm-\d+)\.html"')
CELLS = re.compile(r'(<td[^>]*>)(\d+)(</td>)')
order_page, changed = [], 0

def fix_row(m):
    global changed
    blk = m.group(1)
    t = TL.search(blk)
    if not t:
        return m.group(0)
    tid = slug2team.get(t.group(1))
    if tid not in db:
        return m.group(0)
    _, p, w, l, pts, _rk = db[tid]
    nums = [p, w, l, pts]
    cells = [cc for cc in CELLS.finditer(blk) if cc.start() > t.end()]
    if len(cells) < 4:
        return m.group(0)
    parts, pos = [], 0
    for i in range(4):
        cc = cells[i]
        parts.append(blk[pos:cc.start(2)])
        parts.append(str(nums[i]))
        if int(cc.group(2)) != nums[i]:
            changed += 1
        pos = cc.end(2)
    parts.append(blk[pos:])
    return '<tr>' + ''.join(parts) + '</tr>'

# collect page order first (read-only pass)
for m in re.finditer(r'<tr>(.*?)</tr>', s, re.S):
    t = TL.search(m.group(1))
    if t:
        tid = slug2team.get(t.group(1))
        if tid in db:
            order_page.append(tid)
ok = order_page == order_db
if not ok:
    print('%s: order mismatch (%d page rows vs %d db) -> not written' % (page, len(order_page), len(order_db)))
    sys.exit(0)
out = re.sub(r'<tr>(.*?)</tr>', fix_row, s, flags=re.S)
if changed and not check:
    open(page, 'w', encoding='utf8').write(out)
print('%s: ok, cells changed %d' % (page, changed))
