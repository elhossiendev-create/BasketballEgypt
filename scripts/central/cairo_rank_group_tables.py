# -*- coding: utf-8 -*-
"""Refresh the «<stage> — <group>» standings tables on Cairo competition pages (p/c-*.html)
from the DB standings of that group, touching only the numbers and the row order.

The pages carry tables under headings like «الدور النهائي — المراكز 1-4»; they go stale when a
result is entered later. This keeps every byte of the page's own markup (thead, cell styles,
team links, whitespace) and only rewrites the <tbody> rows: same row HTML, new numbers, rows
re-ordered to the DB rank. A page whose numbers are already right comes out byte-identical.

Usage: cairo_rank_group_tables.py [ROOT] [--dry]
"""
import glob, html, io, os, re, sqlite3, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args and ('/' in args[0] and 'p/' not in args[0] or args[0].endswith('gm')):
    ROOT = args[0].rstrip('/'); args = args[1:]
DRY = '--dry' in sys.argv
DB = '/tmp/central/multi_v3.db'

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

HEAD = re.compile(r'<h3[^>]*>([^<]+)</h3>\s*<div class="tw">\s*<table[^>]*>.*?</table>\s*</div>', re.S)
NUM = re.compile(r'^[\s\u200e]*[-+]?\d+[\s\u200e]*$')


def cells(row_html):
    return re.findall(r'<td[^>]*>.*?</td>', row_html, re.S)


def text(td):
    return re.sub(r'<[^>]+>', '', td).replace('\u200e', '').strip()


def renumber(row_html, nums, rank):
    """Rewrite only the cells that are pure numbers (rank + the numeric columns) and leave
    every other byte of the row alone, so a team link can never be touched."""
    cells = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r'<td[^>]*>.*?</td>', row_html, re.S)]
    if len(cells) < len(nums) + 2:
        return None
    out, last, k = [], 0, 0
    for i, (st, en, cell) in enumerate(cells):
        out.append(row_html[last:st])
        txt = re.sub(r'<[^>]+>', '', cell).replace('\u200e', '').strip()
        val = None
        if i == 0:
            val = rank
        elif txt.lstrip('+-').isdigit() and k < len(nums):
            val = nums[k]; k += 1
        if val is not None:
            if '<b>' in cell:
                cell = re.sub(r'<b>[^<]*</b>', '<b>%d</b>' % val, cell, count=1)
            else:
                cell = re.sub(r'>[\s\u200e]*[-+]?\d+[\s\u200e]*<', '>%d<' % val, cell, count=1)
        out.append(cell)
        last = en
    out.append(row_html[last:])
    return ''.join(out)


changed = 0
pages = [os.path.join(ROOT, x) if '/' in x else os.path.join(ROOT, 'p', x) for x in args] \
    if args else sorted(glob.glob(os.path.join(ROOT, 'p', 'c-*.html')))
for p in pages:
    page = io.open(p, encoding='utf8').read()
    tids = []
    for m in re.finditer(r'data-mu="m-(\d+)\.html"', page):
        r = c.execute('select tournament_id from matches where id=?', (m.group(1),)).fetchone()
        if r and r[0] and r[0] not in tids:
            tids.append(r[0])
    if not tids:
        continue
    out, n = page, 0
    for m in HEAD.finditer(page):
        head = html.unescape(m.group(1)).strip()
        if '—' not in head:
            continue
        stage_name, group_name = [x.strip() for x in head.split('—', 1)]
        g = c.execute("""select g.id from groups g join stages st on st.id=g.stage_id
            where st.name_ar=? and g.name_ar=? and st.tournament_id in (%s)""" % ','.join('?' * len(tids)),
            [stage_name, group_name] + tids).fetchone()
        if not g:
            continue
        st = c.execute("""select s.rank,s.played,s.wins,s.losses,s.pts,t.name_ar from standings s
            join teams t on t.id=s.team_id where s.group_id=? order by s.rank""", (g['id'],)).fetchall()
        if not st:
            continue
        block = m.group(0)
        tb = re.search(r'<tbody>(.*?)</tbody>', block, re.S)
        if not tb:
            continue
        rows = re.findall(r'<tr>.*?</tr>', tb.group(1), re.S)
        by_name = {}
        for r in rows:
            tds = cells(r)
            if len(tds) >= 2:
                by_name[text(tds[1])] = r
        # only touch a table whose team list is exactly this group's team list, so a heading
        # that appears in several stages can never pull another group's numbers into it
        # a page may print a club without its branch suffix (official source) while the DB keeps
        # the fuller name: accept a unique prefix match, never an ambiguous one
        alias = {}
        for s_ in st:
            nm = s_['name_ar']
            if nm in by_name:
                continue
            cands = [p_ for p_ in by_name if p_ and (p_ in nm or nm in p_) and p_ not in alias.values()]
            if len(cands) == 1:
                alias[cands[0]] = nm
        mapped = {alias.get(k, k) for k in by_name}
        if mapped != set(s['name_ar'] for s in st):
            continue
        # two teams with the same name in one table cannot be told apart: leave it alone
        names_in_table = [text(cells(r)[1]) for r in rows if len(cells(r)) >= 2]
        if len(set(names_in_table)) != len(names_in_table):
            continue
        new_rows = []
        rev = {v: k for k, v in alias.items()}
        for s in st:
            key = s['name_ar'] if s['name_ar'] in by_name else rev.get(s['name_ar'])
            row = by_name[key]
            nr = renumber(row, [s['played'], s['wins'], s['losses'], s['pts']], s['rank'])
            if nr:
                new_rows.append(nr)
        if len(new_rows) != len(rows):
            continue
        sep = '\n' if '\n<tr>' in tb.group(1) else ''
        new_tb = '<tbody>' + sep + sep.join(new_rows) + ('\n' if sep else '') + '</tbody>'
        new_block = block[:tb.start()] + new_tb + block[tb.end():]
        if new_block != block:
            out = out.replace(block, new_block, 1); n += 1
    if n:
        changed += 1
        if not DRY:
            io.open(p, 'w', encoding='utf8').write(out)
        print('%s: %d table(s) refreshed' % (os.path.basename(p), n))
print('pages changed: %d%s' % (changed, ' (dry)' if DRY else ''))
