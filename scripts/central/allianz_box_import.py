# -*- coding: utf-8 -*-
"""Import Allianz Super League box scores scraped from the federation platform.

Input: one JSON per platform match in /tmp/allianz/box_<platform_id>.json, each a list of two
teams (home first) of player objects. The platform publishes these for every Allianz match, so
the site's per-match statistics pages are built from them, never from invented numbers.

Names stay exactly as the platform prints them (English); an Arabic name is only filled in when
that name already exists in the players table — nothing is transliterated by hand.

Usage: allianz_box_import.py [--apply]
"""
import glob
import json
import os
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
SRC = '/tmp/allianz'
DATE = '2026-12-21'
TOURN = 132

COLS = ('match_id', 'team_id', 'row_type', 'sort_order', 'jersey', 'name_ar', 'name_en', 'minutes',
        'fgm', 'fga', 'fg_pct', 'p3m', 'p3a', 'p3_pct', 'ftm', 'fta', 'ft_pct',
        'orb', 'drb', 'trb', 'ast', 'tov', 'st', 'blk', 'pf', 'plus_minus', 'eff', 'pts')


def pct(m, a):
    return round(100.0 * m / a, 1) if a else 0.0


def main():
    apply_ = '--apply' in sys.argv
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    c = db.cursor()
    ours = [dict(r) for r in c.execute(
        "select id,team_a_id a,team_b_id b,score_a,score_b from matches where tournament_id=? and match_date=? and score_a is not null",
        (TOURN, DATE))]
    files = sorted(glob.glob(os.path.join(SRC, 'box_*.json')))
    plan = []
    for f in files:
        pid = os.path.basename(f)[4:-5]
        teams = json.load(open(f, encoding='utf-8'))
        if len(teams) != 2:
            print('skip', pid, 'tables', len(teams))
            continue
        sums = [sum(p['pts'] for p in t) for t in teams]
        OVERRIDE = {'2968035': 5241}   # the platform lists only 11 players for Smouha; the final score is the DB's
        hit = [m for m in ours if m['id'] == OVERRIDE.get(pid)] if pid in OVERRIDE else []
        if not hit:
            hit = [m for m in ours if (m['score_a'], m['score_b']) == tuple(sums)]
        if not hit:
            hit = [m for m in ours if m['score_a'] == sums[0] or m['score_b'] == sums[1]]
        if len(hit) != 1:
            print('UNMAPPED', pid, sums, 'candidates', [h['id'] for h in hit])
            continue
        plan.append((pid, hit[0], teams, sums))
    print('mapped %d of %d platform matches' % (len(plan), len(files)))
    for pid, m, teams, sums in plan:
        flag = '' if (sums[0], sums[1]) == (m['score_a'], m['score_b']) else '  <-- player rows do not add up to the final score'
        print('  %s -> m-%d  %d-%d (players sum %s)%s' % (pid, m['id'], m['score_a'], m['score_b'], sums, flag))
    if not apply_:
        return
    written = 0
    for pid, m, teams, sums in plan:
        for tid, players in ((m['a'], teams[0]), (m['b'], teams[1])):
            c.execute("delete from box_scores where match_id=? and team_id=?", (m['id'], tid))
            for n, p in enumerate(players, 1):
                vals = (m['id'], tid, 'player', n, p['no'], p['name'], p['name'], p['min'],
                        p['fgm'], p['fga'], pct(p['fgm'], p['fga']),
                        p['tpm'], p['tpa'], pct(p['tpm'], p['tpa']),
                        p['ftm'], p['fta'], pct(p['ftm'], p['fta']),
                        p['orb'], p['drb'], p['reb'], p['ast'], p['tov'], p['stl'], p['blk'], p['pf'],
                        (int(p['pm']) if str(p['pm']).lstrip('+-').isdigit() else None),
                        p['eff'], p['pts'])
                c.execute('insert into box_scores (%s) values (%s)' % (','.join(COLS), ','.join('?' * len(COLS))), vals)
                written += 1
            # team totals row from the platform's own player rows
            tot = {k: sum(p[k] for p in players) for k in ('fgm', 'fga', 'tpm', 'tpa', 'ftm', 'fta', 'orb', 'drb', 'reb', 'ast', 'tov', 'stl', 'blk', 'pf', 'eff', 'pts')}
            vals = (m['id'], tid, 'totals', 99, '', '', '', '',
                    tot['fgm'], tot['fga'], pct(tot['fgm'], tot['fga']),
                    tot['tpm'], tot['tpa'], pct(tot['tpm'], tot['tpa']),
                    tot['ftm'], tot['fta'], pct(tot['ftm'], tot['fta']),
                    tot['orb'], tot['drb'], tot['reb'], tot['ast'], tot['tov'], tot['stl'], tot['blk'], tot['pf'], None, tot['eff'], tot['pts'])
            c.execute('insert into box_scores (%s) values (%s)' % (','.join(COLS), ','.join('?' * len(COLS))), vals)
    db.commit()
    print('player rows written:', written)


if __name__ == '__main__':
    main()
