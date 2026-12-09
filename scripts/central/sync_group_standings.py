# -*- coding: utf-8 -*-
"""Bring a group page's standings table in line with the database.

The database `standings` table is the source of truth for a group's table. Pages are
not rebuilt every night (seo_pages.py is disabled), so a result entered after the page
was built leaves the published table behind. This rewrites only the numbers in the
existing table, keeps each row's team link and markup, and re-orders the rows by the
stored rank.

Only the simple 6-column table (#, الفريق, لعب, فوز, خسارة, نقاط) is touched; tables
built by other generators (inline styles, extra الفارق column) are left alone.

Usage: sync_group_standings.py ROOT [--dry]
"""
import sqlite3, re, sys, os, html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

HDR = {'لعب': 'played', 'فوز': 'wins', 'خسارة': 'losses', 'نقاط': 'pts'}


def norm(x):
    x = html.unescape(x or '')
    x = x.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    x = re.sub(r'[\u064B-\u065F\u200e\u200f\u2066-\u2069]', '', x)
    x = re.sub(r'[\(\)\[\]«»"\'\-–—]', ' ', x)
    return re.sub(r'\s+', ' ', x).strip()


changed = []
for f in sorted(os.listdir(ROOT + '/p')):
    m = re.fullmatch(r'g-(\d+)\.html', f)
    if not m:
        continue
    gid = int(m.group(1))
    path = ROOT + '/p/' + f
    s = open(path, encoding='utf-8', errors='ignore').read()
    rows = db.execute("""select s.*,t.name_ar from standings s join teams t on t.id=s.team_id
                         where s.group_id=? order by s.rank""", (gid,)).fetchall()
    if not rows:
        continue
    by_name = {}
    for r in rows:
        by_name.setdefault(norm(r['name_ar']), r)
    tm = None
    for t in re.finditer(r'<table.*?</table>', s, re.S):
        rws = re.findall(r'<tr.*?</tr>', t.group(0), re.S)
        if not rws:
            continue
        head = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', rws[0], re.S)]
        if len(head) == 6 and head[1] == 'الفريق' and head[2] == 'لعب':
            tm = (t, head, rws); break
    if not tm:
        continue
    t, head, rws = tm
    cols = [HDR.get(h) for h in head]
    pos_col = 0 if not cols[0] else None

    def rebuild(row, vals):
        parts = []
        at = 0
        for i, mm in enumerate(re.finditer(r'(<td[^>]*>)(.*?)</td>', row, re.S)):
            parts.append(row[at:mm.start()])
            parts.append(mm.group(1) + vals[i] + '</td>')
            at = mm.end()
        parts.append(row[at:])
        return ''.join(parts)

    out_rows = []
    seen = set()
    for row in rws[1:]:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        if len(cells) != 6:
            continue
        name = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', cells[1]))).strip()
        r = by_name.get(norm(name))
        if r is None:
            out_rows.append((None, row, cells))
            continue
        seen.add(norm(name))
        out_rows.append((r['rank'], row, cells))
    if not out_rows:
        continue
    for k, r in by_name.items():
        if k in seen:
            continue
        out_rows.append((r['rank'], '<tr><td>0</td><td class="n">%s</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>'
                         % html.escape(r['name_ar']), None))
    out_rows.sort(key=lambda x: (x[0] is None, x[0] or 0))
    new_rows = []
    for pos, (rank, row, cells) in enumerate(out_rows, 1):
        if cells is None:
            new_rows.append(row.replace('<td>0</td>', '<td>%d</td>' % pos, 1))
            continue
        vals = list(cells)
        if pos_col is not None:
            vals[pos_col] = str(pos)
        for i, k in enumerate(cols):
            if k:
                vals[i] = str(by_name[norm(re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', cells[1]))).strip())][k] or 0) if rank is not None else vals[i]
        new_rows.append(rebuild(row, vals))
    new_table = '<table>' + rws[0] + ''.join(new_rows) + '</table>'
    if new_table == t.group(0):
        continue
    s2 = s[:t.start()] + new_table + s[t.end():]
    changed.append(f)
    if not DRY:
        open(path, 'w', encoding='utf-8').write(s2)

print('sync_group_standings: %d page(s) updated%s' % (len(changed), ' (dry)' if DRY else ''))
for c in changed[:20]:
    print('  ' + c)
