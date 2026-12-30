# -*- coding: utf-8 -*-
"""Alexandria Zone Finals U14 boys — the two official EBF box sheets of Monday 29 Dec 2026
(owner via Main, 30 Dec 2026), plus the final standings the owner confirmed.

Game 11 — Olympic Sporting Club 71 - 66 Alexandria Sporting Club (ASC), at Olympic Sporting Club
  Olympic: FG 22/63, 3P 4/16, FT 23/46, rebounds 57, assists 15, EF 71
  ASC    : FG 27/76, 3P 3/14, FT  9/28, rebounds 47, assists 13, EF 66
Game 12 — Smouha Sporting Club 70 - 77 Ittihad Sporting Club, at Smouha Sporting Club
  Smouha : FG 21/68, 3P 6/20, FT 22/43, rebounds 42, assists 14, EF 70
  Ittihad: FG 25/72, 3P 8/24, FT 19/40, rebounds 56, assists 21, EF 77

No quarters and no player rows: the owner's sheet summary carries team totals only, and U14
player names stay private. Missing cells are left NULL, never guessed. Idempotent.

Usage: alex_u14b_finals_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 2, 324
DATE = '2026-12-29'
SPORTING, SMOUHA, OLYMPIC, ITTIHAD = 33, 39, 40, 44
SRC = ('كشف FIBA الرسمي (تجميع الفريق) — نهائيات الإسكندرية تحت ١٤ أولاد ٢٩ ديسمبر ٢٠٢٦، '
       'وصله المستخدم عبر Main ٣٠ ديسمبر ٢٠٢٦')
GAMES = [
    dict(game_no=11, a=OLYMPIC, b=SPORTING, sa=71, sb=66, tm=None, venue=None,
         fgm=(22, 27), fga=(63, 76), p3m=(4, 3), p3a=(16, 14), ftm=(23, 9), fta=(46, 28),
         trb=(57, 47), ast=(15, 13), eff=(71, 66)),
    dict(game_no=12, a=SMOUHA, b=ITTIHAD, sa=70, sb=77, tm=None, venue=None,
         fgm=(21, 25), fga=(68, 72), p3m=(6, 8), p3a=(20, 24), ftm=(22, 19), fta=(43, 40),
         trb=(42, 56), ast=(14, 21), eff=(70, 77)),
]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
out = []
for g in GAMES:
    row = c.execute('select id,score_a,score_b,status from matches where stage_id=? and match_date=? and '
                    '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                    (STAGE, DATE, g['a'], g['b'], g['b'], g['a'])).fetchone()
    if not row:
        # game 12 was already in the DB as the 24 Dec fixture of the same two teams
        row = c.execute('select id,score_a,score_b,status from matches where stage_id=? and status!=\'finished\' and '
                        '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                        (STAGE, g['a'], g['b'], g['b'], g['a'])).fetchone()
    if row:
        mid = row['id']
        print('match %d: %s-%s -> %d-%d' % (mid, row['score_a'], row['score_b'], g['sa'], g['sb']))
        if APPLY:
            c.execute("""update matches set match_date=?,team_a_id=?,team_b_id=?,score_a=?,score_b=?,
                         status='finished',match_time=coalesce(?,match_time),venue_id=coalesce(?,venue_id)
                         where id=?""", (DATE, g['a'], g['b'], g['sa'], g['sb'], g['tm'], g['venue'], mid))
    else:
        print('ADD game %d %d-%d' % (g['game_no'], g['sa'], g['sb']))
        mid = None
        if APPLY:
            mid = c.execute("""insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,
                               team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,notes)
                               values(?,?,?,?,?,?,?,?,?,'finished',0,0,1,?)""",
                            (TOUR, STAGE, DATE, g['tm'], g['venue'], g['a'], g['b'], g['sa'], g['sb'], SRC)).lastrowid
            print('  new match', mid)
    if not APPLY:
        continue
    for i, tid in enumerate((g['a'], g['b'])):
        c.execute("""insert or replace into box_scores(match_id,team_id,row_type,sort_order,name_ar,
                     fgm,fga,p3m,p3a,ftm,fta,trb,ast,eff,pts)
                     values(?,?,'totals',999,'المجموع',?,?,?,?,?,?,?,?,?,?)""",
                  (mid, tid, g['fgm'][i], g['fga'][i], g['p3m'][i], g['p3a'][i], g['ftm'][i], g['fta'][i],
                   g['trb'][i], g['ast'][i], g['eff'][i], (g['sa'], g['sb'])[i]))
    c.execute("""insert or replace into box_match_meta(match_id,game_no,sheet_competition,source_note)
                 values(?,?,?,?)""", (mid, g['game_no'], 'Alex Zone Finals - U14 Boys', SRC))
    out.append('match %d game %d' % (mid, g['game_no']))

if APPLY:
    c.commit()
    print('; '.join(out))
else:
    print('dry run, nothing written')
