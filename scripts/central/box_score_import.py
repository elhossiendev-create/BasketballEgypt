#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import official FIBA box scores into the site database.

Reads a transcribed sheet file (data/box-scores/<date>-<slug>.json) and writes, idempotently:
  * a knockout stage under the tournament (if missing)
  * one match per game (score, date, time, status finished) if missing
  * one player record per (sheet name, team) if missing, plus a roster row with the jersey number
  * box_scores rows (players + team row + totals) and box_team_stats rows

Rules honoured here:
  * never guess: only values present in the sheet file are written; missing cells stay NULL
  * player records get the name only (no club, no birth year) - the roster row carries the team
  * re-running the import replaces the rows of the matches it owns, nothing else

Usage: box_score_import.py [data_file] [--db PATH] [--dry]
"""
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_DATA = os.path.join(REPO, 'data', 'box-scores', '2026-12-07-alex-u20-finals.json')
DB = '/tmp/central/multi_v3.db'

args = [a for a in sys.argv[1:]]
DRY = '--dry' in args
args = [a for a in args if a != '--dry']
if '--db' in args:
    DB = args[args.index('--db') + 1]
    args = [a for a in args if a not in ('--db', DB)]
DATA = args[0] if args else DEFAULT_DATA

SCHEMA = """
CREATE TABLE IF NOT EXISTS box_scores(
  id INTEGER PRIMARY KEY,
  match_id INTEGER NOT NULL REFERENCES matches(id),
  team_id INTEGER NOT NULL REFERENCES teams(id),
  player_id INTEGER REFERENCES players(id),
  row_type TEXT NOT NULL CHECK(row_type IN ('player','team','totals')),
  sort_order INTEGER NOT NULL,
  jersey TEXT,
  name_ar TEXT,
  name_en TEXT,
  is_starter INTEGER NOT NULL DEFAULT 0,
  is_captain INTEGER NOT NULL DEFAULT 0,
  is_dnp INTEGER NOT NULL DEFAULT 0,
  minutes TEXT,
  fgm INTEGER, fga INTEGER, fg_pct REAL,
  p2m INTEGER, p2a INTEGER, p2_pct REAL,
  p3m INTEGER, p3a INTEGER, p3_pct REAL,
  ftm INTEGER, fta INTEGER, ft_pct REAL,
  orb INTEGER, drb INTEGER, trb INTEGER,
  ast INTEGER, tov INTEGER, st INTEGER, blk INTEGER,
  pf INTEGER, fd INTEGER, plus_minus INTEGER,
  eff INTEGER, pts INTEGER,
  UNIQUE(match_id, team_id, sort_order)
);
CREATE TABLE IF NOT EXISTS box_team_stats(
  match_id INTEGER NOT NULL REFERENCES matches(id),
  team_id INTEGER NOT NULL REFERENCES teams(id),
  q1 INTEGER, q2 INTEGER, q3 INTEGER, q4 INTEGER,
  pot INTEGER, pitp_pts INTEGER, pitp_m INTEGER, pitp_a INTEGER, pitp_pct REAL,
  scp INTEGER, fbp INTEGER, fbpt INTEGER, bench INTEGER,
  biggest_lead INTEGER, biggest_lead_score TEXT,
  biggest_run INTEGER, biggest_run_score TEXT,
  ppp REAL, time_with_lead TEXT,
  PRIMARY KEY(match_id, team_id)
);
CREATE TABLE IF NOT EXISTS box_match_meta(
  match_id INTEGER PRIMARY KEY REFERENCES matches(id),
  game_no INTEGER, sheet_competition TEXT, attendance INTEGER,
  duration TEXT, report_generated TEXT,
  crew_chief TEXT, umpires TEXT, venue_note TEXT,
  lead_changes INTEGER, times_tied INTEGER,
  source_note TEXT
);
"""


def fnum(v):
    return None if v is None else v


def main():
    data = json.load(open(DATA, encoding='utf8'))
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    c = con.cursor()
    c.executescript(SCHEMA)

    tid = data['tournament_id']
    trow = c.execute('SELECT id, name_ar FROM tournaments WHERE id=?', (tid,)).fetchone()
    if not trow:
        raise SystemExit('tournament %s not found' % tid)

    # stage
    st = c.execute('SELECT id FROM stages WHERE tournament_id=? AND name_ar=?',
                   (tid, data['stage_name_ar'])).fetchone()
    if st:
        stage_id = st['id']
    else:
        ordinal = (c.execute('SELECT COALESCE(MAX(ordinal),0)+1 FROM stages WHERE tournament_id=?',
                             (tid,)).fetchone()[0])
        c.execute('INSERT INTO stages(tournament_id,name_ar,ordinal,has_standings,stage_type) '
                  'VALUES(?,?,?,0,\'knockout\')', (tid, data['stage_name_ar'], ordinal))
        stage_id = c.lastrowid
        print('stage created', stage_id, data['stage_name_ar'])

    report = []
    for g in data['games']:
        a, b = g['teams'][0], g['teams'][1]
        m = c.execute('SELECT id FROM matches WHERE tournament_id=? AND match_date=? AND '
                      '((team_a_id=? AND team_b_id=?) OR (team_a_id=? AND team_b_id=?))',
                      (tid, g['date'], a['team_id'], b['team_id'], b['team_id'], a['team_id'])).fetchone()
        if m:
            match_id = m['id']
            c.execute('UPDATE matches SET stage_id=?, match_time=?, status=\'finished\', score_a=?, score_b=? '
                      'WHERE id=?', (stage_id, g['time'], a['score'], b['score'], match_id))
        else:
            c.execute('INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,'
                      'team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,round_no,match_no,notes) '
                      'VALUES(?,?,NULL,?,?,NULL,NULL,?,?,?,?,\'finished\',0,0,1,?,?)',
                      (tid, stage_id, g['date'], g['time'], a['team_id'], b['team_id'],
                       a['score'], b['score'], g['game_no'],
                       'نهائيات منطقة الإسكندرية تحت 20 سنة — ورقة إحصاء رسمية (Game %d)' % g['game_no']))
            match_id = c.lastrowid
            print('match created', match_id, a['name_ar'], a['score'], '-', b['score'], b['name_ar'])

        c.execute('INSERT OR REPLACE INTO box_match_meta(match_id,game_no,sheet_competition,attendance,duration,'
                  'report_generated,crew_chief,umpires,venue_note,lead_changes,times_tied,source_note) '
                  'VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                  (match_id, g['game_no'], data['competition'], g.get('attendance'), g.get('duration'),
                   g.get('report_generated'), g.get('crew_chief'),
                   ' | '.join(g.get('umpires') or []) or None, g.get('venue_note'),
                   g['match_stats']['lead_changes'], g['match_stats']['times_tied'], data['source_note']))

        for t in g['teams']:
            c.execute('DELETE FROM box_scores WHERE match_id=? AND team_id=?', (match_id, t['team_id']))
            c.execute('DELETE FROM box_team_stats WHERE match_id=? AND team_id=?', (match_id, t['team_id']))
            order = 0
            for pl in t['players']:
                order += 10
                player_id = None
                if not pl['dnp']:
                    player_id = find_or_create_player(c, pl['name_ar'], pl['name_en'],
                                                      t['team_id'], tid, pl['no'])
                c.execute('INSERT INTO box_scores(match_id,team_id,player_id,row_type,sort_order,jersey,name_ar,'
                          'name_en,is_starter,is_captain,is_dnp,minutes,fgm,fga,fg_pct,p2m,p2a,p2_pct,p3m,p3a,'
                          'p3_pct,ftm,fta,ft_pct,orb,drb,trb,ast,tov,st,blk,pf,fd,plus_minus,eff,pts) '
                          'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                          (match_id, t['team_id'], player_id, 'player', order, str(pl['no']),
                           pl['name_ar'], pl['name_en'], pl['starter'], pl['captain'], pl['dnp'],
                           pl['min'], pl['fgm'], pl['fga'], pl['fg_pct'], pl['p2m'], pl['p2a'], pl['p2_pct'],
                           pl['p3m'], pl['p3a'], pl['p3_pct'], pl['ftm'], pl['fta'], pl['ft_pct'],
                           pl['orb'], pl['drb'], pl['trb'], pl['ast'], pl['tov'], pl['st'], pl['blk'],
                           pl['pf'], pl['fd'], pl['pm'], pl['eff'], pl['pts']))
            tr = t['team_row']
            c.execute('INSERT INTO box_scores(match_id,team_id,row_type,sort_order,name_ar,orb,drb,trb,ast,tov,st,blk,pf) '
                      'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                      (match_id, t['team_id'], 'team', 900, 'الجهاز الفني',
                       tr['orb'], tr['drb'], tr['trb'], tr['ast'], tr['tov'], tr['st'], tr['blk'], tr['pf']))
            to = t['totals']
            TCOLS = ('match_id,team_id,row_type,sort_order,name_ar,minutes,fgm,fga,fg_pct,'
                     'p2m,p2a,p2_pct,p3m,p3a,p3_pct,ftm,fta,ft_pct,orb,drb,trb,ast,tov,st,blk,pf,fd,plus_minus,eff,pts')
            c.execute('INSERT INTO box_scores(' + TCOLS + ') '
                      'VALUES(%s)' % ','.join('?' * len(TCOLS.split(','))),
                      (match_id, t['team_id'], 'totals', 999, 'المجموع', to['min'], to['fgm'], to['fga'],
                       to['fg_pct'], to['p2m'], to['p2a'], to['p2_pct'], to['p3m'], to['p3a'], to['p3_pct'],
                       to['ftm'], to['fta'], to['ft_pct'], to['orb'], to['drb'], to['trb'], to['ast'],
                       to['tov'], to['st'], to['blk'], to['pf'], to['fd'], to['pm'], to['eff'], to['pts']))
            s = t['team_stats']
            c.execute('INSERT INTO box_team_stats(match_id,team_id,q1,q2,q3,q4,pot,pitp_pts,pitp_m,pitp_a,pitp_pct,'
                      'scp,fbp,fbpt,bench,biggest_lead,biggest_lead_score,biggest_run,biggest_run_score,ppp,'
                      'time_with_lead) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                      (match_id, t['team_id'], t['quarters'][0], t['quarters'][1], t['quarters'][2],
                       t['quarters'][3], s['pot'], s['pitp_pts'], s['pitp_m'], s['pitp_a'], s['pitp_pct'],
                       s['scp'], s['fbp'], s['fbpt'], s['bench'], s['biggest_lead'], s['biggest_lead_score'],
                       s['biggest_run'], s['biggest_run_score'], s['ppp'], s['time_with_lead']))
            report.append((match_id, t['name_ar'], t['score'], sum(pl['pts'] or 0 for pl in t['players'])))

    if DRY:
        con.rollback()
        print('DRY run, rolled back')
    else:
        con.commit()
    for mid, name, total, ssum in report:
        flag = 'OK' if total == ssum else 'MISMATCH'
        print('match %s %-16s sheet %3d  players %3d  %s' % (mid, name, total, ssum, flag))


def find_or_create_player(c, name_ar, name_en, team_id, tid, jersey):
    """One player record per (sheet name, team, tournament). Name only: no club, no birth year."""
    row = c.execute('SELECT p.id FROM players p JOIN rosters r ON r.player_id=p.id '
                    'WHERE r.team_id=? AND r.tournament_id=? AND (p.full_name_ar=? OR p.full_name_en=?)',
                    (team_id, tid, name_ar, name_en)).fetchone()
    if row:
        return row['id']
    c.execute('INSERT INTO players(full_name_ar,full_name_en) VALUES(?,?)', (name_ar, name_en))
    pid = c.lastrowid
    try:
        jn = int(str(jersey))
    except ValueError:
        jn = None
    c.execute('INSERT INTO rosters(player_id,team_id,tournament_id,jersey_number) VALUES(?,?,?,?)',
              (pid, team_id, tid, jn))
    return pid


if __name__ == '__main__':
    main()
