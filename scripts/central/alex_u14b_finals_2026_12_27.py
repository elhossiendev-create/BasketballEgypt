# -*- coding: utf-8 -*-
"""Alexandria Zone Finals U14 boys — the two official EBF box sheets of Sunday 27 Dec 2026.

Sources (the sheets the owner sent, via Main 27 Dec 2026):
  Game No. 1, start 13:12 — Alexandria Sporting Club 50 - 82 Smouha Sporting Club
     quarters 13-17, 9-22, 21-28, 7-15 (the printed per-quarter line; the Q1..Q4 columns are cumulative)
  Game No. 8, start 12:56 — Olympic Sporting Club 27 - 70 Ittihad Sporting Club
     quarters 9-17, 5-16, 12-23, 1-14

Both land in stage 324 («المراكز من الأول إلى الرابع»). No player rows are written: U14 names stay
private (owner rule). Idempotent: keyed by stage + date + the two teams.

Usage: alex_u14b_finals_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 2, 324
DATE = '2026-12-27'
SPORTING, SMOUHA, OLYMPIC, ITTIHAD = 33, 39, 40, 44
GAMES = [
    dict(game_no=1, a=SPORTING, b=SMOUHA, sa=50, sb=82, tm='13:12', dur='02:06',
         qa=(13, 9, 21, 7), qb=(17, 22, 28, 15), pota=13, potb=32, rep='Sun 27 Dec 2026 15:45'),
    dict(game_no=8, a=OLYMPIC, b=ITTIHAD, sa=27, sb=70, tm='12:56', dur='01:22',
         qa=(9, 5, 12, 1), qb=(17, 16, 23, 14), pota=14, potb=28, rep='Sun 27 Dec 2026 15:30'),
]


def main():
    c = sqlite3.connect(DB)
    out = []
    for g in GAMES:
        for qa, qb, sa, sb in ((g['qa'], g['qb'], g['sa'], g['sb']),):
            assert sum(qa) == sa and sum(qb) == sb, (g['game_no'], sum(qa), sa, sum(qb), sb)
        row = c.execute('select id from matches where stage_id=? and match_date=? and '
                        '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                        (STAGE, DATE, g['a'], g['b'], g['b'], g['a'])).fetchone()
        if row:
            mid = row[0]
            c.execute('update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=?, status=?, '
                      'match_time=? where id=?',
                      (g['a'], g['b'], g['sa'], g['sb'], 'finished', g['tm'], mid))
            state = 'updated'
        else:
            cur = c.execute('insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,'
                            'team_b_id,score_a,score_b,status) values(?,?,?,?,?,?,?,?,?)',
                            (TOUR, STAGE, DATE, g['tm'], g['a'], g['b'], g['sa'], g['sb'], 'finished'))
            mid = cur.lastrowid
            state = 'inserted'
        for tid, qs, pot in ((g['a'], g['qa'], g['pota']), (g['b'], g['qb'], g['potb'])):
            c.execute('insert or replace into box_team_stats(match_id,team_id,q1,q2,q3,q4,pot) '
                      'values(?,?,?,?,?,?,?)', (mid, tid) + tuple(qs) + (pot,))
        c.execute('create table if not exists box_match_meta(match_id integer primary key, game_no integer, '
                  'sheet_competition text, attendance integer, duration text, report_generated text, '
                  'crew_chief text, umpires text, venue_note text, lead_changes integer, times_tied integer, '
                  'source_note text)')
        c.execute('insert or replace into box_match_meta(match_id,game_no,sheet_competition,attendance,duration,'
                  'report_generated,source_note) values(?,?,?,?,?,?,?)',
                  (mid, g['game_no'], 'Alex Zone Finals - U14 Boys', 20, g['dur'], g['rep'],
                   'كشف EBF الرسمي (FIBA Box Score) — وصل من المستخدم 27 ديسمبر 2026'))
        out.append('match %d %s (game %d)' % (mid, state, g['game_no']))
    c.commit()
    print('alex u14 boys finals: ' + '; '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
