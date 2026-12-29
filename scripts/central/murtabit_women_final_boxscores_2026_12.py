# -*- coding: utf-8 -*-
"""Player box scores for the two Murtabit women's final legs, from the federation platform.

Source (official): ebl.web.geniussports.com -> Egypt Martabet League "Women" -> match summary -> Box Score
  26/12/2026 Sporting 68-53 Ahly : match 2967946
  28/12/2026 Ahly 70-68 Sporting : match 2967948
The pages were read on 29 Dec 2026 and their plain text saved to /tmp/bs_2967946.txt and
/tmp/bs_2967948.txt (copied here as data/bs_*.txt). Nothing is invented: a player line is stored only
when its minutes field parses and the row carries the full number line the platform prints.

Usage: murtabit_women_final_boxscores_2026_12.py [--apply]
"""
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
COLS = ['Mins', 'FGM', 'FGA', 'FG%', '2PM', '2PA', '2P%', '3PM', '3PA', '3P%', 'FTM', 'FTA', 'FT%',
        'OFF', 'DEF', 'REB', 'AST', 'TO', 'STL', 'BLK', 'PF', 'FlsOn', 'PM', 'Eff', 'Pts']
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAMES = [(5306, os.path.join(HERE, 'data', 'bs_2967946.txt')),
         (5307, os.path.join(HERE, 'data', 'bs_2967948.txt'))]


def blocks(path):
    lines = [l.rstrip('\n') for l in open(path, encoding='utf-8')]
    out, cur = [], None
    for i, line in enumerate(lines):
        s = line.strip()
        if s in ('Alexandria Sporting Club', 'Ahly Sporting Club'):
            cur = (s, [])
            out.append(cur)
            continue
        if cur is not None and re.fullmatch(r'\d{1,2}', s) and i + 2 < len(lines):
            stats = [x.strip() for x in lines[i + 2].split('\t') if x.strip() != '']
            if len(stats) >= 24 and re.match(r'^\d+:\d\d$', stats[0]):
                cur[1].append((s, lines[i + 1].strip(), dict(zip(COLS, stats))))
    return [b for b in out if b[1]]


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    for mid, path in GAMES:
        m = c.execute('select team_a_id a, team_b_id b from matches where id=?', (mid,)).fetchone()
        names = {r['id']: r['name_ar'] for r in c.execute(
            'select id,name_ar from teams where id in (?,?)', (m['a'], m['b']))}
        bs = blocks(path)
        assert len(bs) == 2, (mid, len(bs))
        rows = []
        for header, players in bs:
            want = 'الأهلي' if header.startswith('Ahly') else 'سبورتنج'
            tid = [k for k, v in names.items() if v.startswith(want)][0]
            for order, (no, name, d) in enumerate(players, 1):
                rows.append((mid, tid, order, no, name, d))
        print('match %d: %d player rows (%s)' % (
            mid, len(rows), ', '.join('%s=%d' % (names[t], sum(1 for r in rows if r[1] == t)) for t in names)))
        if not APPLY:
            continue
        c.execute('delete from box_scores where match_id=?', (mid,))
        for mid_, tid, order, no, name, d in rows:
            c.execute("""insert into box_scores(match_id,team_id,row_type,sort_order,jersey,name_ar,name_en,
                         minutes,fgm,fga,fg_pct,p2m,p2a,p2_pct,p3m,p3a,p3_pct,ftm,fta,ft_pct,orb,drb,trb,
                         ast,tov,st,blk,pf,fd,plus_minus,eff,pts)
                         values (?,?,'player',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (mid_, tid, order, no, name, name, d['Mins'], d['FGM'], d['FGA'], d['FG%'], d['2PM'],
                       d['2PA'], d['2P%'], d['3PM'], d['3PA'], d['3P%'], d['FTM'], d['FTA'], d['FT%'],
                       d['OFF'], d['DEF'], d['REB'], d['AST'], d['TO'], d['STL'], d['BLK'], d['PF'],
                       d['FlsOn'], d['PM'], d['Eff'], d['Pts']))
    if APPLY:
        c.commit()
        print('box_scores written')


if __name__ == '__main__':
    main()
