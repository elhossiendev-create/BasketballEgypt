# -*- coding: utf-8 -*-
"""Giza region U18 girls — «تحديد المراكز من الخامس إلى الثامن» fixtures (poster of 27 Dec 2026).

Source: the Giza region sheet the owner sent (via Main, 27 Dec 2026), stamped 2026/12/27. Each date
row of the sheet carries TWO matches (the second one under the first, at 6:30 PM), so the sheet has
six fixtures, not three:
  Tue 29 Dec 2026 · 6 أكتوبر × حدائق الأهرام 17:00 · 6 أكتوبر hall
  Tue 29 Dec 2026 · مصر للتأمين (أ) × نيوجيزة (ب) 18:30 · 6 أكتوبر hall
  Thu 31 Dec 2026 · 6 أكتوبر × نيوجيزة (ب) 17:00 · حدائق الأهرام hall
  Thu 31 Dec 2026 · حدائق الأهرام × مصر للتأمين (أ) 18:30 · حدائق الأهرام hall
  Sat 2 Jan 2027 · نيوجيزة (ب) × حدائق الأهرام 17:00 · نيو جيزة hall
  Sat 2 Jan 2027 · 6 أكتوبر × مصر للتأمين (أ) 18:30 · نيو جيزة hall
No score is written: the sheet is a fixture list.

The stage does not exist yet, so it is created once (has_standings 0 — a placement round robin whose
table is not published). Idempotent: keyed by tournament + date + the two teams.

Usage: giza_u18g_58_fixtures_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR = 42
STAGE_NAME = 'تحديد المراكز من الخامس إلى الثامن'
OCT6, HADAYEK, TAMEEN_A, NEWGIZA_B = 207, 217, 269, 276
V_OCT6, V_HADAYEK, V_NEWGIZA = 79, 91, 85
FIXTURES = [
    ('2026-12-29', OCT6, HADAYEK, '17:00', V_OCT6),
    ('2026-12-29', TAMEEN_A, NEWGIZA_B, '18:30', V_OCT6),
    ('2026-12-31', OCT6, NEWGIZA_B, '17:00', V_HADAYEK),
    ('2026-12-31', HADAYEK, TAMEEN_A, '18:30', V_HADAYEK),
    ('2027-01-02', NEWGIZA_B, HADAYEK, '17:00', V_NEWGIZA),
    ('2027-01-02', OCT6, TAMEEN_A, '18:30', V_NEWGIZA),
]


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select id from stages where tournament_id=? and name_ar=?', (TOUR, STAGE_NAME)).fetchone()
    if row:
        sid = row[0]
    else:
        ordinal = c.execute('select coalesce(max(ordinal),0)+1 from stages where tournament_id=?', (TOUR,)).fetchone()[0]
        sid = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) "
                        "values(?,?,?,0,'knockout')", (TOUR, STAGE_NAME, ordinal)).lastrowid
    added = kept = 0
    for date, a, b, tm, vid in FIXTURES:
        ex = c.execute('select id from matches where tournament_id=? and match_date=? and '
                       '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                       (TOUR, date, a, b, b, a)).fetchone()
        if ex:
            c.execute('update matches set stage_id=?, match_time=?, venue_id=? where id=?', (sid, tm, vid, ex[0]))
            kept += 1
        else:
            c.execute('insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,'
                      'team_b_id,status) values(?,?,?,?,?,?,?,?)',
                      (TOUR, sid, date, tm, vid, a, b, 'scheduled'))
            added += 1
    c.commit()
    print('giza u18 girls 5-8: stage %d, %d added, %d already there' % (sid, added, kept))
    return 0


if __name__ == '__main__':
    sys.exit(main())
