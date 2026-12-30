# -*- coding: utf-8 -*-
"""Alexandria U16 boys finals — the two official FIBA box scores of Wed 30 Dec 2026.

Source: two FIBA Box Score sheets the site owner sent on 30 Dec 2026:
  * Alex Zone (U16 Boys) - Finals, Ittihad, Wed 30 Dec 2026, start 15:33, Game No 1
    → Ittihad Sporting Club 84 – 71 Horses Sporting Club
  * Alex Zone (U16 Men) - Finals, Smouha, Wed 30 Dec 2026, start 13:30, Game No 19
    → Smouha Sporting Club 84 – 80 Alexandria Sporting Club
Every number is transcribed from the sheets; the only things computed are the checks printed.
Both matches go into tournament 6 (بطولة الإسكندرية ناشئين تحت 16 سنة), stage 295 (الدور النهائي).
Idempotent: each match is found by (tournament, stage, teams, date) and its box rows are replaced.

Usage: alex_u16b_finals_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 6, 295
ITTIHAD, HORSES, SMOUHA, SPORTING = 44, 49, 39, 33
DATE = '2026-12-30'

NOTE_1 = ('المصدر: كشف إحصاء رسمي (FIBA Box Score) — Alex Zone (U16 Boys) Finals، Game 1، '
          'الأربعاء ٣٠ ديسمبر ٢٠٢٦، صالة الاتحاد (بداية ١٥:٣٣). أرسله صاحب الموقع ٣٠ ديسمبر ٢٠٢٦؛ '
          'كل رقم منقول من الكشف كما هو.')
NOTE_2 = ('المصدر: كشف إحصاء رسمي (FIBA Box Score) — Alex Zone (U16 Men) Finals، Game 19، '
          'الأربعاء ٣٠ ديسمبر ٢٠٢٦، صالة سموحة (بداية ١٣:٣٠). أرسله صاحب الموقع ٣٠ ديسمبر ٢٠٢٦؛ '
          'كل رقم منقول من الكشف كما هو.')

# jersey, name, starter, captain, minutes, fgm, fga, p2m, p2a, p3m, p3a, ftm, fta,
# orb, drb, trb, ast, tov, st, blk, pf, fd, plus_minus, eff, pts
ISC = [
    ('00', 'Belal Tamer', 1, 1, '22:42', 6, 16, 6, 10, 0, 6, 3, 6, 2, 2, 4, 6, 3, 7, 0, 2, 3, 20, 16, 15),
    ('0', 'Ziad Mohamed', 0, 0, '06:19', 0, 2, 0, 1, 0, 1, 1, 2, 0, 1, 1, 0, 1, 0, 0, 1, 0, -5, -2, 1),
    ('1', 'Ali Hisham', 0, 0, '14:36', 1, 4, 1, 3, 0, 1, 1, 2, 1, 0, 1, 2, 0, 2, 0, 0, 0, 5, 4, 3),
    ('3', 'Mohamed El-Sayed', 0, 0, '08:28', 0, 1, 0, 1, 0, 0, 1, 2, 1, 0, 1, 0, 0, 0, 0, 1, 0, 6, 0, 1),
    ('15', 'Eyad Kareem', 1, 0, '24:55', 6, 11, 6, 10, 0, 1, 2, 3, 5, 6, 11, 2, 1, 4, 0, 4, 1, 23, 24, 14),
    ('22', 'Eyad Amr', 1, 0, '12:46', 2, 4, 1, 3, 1, 1, 3, 3, 0, 1, 1, 0, 0, 1, 1, 4, 0, 20, 9, 8),
    ('23', 'Yassin Ali', 1, 0, '25:24', 4, 8, 4, 8, 0, 0, 3, 4, 2, 3, 5, 7, 5, 2, 1, 4, 2, 8, 16, 11),
    ('25', 'Abdelrhman Ahmed', 1, 0, '29:06', 4, 11, 3, 6, 1, 5, 0, 0, 2, 2, 4, 4, 3, 4, 0, 4, 1, 12, 11, 9),
    ('32', 'Eyad Hymin', 0, 0, '13:25', 4, 9, 2, 5, 2, 4, 1, 1, 0, 2, 2, 1, 1, 1, 0, 3, 0, -7, 9, 11),
    ('77', 'Yassin Mohamed', 0, 0, '10:58', 0, 2, 0, 2, 0, 0, 0, 0, 2, 2, 4, 0, 0, 0, 0, 1, 0, 0, 2, 0),
    ('87', 'Moez Essam', 0, 0, '21:50', 2, 7, 2, 7, 0, 0, 0, 0, 3, 8, 11, 1, 3, 0, 2, 4, 0, -10, 10, 4),
    ('88', 'Yassin Shady', 0, 0, '09:31', 3, 6, 3, 5, 0, 1, 1, 5, 3, 1, 4, 0, 1, 0, 1, 4, 3, -7, 4, 7),
]
HSC = [
    ('0', 'Ali Mohamed', 0, 0, '28:03', 6, 14, 3, 5, 3, 9, 3, 3, 2, 5, 7, 0, 6, 0, 0, 1, 3, -6, 11, 18),
    ('1', 'Adam Nader', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('3', 'Moaz Ahmed', 1, 0, '03:42', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, -9, -1, 0),
    ('4', 'Yassin Taymour', 0, 0, '13:30', 1, 5, 0, 1, 1, 4, 3, 4, 0, 3, 3, 3, 5, 4, 0, 0, 2, 1, 6, 6),
    ('9', 'Talaat Adel', 0, 0, '36:18', 3, 7, 3, 7, 0, 0, 3, 4, 7, 8, 15, 0, 2, 2, 1, 2, 3, -4, 20, 9),
    ('10', 'Yassin Ibrahim', 1, 0, '16:02', 2, 5, 1, 3, 1, 2, 1, 3, 1, 2, 3, 3, 5, 0, 0, 5, 3, -14, 2, 6),
    ('11', 'Abd-Elader Mohamed', 1, 0, '40:00', 3, 18, 3, 16, 0, 2, 2, 4, 3, 5, 8, 3, 3, 1, 1, 0, 3, -13, 1, 8),
    ('12', 'Omar Reda', 0, 0, '18:12', 1, 1, 1, 1, 0, 0, 1, 4, 0, 0, 0, 3, 3, 1, 0, 0, 2, 4, 1, 3),
    ('15', 'Malek Abd-Elmowla', 1, 1, '40:00', 2, 10, 2, 6, 0, 4, 17, 28, 2, 3, 5, 2, 6, 1, 1, 2, 14, -13, 5, 21),
    ('21', 'Fares Sidek', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('55', 'Omar Samy', 1, 0, '04:13', 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, -11, 0, 0),
]
SSC = [
    ('00', 'Amin Karam', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('1', 'Mohamed Ahd', 1, 0, '30:07', 4, 10, 3, 4, 1, 6, 3, 5, 5, 3, 8, 0, 3, 1, 0, 3, 2, 10, 10, 12),
    ('2', 'Youssef Zidan', 0, 0, '05:01', 0, 2, 0, 0, 0, 2, 1, 2, 0, 0, 0, 0, 0, 0, 0, 1, 0, 6, -2, 1),
    ('3', 'Yehia Tamer', 1, 1, '35:35', 15, 35, 12, 24, 3, 11, 8, 13, 4, 11, 15, 4, 4, 2, 2, 4, 8, 5, 35, 41),
    ('4', 'Anas Diab', 0, 0, '31:52', 5, 20, 3, 10, 2, 10, 2, 2, 3, 4, 7, 5, 0, 1, 0, 2, 2, -6, 12, 14),
    ('5', 'Selim Karim', 1, 0, '24:00', 1, 4, 1, 2, 0, 2, 2, 4, 2, 3, 5, 1, 5, 3, 0, 4, 2, 2, 3, 4),
    ('9', 'Seif Mohamed', 1, 0, '18:02', 1, 3, 1, 2, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 0, 5, 1, 4, 1, 2),
    ('10', 'Mohamed Salah', 0, 0, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None),
    ('18', 'Ahmed Hatem', 0, 0, '11:09', 1, 5, 1, 1, 0, 4, 1, 2, 0, 1, 1, 2, 0, 1, 0, 2, 1, 2, 2, 3),
    ('32', 'Malek Ahmed', 1, 0, '32:43', 0, 1, 0, 1, 0, 0, 5, 8, 2, 2, 4, 0, 0, 0, 0, 3, 4, 12, 5, 5),
    ('34', 'Malek Abady', 0, 0, '04:14', 0, 2, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, -7, -2, 0),
    ('99', 'Youssef Wageh', 0, 0, '07:17', 1, 2, 1, 2, 0, 0, 0, 0, 1, 1, 2, 0, 0, 0, 0, 1, 0, -8, 3, 2),
]
ASC = [
    ('0', 'Seif Moataz', 0, 0, '07:56', 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 2, 0, -6, -2, 0),
    ('2', 'Zidan Mohamed', 1, 0, '29:33', 4, 12, 3, 5, 1, 7, 4, 6, 2, 2, 4, 3, 3, 0, 0, 3, 2, 3, 7, 13),
    ('22', 'Mohamed Khaled', 1, 0, '03:39', 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, -4, -2, 0),
    ('23', 'Zein Mohamed', 1, 0, '08:07', 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 2, 0, 0, 3, 2),
    ('24', 'Yehia Ramy', 0, 0, '02:23', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -9, 0, 0),
    ('30', 'Seif Shams', 1, 1, '30:09', 8, 21, 8, 19, 0, 2, 14, 19, 3, 3, 6, 2, 3, 2, 0, 3, 10, 2, 19, 30),
    ('32', 'Youssef Tarek', 0, 0, '32:27', 1, 11, 1, 3, 0, 8, 6, 11, 1, 6, 7, 5, 1, 1, 0, 3, 5, -2, 5, 8),
    ('34', 'Magdy Ibrahim', 0, 0, '09:21', 0, 1, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 1, 0, 0, 0, 0, 10, 1, 0),
    ('35', 'Yassin Ahmed', 0, 0, '02:15', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, -9, 0, 0),
    ('41', 'Abdelrahman Tamer', 0, 0, '20:08', 0, 1, 0, 1, 0, 0, 0, 0, 1, 4, 5, 0, 2, 0, 1, 4, 1, 4, 3, 0),
    ('75', 'Abdelrahman Taha', 1, 0, '35:11', 10, 26, 10, 21, 0, 5, 7, 13, 11, 17, 28, 0, 6, 3, 1, 3, 8, 7, 31, 27),
    ('77', 'Seif Samir', 0, 0, '18:52', 0, 1, 0, 1, 0, 0, 0, 0, 2, 3, 5, 1, 1, 1, 1, 0, 0, -16, 6, 0),
]

# the sheets' own totals rows, as printed
TOTALS = {
    ITTIHAD: dict(fgm=32, fga=81, p2m=28, p2a=61, p3m=4, p3a=20, ftm=16, fta=28,
                  orb=22, drb=30, trb=52, ast=23, tov=21, st=21, blk=5, pf=37, fd=10,
                  plus_minus=13, eff=103, pts=84),
    HORSES: dict(fgm=18, fga=61, p2m=13, p2a=39, p3m=5, p3a=22, ftm=30, fta=50,
                 orb=22, drb=31, trb=53, ast=14, tov=32, st=10, blk=3, pf=18, fd=31,
                 plus_minus=-13, eff=56, pts=71),
    SMOUHA: dict(fgm=28, fga=84, p2m=22, p2a=47, p3m=6, p3a=37, ftm=22, fta=36,
                 orb=18, drb=32, trb=50, ast=12, tov=13, st=9, blk=2, pf=31, fd=20,
                 plus_minus=4, eff=74, pts=84),
    SPORTING: dict(fgm=24, fga=75, p2m=23, p2a=52, p3m=1, p3a=23, ftm=31, fta=51,
                   orb=23, drb=43, trb=66, ast=11, tov=19, st=7, blk=3, pf=26, fd=26,
                   plus_minus=-4, eff=77, pts=80),
}

TEAM_STATS = {
    ITTIHAD: dict(q1=24, q2=16, q3=24, q4=20, pot=25, pitp_pts=56, pitp_m=28, pitp_a=57,
                  pitp_pct=49.1, scp=10, fbp=27, fbpt=13, bench=27, biggest_lead=19,
                  biggest_lead_score='46-27', biggest_run=9, biggest_run_score='46-27',
                  ppp=0.82, time_with_lead='39:52'),
    HORSES: dict(q1=14, q2=13, q3=26, q4=18, pot=14, pitp_pts=26, pitp_m=13, pitp_a=38,
                 pitp_pct=34.2, scp=20, fbp=18, fbpt=5, bench=36, biggest_lead=0,
                 biggest_lead_score='0-0', biggest_run=10, biggest_run_score='46-37',
                 ppp=0.76, time_with_lead='00:00'),
    SMOUHA: dict(q1=21, q2=13, q3=21, q4=29, pot=12, pitp_pts=44, pitp_m=22, pitp_a=45,
                 pitp_pct=48.9, scp=22, fbp=27, fbpt=3, bench=20, biggest_lead=9,
                 biggest_lead_score='17-8', biggest_run=12, biggest_run_score='42-36',
                 ppp=0.89, time_with_lead='13:58'),
    SPORTING: dict(q1=16, q2=20, q3=27, q4=17, pot=18, pitp_pts=44, pitp_m=22, pitp_a=49,
                   pitp_pct=44.9, scp=18, fbp=21, fbpt=3, bench=8, biggest_lead=11,
                   biggest_lead_score='47-58', biggest_run=11, biggest_run_score='42-47',
                   ppp=0.80, time_with_lead='24:14'),
}

GAMES = [
    dict(team_a=ITTIHAD, team_b=HORSES, rows_a=ISC, rows_b=HSC, score_a=84, score_b=71,
         time='15:33', venue=189, venue_note='Ittihad', game_no=1,
         competition='Alex Zone (U16 Boys) - Finals', duration='01:46',
         generated='2026-12-30 17:51', lead_changes=1, times_tied=0, attendance=0, note=NOTE_1),
    dict(team_a=SMOUHA, team_b=SPORTING, rows_a=SSC, rows_b=ASC, score_a=84, score_b=80,
         time='13:30', venue=157, venue_note='Smouha', game_no=19,
         competition='Alex Zone (U16 Men) - Finals', duration='02:11',
         generated='2026-12-30 20:20', lead_changes=11, times_tied=4, attendance=30, note=NOTE_2),
]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def find_match(team_a, team_b):
    r = c.execute("""select id from matches where tournament_id=? and stage_id=? and team_a_id=?
                     and team_b_id=? and match_date=?""",
                  (TOUR, STAGE, team_a, team_b, DATE)).fetchone()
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
    for g in GAMES:
        mid = find_match(g['team_a'], g['team_b'])
        print('match', mid, g['team_a'], 'x', g['team_b'])
        for tid, rows in ((g['team_a'], g['rows_a']), (g['team_b'], g['rows_b'])):
            check(rows, tid)
        if not APPLY:
            continue
        if mid is None:
            mid = (c.execute('select max(id) from matches').fetchone()[0] or 0) + 1
            c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                         team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,
                         sheet_verified,notes) values(?,?,?,NULL,?,?,?,?,?,?,?,'finished',0,0,1,1,?)""",
                      (mid, TOUR, STAGE, DATE, g['time'], g['venue'], g['team_a'], g['team_b'],
                       g['score_a'], g['score_b'], g['note']))
            print('  created match', mid)
        else:
            c.execute("""update matches set match_date=?, match_time=?, venue_id=?, score_a=?, score_b=?,
                         status='finished', is_walkover=0, result_missing=0, sheet_verified=1, notes=?
                         where id=?""",
                      (DATE, g['time'], g['venue'], g['score_a'], g['score_b'], g['note'], mid))
            print('  updated match', mid)
        c.execute('delete from box_scores where match_id=?', (mid,))
        c.execute('delete from box_team_stats where match_id=?', (mid,))
        c.execute('delete from box_match_meta where match_id=?', (mid,))
        for tid, rows in ((g['team_a'], g['rows_a']), (g['team_b'], g['rows_b'])):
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
            c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,name_ar,is_starter,
                         is_captain,is_dnp,fgm,fga,p2m,p2a,p3m,p3a,ftm,fta,orb,drb,trb,ast,tov,st,blk,pf,fd,
                         plus_minus,eff,pts)
                         values(?,?,'totals',999,'المجموع',0,0,0,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (mid, tid, t['fgm'], t['fga'], t['p2m'], t['p2a'], t['p3m'], t['p3a'],
                       t['ftm'], t['fta'], t['orb'], t['drb'], t['trb'], t['ast'], t['tov'],
                       t['st'], t['blk'], t['pf'], t['fd'], t['plus_minus'], t['eff'], t['pts']))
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
                     values(?,?,?,?,?,?,?,?,?,?)""",
                  (mid, g['game_no'], g['competition'], g['attendance'], g['duration'],
                   g['generated'], g['venue_note'], g['lead_changes'], g['times_tied'], g['note']))
        c.commit()
        print('  written — match', mid)
    if not APPLY:
        print('dry run, nothing written')


main()
