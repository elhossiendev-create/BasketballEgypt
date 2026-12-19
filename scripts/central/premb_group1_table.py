# -*- coding: utf-8 -*-
"""Rewrite the group-1 table on the Premier B men competition page from the official standings.

The owner's official table (federation poster, 18-12-2026) lives in the standings table for the
group; this keeps the competition page in step with it, with the promotion column the poster shows.

Usage: premb_group1_table.py [--dry]
"""
import os
import re
import sqlite3
import sys

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
PAGE = os.path.join(ROOT, 'p', 'c-premier-b-men.html')
TD = 'border:1px solid #bbb;padding:3px'
TH = 'border:1px solid #bbb;padding:3px;background:#eee'


def main():
    dry = '--dry' in sys.argv
    c = sqlite3.connect(DB)
    rows = list(c.execute("""SELECT st.rank, t.name_ar, t.slug, t.team_code, st.played, st.wins, st.losses,
                                    st.pf, st.pa, st.diff, st.pts
                             FROM standings st JOIN teams t ON t.id=st.team_id
                             WHERE st.group_id=(SELECT g.id FROM groups g JOIN stages s ON s.id=g.stage_id
                                                WHERE s.tournament_id=121 AND g.name_ar='المجموعة الأولى')
                             ORDER BY st.rank"""))
    if not rows:
        print('no stored standings for the group'); return 1
    body = []
    for rank, name, slug, code, p, w, l, pf, pa, diff, pts in rows:
        page = ('t-%s.html' % slug) if slug else ('t-%s.html' % (code or '').lower())
        who = ('<a class="tl" href="%s">%s</a>' % (page, name)) if os.path.exists(os.path.join(ROOT, 'p', page)) else name
        up = ('<td style="%s;color:#0B7A3B;font-weight:700">↑</td>' % TD) if rank <= 4 else ('<td style="%s">—</td>' % TD)
        body.append('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
                    '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%+d</td>'
                    '<td style="%s"><b>%d</b></td>%s</tr>'
                    % (TD, rank, TD, who, TD, p, TD, w, TD, l, TD, pf, TD, pa, TD, diff, TD, pts, up))
    head = ('<thead><tr>' + ''.join('<th style="%s">%s</th>' % (TH, h) for h in
            ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط', 'الصعود')) + '</tr></thead>')
    new_table = ('<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px">' + head +
                 '<tbody>' + ''.join(body) + '</tbody></table>')
    s = open(PAGE, encoding='utf-8').read()
    m = re.search(r'<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px">.*?</table>', s, re.S)
    if not m:
        print('table not found'); return 1
    s = s[:m.start()] + new_table + s[m.end():]
    if not dry:
        open(PAGE, 'w', encoding='utf-8').write(s)
    print('premb_group1_table: %d rows %s' % (len(rows), 'written' if not dry else 'dry'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
