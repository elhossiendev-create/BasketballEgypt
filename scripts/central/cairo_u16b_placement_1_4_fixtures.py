# -*- coding: utf-8 -*-
"""Cairo U16 boys (ناشئين تحت ١٦) — placement 1-4, the two fixtures of Sunday 27 Dec 2026.

Source: the Cairo region finals poster the owner sent (via Main, 27 Dec 2026): Al Ahly × Zohour at
2:00 PM and Petrojet × Gezira at 4:00 PM, both at Misr Petroleum club hall. The poster carries no
scores, so the two rows are recorded as scheduled fixtures only — a result is never filled in here.

Stage 318 («تحديد المراكز من الأول إلى الرابع») already holds the 24 Dec semi-finals, so the two
games land in the same stage; the team rows are the (أ) records the stage already uses.

Idempotent: keyed by tournament + stage + date + the two teams. Usage: cairo_u16b_placement_1_4_fixtures.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 5, 318
DATE = '2026-12-27'
VENUE = 16          # مصر للبترول — the hall the poster names
AHLY, ZOHOUR = 101, 107
PETROJET, GEZIRA = 106, 102
FIXTURES = [(AHLY, ZOHOUR, '14:00'), (PETROJET, GEZIRA, '16:00')]


def main():
    c = sqlite3.connect(DB)
    out = []
    for a, b, tm in FIXTURES:
        row = c.execute('select id,status from matches where tournament_id=? and stage_id=? and match_date=? '
                        'and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                        (TOUR, STAGE, DATE, a, b, b, a)).fetchone()
        if row:
            mid, st = row
            c.execute('update matches set match_time=?, venue_id=? where id=?', (tm, VENUE, mid))
            out.append('match %d exists (%s)' % (mid, st))
        else:
            cur = c.execute('insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,'
                            'team_b_id,status) values(?,?,?,?,?,?,?,?)',
                            (TOUR, STAGE, DATE, tm, VENUE, a, b, 'scheduled'))
            out.append('match %d inserted' % cur.lastrowid)
    c.commit()
    print('cairo u16 boys placement 1-4: ' + '; '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
