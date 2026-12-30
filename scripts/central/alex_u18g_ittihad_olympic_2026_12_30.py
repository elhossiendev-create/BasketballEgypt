# -*- coding: utf-8 -*-
"""Alexandria U18 girls finals — Ittihad 52-47 Olympic, the official FIBA box score (Game 18).

Source: the FIBA Box Score sheet the site owner sent on 30 Dec 2026
(Alex Zone (U18 Women) - Finals, Ittihad, Mon 28 Dec 2026, start 12:59, Game No 18).
Every number is transcribed from the sheet; the only things computed are the checks printed.
The match is created in the competition's finals stage (t12 / stage 236) if it is not there yet.
Idempotent: the match is found by (tournament, stage, teams, date) and its box rows are replaced.

Usage: alex_u18g_ittihad_olympic_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE, ITTIHAD, OLYMPIC, VENUE = 12, 236, 44, 160, 189
DATE = '2026-12-28'
TIME = '12:59'
NOTE = ('المصدر: كشف إحصاء رسمي (FIBA Box Score) — Alex Zone (U18 Women) Finals، Game 18، '
        'الاثنين ٢٨ ديسمبر ٢٠٢٦، صالة الاتحاد (بداية ١٢:٥٩). أرسله صاحب الموقع ٣٠ ديسمبر ٢٠٢٦؛ '
        'كل رقم منقول من الكشف كما هو.')

# jersey, name, starter, captain, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
# orb, drb, trb, ast, tov, st, blk, pf, fd, plus_minus, eff, pts
ICS = [
    ('2', 'Malak Ahmed', 0, 0, '16:06', 2, 6, 2, 6, 0, 0, 0, 0, 1, 4, 5, 0, 1, 2, 1, 2, 0, 8, 7, 4),
    ('6', 'Gamila Gomaiel', 0, 0, '22:43', 2, 7, 1, 2, 1, 5, 1, 4, 1, 3, 4, 1, 1, 0, 0, 0, 2, 2, 2, 6),
    ('7', 'Farida Adel', 1, 0, '08:03', 1, 4, 1, 3, 0, 1, 0, 0, 2, 3, 5, 1, 3, 0, 1, 1, 0, -3, 3, 2),
    ('10', 'Maya Ashfoury', 0, 0, '15:36', 0, 3, 0, 1, 0, 2, 0, 0, 0, 1, 1, 0, 1, 2, 0, 0, 1, 0, -1, 0),
    ('11', 'Anya Ahmed', 0, 0, '07:52', 1, 3, 1, 2, 0, 1, 0, 0, 0, 3, 3, 0, 0, 0, 0, 1, 1, 5, 3, 2),
    ('12', 'Nelly Mhhamed', 0, 0, '03:12', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 0, 0, 1, 0, -2, -2, 0),
    ('14', 'Hania Ahmed', 0, 0, '05:36', 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 0, -7, 0, 0),
    ('23', 'Khadija Hazem', 1, 0, '37:29', 4, 13, 3, 11, 1, 2, 10, 13, 4, 10, 14, 2, 3, 0, 1, 4, 7, 9, 21, 19),
    ('30', 'Sama Ibrahim', 1, 0, '14:27', 1, 5, 1, 4, 0, 1, 2, 4, 2, 3, 5, 1, 3, 1, 0, 2, 3, 6, 2, 4),
    ('31', 'Nour Wessam', 1, 0, '33:32', 1, 2, 0, 1, 1, 1, 4, 4, 0, 1, 1, 5, 7, 1, 0, 4, 1, 9, 6, 7),
    ('32', 'Mra Hany', 0, 1, '03:16', 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 2, 0, 0, 2, 0, -2, -2, 0),
    ('99', 'Jana Aly', 1, 0, '32:08', 1, 11, 1, 9, 0, 2, 6, 10, 6, 5, 11, 1, 7, 5, 2, 3, 6, 0, 6, 8),
]
OSC = [
    ('00', 'Mral Ramadan', 1, 0, '23:48', 3, 15, 2, 11, 1, 4, 3, 6, 6, 2, 8, 1, 2, 3, 1, 3, 2, 4, 6, 10),
    ('0', 'Loujine Ahmed', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('2', 'Joumana Mbstafa', 1, 0, '18:33', 1, 5, 0, 2, 1, 3, 1, 2, 4, 5, 9, 0, 2, 0, 0, 5, 0, -7, 6, 4),
    ('7', 'Sama Mohamed', 0, 0, '24:16', 1, 6, 1, 6, 0, 0, 1, 2, 5, 4, 9, 0, 4, 1, 0, 4, 2, 2, 3, 3),
    ('8', 'Jana Hany', 0, 1, '35:28', 4, 13, 3, 7, 1, 6, 3, 14, 1, 3, 4, 0, 7, 5, 0, 3, 9, -5, -6, 12),
    ('9', 'Nesma Abdelazim', 1, 0, '25:18', 0, 7, 0, 2, 0, 5, 1, 4, 1, 2, 3, 3, 0, 5, 0, 4, 1, 15, 2, 1),
    ('12', 'Kenzy Sherif', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('15', 'Nour Ahmed', 0, 0, '00:46', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8, 0, 0),
    ('22', 'Hala Ahmed', 0, 0, '08:31', 0, 2, 0, 1, 0, 1, 2, 4, 0, 2, 2, 0, 0, 0, 1, 0, 1, -1, 1, 2),
    ('23', 'Mariam Ahmed', 0, 0, '03:38', 0, 3, 0, 1, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -14, -3, 0),
    ('77', 'Lamar Alwa', 1, 0, '27:39', 3, 8, 3, 6, 0, 2, 0, 1, 5, 4, 9, 2, 1, 0, 1, 1, 1, -5, 11, 6),
    ('99', 'Loujine Mohamed', 1, 0, '32:03', 3, 15, 3, 12, 0, 3, 3, 8, 2, 0, 2, 2, 3, 9, 0, 1, 4, -6, 2, 9),
]

# the sheet's own totals row, as printed (team/coach row folded in)
TOTALS = {
    ITTIHAD: dict(fgm=13, fga=56, p2m=10, p2a=39, p3m=3, p3a=17, ftm=23, fta=35,
                  orb=21, drb=42, trb=63, ast=14, tov=34, st=11, blk=5, pf=26, fd=21,
                  plus_minus=5, eff=56, pts=52),
    OLYMPIC: dict(fgm=15, fga=74, p2m=12, p2a=48, p3m=3, p3a=26, ftm=14, fta=41,
                  orb=25, drb=26, trb=51, ast=8, tov=22, st=23, blk=3, pf=26, fd=21,
                  plus_minus=-5, eff=24, pts=47),
}

TEAM_STATS = {
    ITTIHAD: dict(q1=15, q2=17, q3=9, q4=11, pot=8, pitp_pts=20, pitp_m=10, pitp_a=35,
                  pitp_pct=28.6, scp=10, fbp=15, fbpt=4, bench=12, biggest_lead=16,
                  biggest_lead_score='38-22', biggest_run=10, biggest_run_score='32-19',
                  ppp=0.62, time_with_lead='39:24'),
    OLYMPIC: dict(q1=9, q2=13, q3=10, q4=15, pot=22, pitp_pts=22, pitp_m=11, pitp_a=46,
                  pitp_pct=23.9, scp=12, fbp=8, fbpt=8, bench=17, biggest_lead=1,
                  biggest_lead_score='42-43', biggest_run=9, biggest_run_score='42-43',
                  ppp=0.49, time_with_lead='00:29'),
}

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def find_match():
    r = c.execute("""select id from matches where tournament_id=? and stage_id=? and team_a_id=?
                     and team_b_id=? and match_date=?""", (TOUR, STAGE, ITTIHAD, OLYMPIC, DATE)).fetchone()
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
    for tid, rows in ((ITTIHAD, ICS), (OLYMPIC, OSC)):
        check(rows, tid)
    if not APPLY:
        print('dry run, nothing written')
        return
    if mid is None:
        mid = (c.execute('select max(id) from matches').fetchone()[0] or 0) + 1
        c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                     team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,
                     sheet_verified,notes) values(?,?,?,NULL,?,?,?,?,?,?,?,'finished',0,0,1,1,?)""",
                  (mid, TOUR, STAGE, DATE, TIME, VENUE, ITTIHAD, OLYMPIC, 52, 47, NOTE))
        print('created match', mid)
    else:
        c.execute("""update matches set match_date=?, match_time=?, venue_id=?, score_a=52, score_b=47,
                     status='finished', is_walkover=0, result_missing=0, sheet_verified=1, notes=?
                     where id=?""", (DATE, TIME, VENUE, NOTE, mid))
        print('updated match', mid)
    c.execute('delete from box_scores where match_id=?', (mid,))
    c.execute('delete from box_team_stats where match_id=?', (mid,))
    c.execute('delete from box_match_meta where match_id=?', (mid,))
    for tid, rows in ((ITTIHAD, ICS), (OLYMPIC, OSC)):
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
        c.execute("""insert into box_team_stats(match_id,team_id,q1,q2,q3,q4,pot,pitp_pts,pitp_m,pitp_a,
                     pitp_pct,scp,fbp,fbpt,bench,biggest_lead,biggest_lead_score,biggest_run,
                     biggest_run_score,ppp,time_with_lead)
                     values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (mid, tid, s['q1'], s['q2'], s['q3'], s['q4'], s['pot'], s['pitp_pts'],
                   s['pitp_m'], s['pitp_a'], s['pitp_pct'], s['scp'], s['fbp'], s['fbpt'],
                   s['bench'], s['biggest_lead'], s['biggest_lead_score'], s['biggest_run'],
                   s['biggest_run_score'], s['ppp'], s['time_with_lead']))
    c.execute("""insert into box_match_meta(match_id,game_no,sheet_competition,attendance,duration,
                 report_generated,venue_note,lead_changes,times_tied,source_note)
                 values(?,18,'Alex Zone (U18 Women) - Finals',20,'02:06','2026-12-28 22:31','Ittihad',
                 5,1,?)""", (mid, NOTE))
    c.commit()
    print('written — match', mid)


main()
