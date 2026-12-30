# -*- coding: utf-8 -*-
"""Alexandria U14 boys finals — the two official FIBA box scores with player rows.

Owner approved publishing the under-14 names for these two matches only (via Main, 30 Dec 2026).
Every number is transcribed from the two sheets; nothing is computed except the checks printed.
Rows are keyed by (match, team, jersey) so a re-run replaces rather than duplicates.

match 5938 = Olympic 71-66 Alexandria Sporting   (Game 11)
match 5941 = Smouha 70-77 Ittihad                 (Game 12)

Usage: alex_u14b_finals_boxscores_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
OLYMPIC, SPORTING, SMOUHA, ITTIHAD = 40, 33, 39, 44

# jersey, name, starter, min, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta, orb, drb, trb, ast, tov, st, blk, pf, fd, pm, eff, pts
OSC = [
    ('00', 'Seif Hossam', 0, '30:00', 5, 15, 4, 13, 1, 2, 1, 8, 7, 8, 15, 1, 5, 5, 0, 2, 4, 15, 11, 12),
    ('4', 'Younis Yasser', 0, '30:00', 1, 5, 0, 1, 1, 4, 1, 2, 1, 1, 2, 2, 5, 2, 0, 0, 1, 15, 0, 4),
    ('10', 'Moez Ahmed', 1, '10:00', 1, 2, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 2, 0, 0, 2, 0, -13, 0, 2),
    ('19', 'Eyad Amer', 1, '20:00', 1, 4, 0, 3, 1, 1, 3, 6, 1, 3, 4, 4, 2, 1, 0, 3, 6, -4, 7, 6),
    ('23', 'Ali Hossam', 0, '25:35', 2, 12, 2, 8, 0, 4, 5, 8, 1, 0, 1, 2, 2, 0, 0, 5, 4, 18, -3, 9),
    ('24', 'Moez Mahmoud', 1, '10:00', 2, 4, 2, 4, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, -13, 1, 4),
    ('30', 'Ahmed Mohamed', 1, '27:50', 4, 10, 4, 8, 0, 2, 1, 2, 4, 6, 10, 1, 1, 0, 2, 0, 1, -7, 14, 9),
    ('77', 'Malek Ismail', 1, '10:00', 2, 3, 1, 1, 1, 2, 6, 8, 0, 1, 1, 1, 6, 0, 1, 2, 3, -10, 5, 11),
    ('88', 'Abdelrhman Ahmed', 0, '12:21', 2, 4, 2, 4, 0, 0, 1, 2, 3, 8, 11, 0, 2, 2, 0, 4, 2, 12, 13, 5),
    ('99', 'Abdelrhman Hassan', 0, '24:14', 2, 4, 2, 4, 0, 0, 5, 10, 4, 4, 8, 3, 7, 2, 0, 0, 4, 12, 8, 9),
]
ASC = [
    ('0', 'Youssef Mohamed', 0, '24:02', 2, 11, 2, 10, 0, 1, 0, 0, 3, 2, 5, 3, 7, 2, 0, 2, 1, -12, -2, 4),
    ('1', 'Abdelrhman Ahmed', 1, '23:29', 4, 11, 2, 5, 2, 6, 2, 3, 0, 0, 0, 3, 2, 2, 0, 4, 0, 3, 7, 12),
    ('3', 'Ismail Assem', 0, '06:28', 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, -9, -4, 0),
    ('4', 'Ali Amr', 1, '26:03', 4, 8, 3, 7, 1, 1, 1, 6, 1, 1, 2, 3, 2, 4, 0, 2, 2, 8, 8, 10),
    ('12', 'Bilal Ismail', 1, '27:30', 8, 18, 8, 15, 0, 3, 2, 7, 4, 4, 8, 1, 2, 6, 0, 5, 6, 8, 16, 18),
    ('14', 'Omar Yamen', 0, '14:16', 0, 4, 0, 4, 0, 0, 0, 0, 5, 2, 7, 0, 0, 4, 1, 2, 2, -10, 8, 0),
    ('29', 'Ali Wael', 0, '10:03', 2, 6, 2, 5, 0, 1, 0, 2, 0, 4, 4, 0, 1, 2, 0, 3, 1, -16, 3, 4),
    ('32', 'Seif Fekry', 1, '25:51', 2, 5, 2, 4, 0, 1, 0, 2, 1, 4, 5, 0, 2, 1, 1, 3, 1, 11, 4, 4),
    ('33', 'Seif Mohamed', 0, '10:00', 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 2, 0, 1, 1, 2),
    ('34', 'Zouhier Hany', 0, '12:25', 1, 5, 1, 4, 0, 1, 3, 4, 1, 2, 3, 0, 2, 3, 0, 0, 2, -16, 4, 5),
    ('77', 'Hamza Hossam', 1, '19:52', 3, 6, 3, 6, 0, 0, 1, 4, 3, 3, 6, 3, 1, 2, 0, 3, 4, 7, 11, 7),
]
SSC = [
    ('0', 'Ahmed Samir', 1, '10:00', 0, 3, 0, 2, 0, 1, 0, 0, 1, 4, 5, 1, 2, 1, 0, 1, 0, 8, 2, 0),
    ('1', 'Mohamed Mostafa', 0, '30:00', 3, 11, 2, 7, 1, 4, 3, 6, 2, 3, 5, 5, 0, 3, 0, 3, 3, -15, 12, 10),
    ('4', 'Kareem Asfoury', 1, '26:23', 4, 12, 2, 7, 2, 5, 1, 2, 0, 0, 0, 1, 3, 3, 0, 0, 0, 10, 3, 11),
    ('6', 'Ramez Ahmed', 1, '13:37', 2, 4, 2, 3, 0, 1, 0, 0, 0, 1, 1, 2, 0, 3, 0, 1, 0, 1, 8, 4),
    ('7', 'Yassin Ahmed', 0, '10:00', 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3, 0, 3, 0, 0, 0, 4, -10, 0, 0),
    ('11', 'Hamza Mostafa', 0, '30:00', 3, 9, 2, 8, 1, 1, 5, 8, 0, 7, 7, 0, 5, 2, 0, 2, 4, -15, 7, 12),
    ('22', 'Nour Rl-Din Ahmed', 0, '10:00', 0, 2, 0, 2, 0, 0, 3, 4, 3, 1, 4, 0, 0, 0, 0, 0, 1, -10, 4, 3),
    ('23', 'Yahia Mbtaz', 1, '10:00', 0, 1, 0, 0, 0, 1, 0, 2, 1, 0, 1, 1, 1, 0, 0, 1, 1, 8, -2, 0),
    ('34', 'Malek Mohamed', 0, '30:00', 3, 13, 3, 11, 0, 2, 4, 7, 3, 2, 5, 2, 2, 2, 1, 1, 3, -15, 5, 10),
    ('66', 'Nader Islam', 1, '30:00', 6, 13, 4, 8, 2, 5, 6, 14, 2, 6, 8, 0, 5, 0, 2, 2, 4, 3, 10, 20),
]
ISC = [
    ('0', 'Moez El-Gohary', 0, '28:32', 5, 16, 2, 7, 3, 9, 3, 6, 3, 2, 5, 5, 0, 0, 0, 2, 2, 12, 12, 16),
    ('1', 'Omar Ibrahim', 1, '30:00', 3, 10, 2, 7, 1, 3, 4, 8, 4, 6, 10, 0, 4, 0, 3, 1, 1, -3, 9, 11),
    ('2', 'Yahia Refaat', 1, '10:00', 0, 1, 0, 0, 0, 1, 1, 2, 0, 1, 1, 1, 1, 0, 0, 0, 0, -8, -1, 1),
    ('3', 'Eyad Mansour', 0, '10:00', 0, 0, 0, 0, 0, 0, 2, 4, 1, 3, 4, 1, 0, 1, 0, 2, 2, 10, 6, 2),
    ('5', 'Youssif Mohamed', 0, '30:00', 7, 13, 7, 12, 0, 1, 4, 11, 6, 7, 13, 0, 5, 1, 2, 1, 4, 15, 16, 18),
    ('7', 'Malek Morad', 1, '30:00', 5, 12, 2, 7, 3, 5, 3, 3, 0, 3, 3, 5, 5, 6, 0, 1, 4, -3, 18, 16),
    ('8', 'Malek Abdullah', 1, '10:00', 2, 5, 2, 5, 0, 0, 2, 4, 2, 2, 4, 1, 1, 1, 0, 4, 0, -8, 6, 6),
    ('11', 'Eyad Hassan', 0, '10:00', 0, 2, 0, 2, 0, 0, 0, 0, 0, 1, 1, 2, 0, 0, 0, 0, 0, 10, 1, 0),
    ('14', 'Omar Mahmoud', 1, '17:09', 1, 6, 1, 5, 0, 1, 0, 0, 1, 3, 4, 1, 2, 1, 0, 1, 1, 0, 1, 2),
    ('30', 'Malek Mahmoud', 0, '24:19', 2, 7, 1, 3, 1, 4, 0, 2, 1, 1, 2, 6, 5, 3, 0, 5, 1, 10, 4, 5),
]

GAMES = [(5938, OLYMPIC, OSC), (5938, SPORTING, ASC), (5941, SMOUHA, SSC), (5941, ITTIHAD, ISC)]

c = sqlite3.connect(DB)
for mid, tid, rows in GAMES:
    print('match %d team %d: %d players, points %d' % (mid, tid, len(rows), sum(r[23] for r in rows)))
    if not APPLY:
        continue
    c.execute("delete from box_scores where match_id=? and team_id=? and row_type='player'", (mid, tid))
    for (jersey, name, starter, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
         orb, drb, trb, ast, tov, st, blk, pf, fd, pm, eff, pts) in rows:
        c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,jersey,name_en,name_ar,is_starter,is_captain,
                     is_dnp,minutes,fgm,fga,p2m,p2a,p3m,p3a,ftm,fta,orb,drb,trb,ast,tov,st,blk,pf,fd,plus_minus,eff,pts)
                     values(?,?,'player',?,?,?,?,?,0,0,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (mid, tid, int(jersey) if jersey.isdigit() else 999, jersey, name, name, starter, minutes,
                   fgm, fga, p2m, p2a, p3m, p3a, ftm, fta, orb, drb, trb, ast, tov, st, blk, pf, fd, pm, eff, pts))
if APPLY:
    c.commit()
    print('written')
else:
    print('dry run, nothing written')
