# -*- coding: utf-8 -*-
"""Split a competition page's merged standings table into one table per group.

Owner via Main (28 Dec 2026): on the tournament page the «دوري النخبة» stage printed ONE
standings table mixing teams from all eight groups; he wants each group with its own table,
its own results and its own standings — never one flat list.

The page keeps its own markup: the merged block is found right after the stage anchor
(<details ... id="stNNN">), and replaced by one <details> block per group, in the same style.

Usage: comp_standings_split.py PAGE STAGE_ID [--dry]
"""
import html
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
CELL = 'border:1px solid #bbb;padding:4px'
TH = '<th style="%s;background:#eee">%s</th>' % (CELL, '%s')
TD = '<td style="%s">%s</td>' % (CELL, '%s')


def table(rows):
    head = '<tr>' + ''.join(TH % h for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'النقاط')) + '</tr>'
    body = []
    for rank, name, played, wins, losses, pts in rows:
        body.append('<tr>' + ''.join(TD % v for v in (rank, html.escape(name), played, wins, losses, pts)) + '</tr>')
    return ('<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
            '<thead>' + head + '</thead><tbody>' + ''.join(body) + '</tbody></table>')


def main():
    page, sid = sys.argv[1], int(sys.argv[2])
    dry = '--dry' in sys.argv
    c = sqlite3.connect(DB)
    groups = c.execute('select id,name_ar from groups where stage_id=? order by ordinal', (sid,)).fetchall()
    if not groups:
        print('no groups for stage %d' % sid)
        return 1
    blocks = []
    for gid, gname in groups:
        rows = c.execute('select st.rank,tm.name_ar,st.played,st.wins,st.losses,st.pts from standings st '
                         'join teams tm on tm.id=st.team_id where st.group_id=? order by st.rank', (gid,)).fetchall()
        if not rows:
            continue
        blocks.append('<details class="grp" open><summary>%s</summary><div class="gin"><div class="tw">%s'
                      '</div></div></details>' % (html.escape(gname), table(rows)))
    s = open(page, encoding='utf-8').read()
    anchor = 'id="st%d"' % sid
    i = s.find(anchor)
    if i < 0:
        print('stage anchor %s not found' % anchor)
        return 1
    start = s.find('<details class="grp" open><summary>الترتيب</summary>', i)
    if start < 0:
        print('merged standings block not found after %s' % anchor)
        return 1
    end = s.find('</details>', s.find('</table>', start)) + len('</details>')
    old = s[start:end]
    if old.count('<table') != 1:
        print('block does not hold exactly one table (%d)' % old.count('<table'))
        return 1
    s2 = s[:start] + ''.join(blocks) + s[end:]
    print('stage %d: %d group tables, %d chars -> %d' % (sid, len(blocks), len(old), len(s2) - len(s)))
    if not dry:
        open(page, 'w', encoding='utf-8').write(s2)
    return 0


if __name__ == '__main__':
    sys.exit(main())
