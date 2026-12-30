# -*- coding: utf-8 -*-
"""Alexandria U18 girls finals — Olympic 62-71 Sporting, the official FIBA box score (Game 9).

Source: the FIBA Box Score sheet the site owner sent (Alex Zone (U18 Women) Finals, Tue 29 Dec 2026,
start 13:06, Game No 9). Numbers transcribed row by row; the only things computed are the checks.
The match is created in tournament 12 / stage 236 (الدور النهائي) — it was not in the database.
Idempotent: the match is found by (tournament, stage, teams, date) and its box rows are replaced.

Usage: alex_u18g_olympic_sporting_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE, OLYMPIC, SPORTING = 12, 236, 160, 164
DATE, TIME, VENUE = '2026-12-29', '13:06', 159      # 159 = صالة سبورتنج
NOTE = ('المصدر: كشف إحصاء رسمي (FIBA Box Score) — Alex Zone (U18 Women) Finals، Game 9، '
        'الثلاثاء ٢٩ ديسمبر ٢٠٢٦، بداية ١٣:٠٦. أرسله صاحب الموقع ٣١ ديسمبر ٢٠٢٦؛ '
        'كل رقم منقول من الكشف كما هو.')

# jersey, name, starter, captain, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
# orb, drb, trb, ast, tov, st, blk, pf, fd, plus_minus, eff, pts
OSC = [
    ('00', 'Malak Ramadan', 0, 0, '32:45', 6, 14, 6, 13, 0, 1, 7, 9, 3, 7, 10, 3, 3, 3, 1, 2, 8, -5, 23, 19),
    ('0', 'Loujine Ahmed', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('2', 'Joumana Mostafa', 0, 0, '31:56', 3, 10, 3, 5, 0, 5, 3, 7, 0, 8, 8, 3, 5, 3, 0, 3, 4, 6, 7, 9),
    ('3', 'Hnin Mhammed', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('6', 'Rehana Salah', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('7', 'Sama Mohamed', 0, 0, '14:32', 1, 3, 1, 3, 0, 0, 3, 4, 1, 1, 2, 0, 2, 0, 0, 5, 2, -2, 2, 5),
    ('8', 'Jana Hany', 0, 1, '18:33', 0, 7, 0, 4, 0, 3, 0, 0, 0, 1, 1, 1, 1, 2, 0, 1, 0, -16, -4, 0),
    ('9', 'Nesma Abd-Elazim', 0, 0, '32:47', 3, 10, 2, 5, 1, 5, 1, 2, 2, 3, 5, 2, 5, 3, 0, 4, 0, 0, 5, 8),
    ('12', 'Kenzy Sherif', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('23', 'Mariam Ahmed', 0, 0, '04:00', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -4, 0, 0),
    ('77', 'Lamar Alwa', 0, 0, '30:32', 3, 6, 3, 5, 0, 1, 3, 4, 4, 5, 9, 0, 6, 0, 0, 4, 2, -20, 8, 9),
    ('99', 'Loujine Mohamed', 0, 0, '34:56', 3, 11, 2, 6, 1, 5, 5, 8, 0, 3, 3, 2, 4, 4, 0, 4, 7, -4, 6, 12),
]
ASC = [
    ('5', 'Jana El-Menshawy', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('14', 'Khadija Gadallah', 0, 0, '36:04', 5, 13, 4, 7, 1, 6, 4, 6, 4, 6, 10, 0, 5, 1, 0, 1, 5, 11, 11, 15),
    ('17', 'Karma Amr', 0, 0, '18:04', 2, 2, 2, 2, 0, 0, 2, 3, 2, 1, 3, 0, 2, 0, 0, 3, 1, 9, 6, 6),
    ('18', 'Khadija Mlli', 0, 0, '13:10', 0, 2, 0, 1, 0, 1, 2, 2, 0, 2, 2, 2, 4, 2, 0, 0, 2, 9, 2, 2),
    ('21', 'Khadija Mohamed', 0, 0, '07:43', 1, 2, 1, 2, 0, 0, 0, 0, 2, 0, 2, 0, 1, 0, 0, 1, 0, -10, 2, 2),
    ('23', 'Arwa Sherif', 0, 0, '28:06', 3, 13, 1, 7, 2, 6, 1, 2, 2, 3, 5, 2, 3, 5, 0, 2, 1, 22, 7, 9),
    ('24', 'Khadija Salem', 0, 1, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('30', 'Farida Gadallah', 0, 0, '08:45', 0, 2, 0, 1, 0, 1, 3, 9, 0, 3, 3, 1, 1, 2, 1, 4, 5, -14, 1, 3),
    ('32', 'Habiba Sorour', 0, 0, '22:57', 7, 14, 6, 8, 1, 6, 3, 3, 1, 2, 3, 3, 1, 3, 0, 2, 2, 15, 19, 18),
    ('34', 'Alia Hamam', 0, 0, '18:09', 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 4, 1, 4, 0, 1, 4, 0, 8, 2, 0),
    ('38', 'Rawda Osama', 0, 0, '31:36', 4, 14, 3, 9, 1, 5, 3, 7, 2, 7, 9, 3, 2, 2, 1, 5, 7, 8, 11, 12),
    ('84', 'Nour Omar', 0, 0, '15:27', 2, 5, 2, 2, 0, 3, 0, 0, 0, 1, 1, 0, 3, 1, 0, 1, 0, -13, 0, 4),
]

# the sheet's own totals row, as printed
TOTALS = {
    OLYMPIC: dict(fgm=19, fga=61, p2m=17, p2a=41, p3m=2, p3a=20, ftm=22, fta=34,
                  orb=14, drb=30, trb=44, ast=11, tov=27, st=15, blk=1, pf=28, fd=23,
                  plus_minus=-9, eff=52, pts=62),
    SPORTING: dict(fgm=24, fga=67, p2m=19, p2a=39, p3m=5, p3a=28, ftm=18, fta=32,
                   orb=18, drb=31, trb=49, ast=12, tov=28, st=16, blk=3, pf=26, fd=23,
                   plus_minus=9, eff=67, pts=71),
}
TEAM_STATS = {
    OLYMPIC: dict(q1=23, q2=5, q3=18, q4=16),
    SPORTING: dict(q1=14, q2=22, q3=18, q4=17),
}

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def find_match():
    r = c.execute("""select id from matches where tournament_id=? and stage_id=? and team_a_id=?
                     and team_b_id=? and match_date=?""", (TOUR, STAGE, OLYMPIC, SPORTING, DATE)).fetchone()
    return r['id'] if r else None


def check(rows, tid):
    t = TOTALS[tid]
    got = dict(pts=0, fgm=0, fga=0, p2m=0, p2a=0, p3m=0, p3a=0, ftm=0, fta=0, orb=0, drb=0,
               trb=0, ast=0, tov=0, st=0, blk=0, pf=0, fd=0, eff=0)
    for r in rows:
        if r[4] is None:
            continue
        for i, k in enumerate(['fgm', 'fga', 'p2m', 'p2a', 'p3m', 'p3a', 'ftm', 'fta',
                               'orb', 'drb', 'trb', 'ast', 'tov', 'st', 'blk', 'pf', 'fd']):
            got[k] += r[5 + i]
        got['eff'] += r[23]
        got['pts'] += r[24]
    print('  team %d: pts %d (sheet %d) · fg %d/%d (sheet %d/%d) · ft %d/%d (sheet %d/%d) · '
          'reb %d (sheet %d) · eff rows %d (sheet %d)'
          % (tid, got['pts'], t['pts'], got['fgm'], got['fga'], t['fgm'], t['fga'],
             got['ftm'], got['fta'], t['ftm'], t['fta'], got['trb'], t['trb'], got['eff'], t['eff']))
    return got


def main():
    mid = find_match()
    print('match', mid)
    for tid, rows in ((OLYMPIC, OSC), (SPORTING, ASC)):
        check(rows, tid)
    if not APPLY:
        print('dry run, nothing written')
        return
    if mid is None:
        mid = (c.execute('select max(id) from matches').fetchone()[0] or 0) + 1
        c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                     team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,
                     sheet_verified,notes) values(?,?,?,NULL,?,?,?,?,?,?,?,'finished',0,0,1,1,?)""",
                  (mid, TOUR, STAGE, DATE, TIME, VENUE, OLYMPIC, SPORTING, 62, 71, NOTE))
        print('created match', mid)
    else:
        c.execute("""update matches set match_date=?, match_time=?, venue_id=?, score_a=62, score_b=71,
                     status='finished', is_walkover=0, result_missing=0, sheet_verified=1, notes=?
                     where id=?""", (DATE, TIME, VENUE, NOTE, mid))
        print('updated match', mid)
    c.execute('delete from box_scores where match_id=?', (mid,))
    c.execute('delete from box_team_stats where match_id=?', (mid,))
    c.execute('delete from box_match_meta where match_id=?', (mid,))
    for tid, rows in ((OLYMPIC, OSC), (SPORTING, ASC)):
        for _i, row in enumerate(rows):
            (jersey, name, starter, captain, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
             orb, drb, trb, ast, tov, st, blk, pf, fd, pm, eff, pts) = row
            dnp = 1 if minutes is None else 0
            c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,jersey,name_en,name_ar,
                         is_starter,is_captain,is_dnp,minutes,fgm,fga,p2m,p2a,p3m,p3a,ftm,fta,orb,drb,trb,
                         ast,tov,st,blk,pf,fd,plus_minus,eff,pts)
                         values(?,?,'player',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (mid, tid, _i + 1, jersey, name, name,
                       starter, captain, dnp, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
                       orb, drb, trb, ast, tov, st, blk, pf, fd, pm, eff, pts))
        t = TOTALS[tid]
        c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,name_ar,is_starter,is_captain,
                     is_dnp,fgm,fga,p2m,p2a,p3m,p3a,ftm,fta,orb,drb,trb,ast,tov,st,blk,pf,fd,plus_minus,eff,pts)
                     values(?,?,'totals',999,'المجموع',0,0,0,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (mid, tid, t['fgm'], t['fga'], t['p2m'], t['p2a'], t['p3m'], t['p3a'], t['ftm'],
                   t['fta'], t['orb'], t['drb'], t['trb'], t['ast'], t['tov'], t['st'], t['blk'],
                   t['pf'], t['fd'], t['plus_minus'], t['eff'], t['pts']))
        s = TEAM_STATS[tid]
        c.execute("""insert into box_team_stats(match_id,team_id,q1,q2,q3,q4)
                     values(?,?,?,?,?,?)""", (mid, tid, s['q1'], s['q2'], s['q3'], s['q4']))
    c.execute("""insert into box_match_meta(match_id,game_no,sheet_competition,duration,report_generated,
                 venue_note,source_note) values(?,9,'Alex Zone (U18 Women) - Finals','02:04','2026-12-29 16:11',
                 'Sporting',?)""", (mid, NOTE))
    c.commit()
    print('written — match', mid)


main()
