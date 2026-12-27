# -*- coding: utf-8 -*-
"""دوري المرتبط ناشئات تحت 16 — الدور النهائي، اللقاء الأول (26 ديسمبر 2026).

Source: the club's post the owner forwarded (via Main, 27 Dec 2026): Al Ahly 72-56 Sporting,
26 Dec 2026, 6:00 PM, Dr Hassan Moustafa hall, and the post calls it «أولي لقاءات نهائي دوري
المرتبط». The final is decided over four games, so this row is game 1 of the series only:
no champion row, no crowning news, no badge.

Idempotent: the stage is created once and the match is created once (keyed by tournament + date +
the two teams), so a re-run changes nothing.

Usage: murtabit_u16g_final_2026_12_26.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR = 88
STAGE = 'الدور النهائي'
DATE, TIME = '2026-12-26', '18:00'
VENUE = 99                      # الصالة الرئيسية بمجمع صالات الدكتور حسن مصطفى
AHLY, SPORTING = 510, 509
SA, SB = 72, 56
ROUND_AR, ROUND_EN = 'اللقاء الأول', 'Final - game 1'


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select id from stages where tournament_id=? and name_ar=?', (TOUR, STAGE)).fetchone()
    if row:
        sid = row[0]
    else:
        ordinal = c.execute('select coalesce(max(ordinal),0)+1 from stages where tournament_id=?', (TOUR,)).fetchone()[0]
        cur = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) "
                        "values(?,?,?,0,'knockout')", (TOUR, STAGE, ordinal))
        sid = cur.lastrowid
    m = c.execute('select id from matches where tournament_id=? and match_date=? and '
                  '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                  (TOUR, DATE, AHLY, SPORTING, SPORTING, AHLY)).fetchone()
    if m:
        mid = m[0]
        c.execute('update matches set stage_id=?, team_a_id=?, team_b_id=?, score_a=?, score_b=?, status=?, '
                  'match_time=?, venue_id=?, round_no=1, round_ar=?, round_en=? where id=?',
                  (sid, AHLY, SPORTING, SA, SB, 'finished', TIME, VENUE, ROUND_AR, ROUND_EN, mid))
        state = 'updated'
    else:
        cur = c.execute('insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,'
                        'team_b_id,score_a,score_b,status,round_no,round_ar,round_en) '
                        'values(?,?,?,?,?,?,?,?,?,?,1,?,?)',
                        (TOUR, sid, DATE, TIME, VENUE, AHLY, SPORTING, SA, SB, 'finished', ROUND_AR, ROUND_EN))
        mid = cur.lastrowid
        state = 'inserted'
    c.commit()
    print('murtabit u16 girls final: stage %d, match %d %s' % (sid, mid, state))
    return 0


if __name__ == '__main__':
    sys.exit(main())
