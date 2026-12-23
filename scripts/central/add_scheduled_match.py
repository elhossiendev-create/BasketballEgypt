#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add one scheduled match from an official poster, idempotently.

Owner rule (via Main): a poster's teams must be matched to the real team rows, the stage must come from
the official table — never guessed — and a match already in the DB is never added twice.
No score is written: the match is inserted as `scheduled`.

Usage: add_scheduled_match.py --tournament ID --stage ID [--group ID] --date YYYY-MM-DD --time HH:MM
                             --venue ID --a TEAM_ID --b TEAM_ID [--note TEXT] [--apply] [--db PATH]
"""
import sqlite3, sys

args = sys.argv[1:]
def opt(n, d=None):
    return args[args.index(n) + 1] if n in args else d
DB = opt('--db', '/tmp/central/multi_v3.db')
APPLY = '--apply' in args
TOUR, STAGE = int(opt('--tournament')), int(opt('--stage'))
GROUP = opt('--group')
DATE, TIME = opt('--date'), opt('--time')
VENUE = opt('--venue')
A, B = int(opt('--a')), int(opt('--b'))
NOTE = opt('--note', 'من بوستر الاتحاد الرسمي')

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
if not (db.execute('select 1 from tournaments where id=?', (TOUR,)).fetchone()
        and db.execute('select 1 from stages where id=? and tournament_id=?', (STAGE, TOUR)).fetchone()):
    print('ABORT: tournament/stage not found'); sys.exit(2)
names = {r['id']: r['name_ar'] for r in db.execute('select id, name_ar from teams where id in (?,?)', (A, B))}
if len(names) != 2:
    print('ABORT: team missing', names); sys.exit(2)
dup = db.execute("""select id from matches where stage_id=? and match_date=? and
                    ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""", (STAGE, DATE, A, B, B, A)).fetchone()
if dup:
    print('EXISTS m-%s %s × %s on %s' % (dup['id'], names[A], names[B], DATE)); sys.exit(0)
if APPLY:
    cur = db.execute("""insert into matches (tournament_id, stage_id, group_id, match_date, match_time, venue_id,
                        team_a_id, team_b_id, status, is_walkover, result_missing, version, sheet_verified, notes)
                        values (?,?,?,?,?,?,?,?, 'scheduled', 0, 0, 1, 1, ?)""",
                     (TOUR, STAGE, GROUP, DATE, TIME, VENUE, A, B, NOTE))
    db.commit()
    print('ADDED m-%s %s × %s %s %s' % (cur.lastrowid, names[A], names[B], DATE, TIME))
else:
    print('WOULD ADD %s × %s %s %s (stage %s group %s)' % (names[A], names[B], DATE, TIME, STAGE, GROUP))
