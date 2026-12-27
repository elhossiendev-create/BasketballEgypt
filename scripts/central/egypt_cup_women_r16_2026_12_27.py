# -*- coding: utf-8 -*-
"""كأس مصر سيدات — دور الـ16: ماتش الأحد 27 ديسمبر 2026 (سموحة × البنك الأهلي).

Source: the federation's «مباراة اليوم» post the owner forwarded (via Main, 27 Dec 2026). The post
carries no tip-off time and no hall, so the row is dated only — no time and no venue are invented —
and no score is written: the game is still to be played.

The two clubs already exist as senior women's rows (Smouha 497, National Bank 492, both in the
Murtabit women's league); they are registered to this cup rather than duplicated, so no new team row
is created (owner rule: never create a team without asking).

Idempotent: keyed by tournament + stage + date + the two teams.
Usage: egypt_cup_women_r16_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 139, 329
DATE = '2026-12-27'
SMOUHA, NBE = 497, 492


def main():
    c = sqlite3.connect(DB)
    for tid in (SMOUHA, NBE):
        c.execute('insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)', (TOUR, tid))
    row = c.execute('select id,status from matches where tournament_id=? and stage_id=? and match_date=? and '
                    '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                    (TOUR, STAGE, DATE, SMOUHA, NBE, NBE, SMOUHA)).fetchone()
    if row:
        print('egypt cup women r16: match %d already there (%s)' % (row[0], row[1]))
        c.commit()
        return 0
    cur = c.execute('insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,status) '
                    'values(?,?,?,?,?,?)', (TOUR, STAGE, DATE, SMOUHA, NBE, 'scheduled'))
    c.commit()
    print('egypt cup women r16: match %d inserted' % cur.lastrowid)
    return 0


if __name__ == '__main__':
    sys.exit(main())
