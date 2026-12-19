# -*- coding: utf-8 -*-
"""List both teams' registered players on a match page («قائمة اللاعبين»).

The roster comes from the rosters table for the match's own tournament, so a final played today
shows the squad registered from the box scores even before that match has a sheet.

Usage: match_roster_block.py MATCH_ID [MATCH_ID ...]
"""
import os
import re
import sqlite3
import sys

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
MARK = '<!--ROSTER-->'


def block(c, mid, tid):
    rows = list(c.execute("""SELECT r.jersey_number, p.full_name_ar, p.full_name_en
                             FROM rosters r JOIN players p ON p.id=r.player_id
                             WHERE r.team_id=? AND r.tournament_id=?
                             ORDER BY (r.jersey_number IS NULL), r.jersey_number""",
                          (tid, c.execute('SELECT tournament_id FROM matches WHERE id=?', (mid,)).fetchone()[0])))
    if not rows:
        return ''
    items = ''.join('<li><b>%s</b> %s</li>' % (r[0] if r[0] is not None else '—', r[1]) for r in rows)
    return ('<div class="rs" style="border:1px solid #e6e2dc;border-radius:12px;padding:12px 16px;margin:12px 0">'
            '<b style="color:#1B2A41">قائمة اللاعبين</b><ul style="margin:8px 0 0;padding-inline-start:18px;'
            'columns:2;column-gap:18px;font-size:14px;line-height:1.9">%s</ul></div>' % items)


def main():
    mids = [int(a) for a in sys.argv[1:] if a.isdigit()]
    c = sqlite3.connect(DB)
    done = 0
    for mid in mids:
        m = c.execute('SELECT team_a_id, team_b_id FROM matches WHERE id=?', (mid,)).fetchone()
        if not m:
            continue
        path = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
        if not os.path.exists(path):
            print('no page for %d' % mid)
            continue
        s = open(path, encoding='utf-8').read()
        s = re.sub(re.escape(MARK) + r'.*?(?=<p><b>مكان المباراة|</div></div><div class=\'post-bottom\')', '', s, flags=re.S)
        b = block(c, mid, m[0]) + block(c, mid, m[1])
        if not b:
            print('no roster rows for %d' % mid)
            continue
        anchor = re.search(r'<p><b>مكان المباراة:</b>.*?</p>', s, re.S) or re.search(r'<p>البطولة:.*?</p>', s, re.S)
        if not anchor:
            print('no anchor on %d' % mid)
            continue
        s = s[:anchor.end()] + MARK + b + s[anchor.end():]
        open(path, 'w', encoding='utf-8').write(s)
        done += 1
    print('match_roster_block: %d match pages updated' % done)


if __name__ == '__main__':
    main()
