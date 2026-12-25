#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add a final-round stage (if missing) and its played-but-unverified matches.

Used when a poster gives the fixtures of a final round whose scores cannot be trusted: the match
rows are recorded as played (status='finished', result_missing=1, no scores), so nothing invented
reaches the site and the score can be filled the moment an official source confirms it.

Usage: add_final_stage_matches.py ROOT --tournament ID --stage-name "الدور النهائي" --stage-type knockout \
         --date YYYY-MM-DD [--time HH:MM] --venue ID --a "team" --b "team" [--a2 "team" --b2 "team"] [--apply]
"""
import os
import sqlite3
import subprocess
import sys

DB = '/tmp/central/multi_v3.db'


def opt(name, default=None):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == '--' + name and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith('--' + name + '='):
            return a.split('=', 1)[1]
    return default


def main():
    root = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
    apply_ = '--apply' in sys.argv
    tour = int(opt('tournament'))
    sname = opt('stage-name')
    stype = opt('stage-type', 'knockout')
    date = opt('date')
    tm = opt('time')
    venue = int(opt('venue'))
    pairs = [(opt('a'), opt('b'))]
    if opt('a2'):
        pairs.append((opt('a2'), opt('b2')))

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    if not con.execute('select 1 from tournaments where id=?', (tour,)).fetchone():
        sys.exit('tournament %d not found' % tour)
    if not con.execute('select 1 from venues where id=?', (venue,)).fetchone():
        sys.exit('venue %d not found' % venue)
    teams = {}
    for tid, nm in con.execute(
            'select distinct t.id, t.name_ar from matches m join teams t on t.id in (m.team_a_id, m.team_b_id)'
            ' where m.tournament_id=?', (tour,)):
        teams[nm] = tid
    for a, b in pairs:
        for nm in (a, b):
            if nm not in teams:
                sys.exit('team %r is not in tournament %d (teams: %s)' % (nm, tour, ', '.join(sorted(teams))))

    st = con.execute('select id from stages where tournament_id=? and name_ar=?', (tour, sname)).fetchone()
    if st:
        sid = st['id']
        print('stage exists: %d' % sid)
    else:
        ordinal = (con.execute('select max(ordinal) from stages where tournament_id=?', (tour,)).fetchone()[0] or 0) + 1
        if apply_:
            cur = con.execute('insert into stages(tournament_id, name_ar, ordinal, has_standings, stage_type)'
                              " values(?,?,?,0,?)", (tour, sname, ordinal, stype))
            sid = cur.lastrowid
            con.commit()
            print('stage created: %d (%s, ordinal %d)' % (sid, sname, ordinal))
        else:
            sid = -1
            print('would create stage %r ordinal %d' % (sname, ordinal))

    made = []
    for a, b in pairs:
        dup = con.execute('select id from matches where stage_id=? and team_a_id=? and team_b_id=? and match_date=?',
                          (sid, teams[a], teams[b], date)).fetchone() if sid > 0 else None
        if dup:
            print('already there: m-%d' % dup['id'])
            continue
        if not apply_:
            print('would add %s x %s on %s' % (a, b, date))
            continue
        cur = con.execute(
            'insert into matches(tournament_id, stage_id, match_date, match_time, venue_id, team_a_id, team_b_id,'
            " status, is_walkover, result_missing) values(?,?,?,?,?,?,?,'finished',0,1)",
            (tour, sid, date, tm, venue, teams[a], teams[b]))
        mid = cur.lastrowid
        con.commit()
        made.append(mid)
        print('added m-%d (%s x %s) — finished, result_missing' % (mid, a, b))
    if made and apply_:
        for mid in made:
            subprocess.run([sys.executable, os.path.join(root, 'scripts/central/mk_match_pages_only.py'), root, str(mid)],
                           check=False)
        subprocess.run([sys.executable, os.path.join(root, 'scripts/central/stage_cards_add.py'), root, str(sid)], check=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
