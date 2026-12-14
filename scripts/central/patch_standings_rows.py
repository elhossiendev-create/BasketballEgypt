# -*- coding: utf-8 -*-
"""Refresh played/wins/losses/pts numbers inside published standings tables (the ones whose
header carries نقاط / Pts) from the DB, for one group, without rebuilding pages.
Teams are matched by their team-page link, so row order does not matter; the pts cell keeps
any <b> wrapper. Usage: patch_standings_rows.py PAGE... GROUP_ID [--check]
"""
import re, sqlite3, sys
args = [a for a in sys.argv[1:] if not a.startswith('--')]
gid = int(args[-1]); pages = args[:-1]
check = '--check' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db')
slug2team = {r[0]: r[1] for r in c.execute('select slug,id from teams')}
db = {r[0]: r for r in c.execute('select team_id,played,wins,losses,pts from standings where group_id=?', (gid,))}
TBL = re.compile(r'<table\b.*?</table>', re.S)
TR = re.compile(r'<tr[^>]*>.*?</tr>', re.S)
TL = re.compile(r'href="t-(tm-\d+)\.html"')
NUM = re.compile(r'(<td[^>]*>)(<b>)?(\d+)(</b>)?(</td>)')
tot = 0
for page in pages:
    s = open(page, encoding='utf8').read(); ch = 0
    def fix_table(tm):
        global ch
        tbl = tm.group(0)
        if 'نقاط' not in tbl and 'Pts' not in tbl:
            return tbl
        def fix_row(rm):
            global ch
            row = rm.group(0)
            t = TL.search(row)
            if not t: return row
            tid = slug2team.get(t.group(1))
            if tid not in db: return row
            _, p, w, l, pts = db[tid]
            nums = [p, w, l, pts]
            cells = [m for m in NUM.finditer(row) if m.start() > t.end()]
            if len(cells) < 4: return row
            parts, pos = [], 0
            for i in range(4):
                m = cells[i]
                if int(m.group(3)) != nums[i]:
                    ch += 1
                parts.append(row[pos:m.start(3)]); parts.append(str(nums[i])); pos = m.end(3)
            parts.append(row[pos:])
            return ''.join(parts)
        return TR.sub(fix_row, tbl)
    out = TBL.sub(fix_table, s)
    if ch and not check:
        open(page, 'w', encoding='utf8').write(out)
    tot += ch
    print('%s: %d cells' % (page, ch))
print('total', tot)
