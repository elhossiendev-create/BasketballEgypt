# -*- coding: utf-8 -*-
"""Alexandria U14 boys finals — the official committee sheet (14اولاد.xlsx, tab «النهائيات»),
read-only source, checked against our DB on 30 Dec 2026.

The sheet holds two round-robins of the 1-4 placement:
  round 1: 22 Dec الاتحاد 97-60 الاوليمبى | 22 Dec سموحة 83-34 سبورتنج
           23 Dec الاوليمبى 27-77 سموحة      | 23 Dec سبورتنج 43-71 الاتحاد
           24 Dec سبورتنج 65-62 الاوليمبى    | 24 Dec الاتحاد 79-75 سموحة
  round 2: 27 Dec الاوليمبى 27-70 الاتحاد   | 27 Dec سبورتنج 50-82 سموحة
           28 Dec سموحة 100-62 الاوليمبى     | 28 Dec الاتحاد 82-54 سبورتنج
           29 Dec الاوليمبى 71-66 سبورتنج    | 29 Dec سموحة 70-77 الاتحاد

What this script fixes in our DB:
  * 5813 (23 Dec) gets its result 27-77
  * 5815 was the 24 Dec fixture الاتحاد × سموحة: it is put back to that date/teams/score (79-75);
    the box totals that were attached to it belong to the 29 Dec game, so they move to the new row
  * the 28 Dec pair and the 29 Dec سموحة × الاتحاد game are added when missing
Idempotent, keyed by stage + date + the two teams.

Usage: alex_u14b_finals_sheet_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 2, 324
SPORTING, SMOUHA, OLYMPIC, ITTIHAD = 33, 39, 40, 44
SRC = 'شيت لجنة الإسكندرية الرسمي (14اولاد.xlsx — تاب «النهائيات»)، قراءة فقط ٣٠ ديسمبر ٢٠٢٦'

# (date, team_a, score_a, team_b, score_b)
GAMES = [
    ('2026-12-23', OLYMPIC, 27, SMOUHA, 77),
    ('2026-12-23', SPORTING, 43, ITTIHAD, 71),
    ('2026-12-24', ITTIHAD, 79, SMOUHA, 75),
    ('2026-12-28', SMOUHA, 100, OLYMPIC, 62),
    ('2026-12-28', ITTIHAD, 82, SPORTING, 54),
    ('2026-12-29', SMOUHA, 70, ITTIHAD, 77),
]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def find(date, a, b):
    return c.execute("""select id,match_date,team_a_id,team_b_id,score_a,score_b,status from matches
                        where stage_id=? and match_date=?
                          and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                     (STAGE, date, a, b, b, a)).fetchall()


# 1) 5815 back to its own 24 Dec fixture
r = c.execute('select id,match_date,team_a_id,team_b_id,score_a,score_b from matches where id=5815').fetchone()
if r and (r['match_date'] != '2026-12-24' or r['team_a_id'] != ITTIHAD):
    print('5815 restored to 24 Dec الاتحاد × سموحة 79-75 (was %s %s-%s %s)' % (r['match_date'], r['team_a_id'], r['score_a'], r['team_b_id']))
    if APPLY:
        c.execute("update matches set match_date='2026-12-24',team_a_id=?,team_b_id=?,score_a=79,score_b=75,"
                  "status='finished',match_time=NULL where id=5815", (ITTIHAD, SMOUHA))
        # the totals stored on it are the 29 Dec game's numbers: park them, they are re-attached below
        c.execute("update box_scores set match_id=-5815 where match_id=5815")
        c.execute("update box_match_meta set match_id=-5815 where match_id=5815")

for date, a, sa, b, sb in GAMES:
    rows = find(date, a, b)
    if rows:
        row = rows[0]
        if row['score_a'] is None:
            print('FILL %s %d-%d on match %d' % (date, sa, sb, row['id']))
            if APPLY:
                c.execute("update matches set team_a_id=?,team_b_id=?,score_a=?,score_b=?,status='finished' where id=?",
                          (a, b, sa, sb, row['id']))
            continue
        same = (row['score_a'], row['score_b']) == (sa, sb) or (row['score_a'], row['score_b']) == (sb, sa)
        print('%s %d-%d already stored as match %d (%s-%s)%s'
              % (date, sa, sb, row['id'], row['score_a'], row['score_b'], '' if same else '  CONFLICT'))
        continue
    print('ADD %s %d-%d' % (date, sa, sb))
    if APPLY:
        mid = c.execute("""insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,
                           score_a,score_b,status,is_walkover,result_missing,version,notes)
                           values(?,?,?,?,?,?,?,'finished',0,0,1,?)""",
                        (TOUR, STAGE, date, a, b, sa, sb, SRC)).lastrowid
        print('  new match', mid)
        if date == '2026-12-29':
            c.execute("update box_scores set match_id=? where match_id=-5815", (mid,))
            c.execute("update box_match_meta set match_id=? where match_id=-5815", (mid,))

if APPLY:
    c.commit()

for r in c.execute("""select m.id,m.match_date,ta.name_ar a,m.score_a,m.score_b,tb.name_ar b,m.status
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      where m.stage_id=? order by m.match_date,m.id""", (STAGE,)):
    print(' ', r['id'], r['match_date'], r['a'], r['score_a'], '-', r['score_b'], r['b'], r['status'])
