#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Name corrections that come from the owner (his word beats the sheet).

Owner via Main, 25 Dec 2026:
  * «حلا أحمد» — مش «هالة أحمد» (سموحة أ، تحت ١٤ ناشئات، رقم ٤): «كلمته تسبق الكشف» — نفس اللي حصل مع آمنة أحمد.
  * «عالية محمود» — مش «علياء محمود» (سموحة أ، رقم ٢٣): الكشوف تتكتب «عالية» من دلوقتي ورايح.

The corrections live in player_name_fixes.json next to this script, one entry per player:
  {"player_id": 104, "ar": "حلا أحمد", "en": "Hala Ahmed", "why": "...", "date": "2026-12-25"}
`en` is optional; when absent the English name is left as it is.

What it does, idempotently:
  1. players.full_name_ar / full_name_en
  2. box_scores.name_ar / name_en for every row of that player (the sheets' own spelling column)
  3. rebuilds the pages that print the name: box-score pages of every match he/she appears in,
     the Alexandria U14 girls stats sheets (stats_full_page.py, same flags as scripts/daily.sh),
     the player pages (u14g_alex_pages.py), the team roster pages and the tournament page.

Nothing else in the DB is touched, no record is created or deleted.

Usage: fix_player_name.py [ROOT] [--apply]
"""
import json
import os
import sqlite3
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
FIXES = os.path.join(HERE, 'player_name_fixes.json')

# the Alexandria U14 girls sheets, exactly as scripts/daily.sh builds them
STATS = [
    (39, 'smouha', 'p/smouha-u14g-finals-stats.html', 'إحصائيات الدور النهائي — سموحة ناشئات تحت ١٤ (٢٦/٢٧)'),
    (33, 'sporting', 'p/sporting-u14g-finals-stats.html', 'إحصائيات الدور النهائي — سبورتنج ناشئات تحت ١٤ (٢٦/٢٧)'),
    (38, 'gaish', 'p/gaish-u14g-finals-stats.html', 'إحصائيات الدور النهائي — الجيش ناشئات تحت ١٤ (٢٦/٢٧)'),
    (44, 'ittihad', 'p/ittihad-u14g-finals-stats.html', 'إحصائيات الدور النهائي — الاتحاد السكندري ناشئات تحت ١٤ (٢٦/٢٧)'),
]


def run(*cmd):
    print('$', ' '.join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = (r.stdout or '').strip().splitlines()
    err = (r.stderr or '').strip().splitlines()
    for line in (out + err)[-4:]:
        print('   ', line)
    if r.returncode:
        print('    !! exit', r.returncode)


def main():
    fixes = json.load(open(FIXES, encoding='utf-8'))
    if not fixes:
        print('no corrections')
        return
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    match_ids, teams = set(), set()
    for f in fixes:
        pid, ar, en = f['player_id'], f['ar'], f.get('en')
        old = c.execute('SELECT full_name_ar FROM players WHERE id=?', (pid,)).fetchone()
        if not old:
            print('!! player', pid, 'not in DB — skipped')
            continue
        rows = list(c.execute('SELECT DISTINCT match_id, team_id FROM box_scores WHERE player_id=?', (pid,)))
        match_ids |= {r['match_id'] for r in rows}
        teams |= {r['team_id'] for r in rows}
        print('player %d: %r -> %r (%d box rows, %d matches)'
              % (pid, old['full_name_ar'], ar, len(rows), len(match_ids)))
        if not APPLY:
            continue
        c.execute('UPDATE players SET full_name_ar=? WHERE id=?', (ar, pid))
        if en:
            c.execute('UPDATE players SET full_name_en=? WHERE id=?', (en, pid))
        c.execute('UPDATE box_scores SET name_ar=? WHERE player_id=?', (ar, pid))
        if en:
            c.execute('UPDATE box_scores SET name_en=? WHERE player_id=?', (en, pid))
    if not APPLY:
        print('dry run — pass --apply')
        return
    c.commit()

    if match_ids:
        run('python3', os.path.join(HERE, 'box_score_pages.py'), ROOT, *[str(m) for m in sorted(match_ids)])
    for team, key, page, title in STATS:
        if team not in teams and team not in (39, 33, 38, 44):
            continue
        run('python3', os.path.join(HERE, 'stats_full_page.py'), ROOT, '--team', str(team), '--tournament', '4',
            '--page', page, '--lang', 'ar', '--key', key, '--min-gp', '3', '--title', title,
            '--comp', 'c-alex-u14-girls.html', '--top5-tournament', '--apply')
    run('python3', os.path.join(HERE, 'u14g_alex_pages.py'), ROOT, '--apply')
    if teams:
        run('python3', os.path.join(HERE, 'team_roster_page.py'), ROOT, '4', *[str(t) for t in sorted(teams)])
    run('python3', os.path.join(HERE, 'alex_u14g_tournament.py'), ROOT)

    # nothing may keep the old spelling
    left = []
    for f in fixes:
        old_ar = f.get('old_ar')
        if not old_ar:
            continue
        for base, _, files in os.walk(os.path.join(ROOT, 'p')):
            for fn in files:
                if not fn.endswith('.html'):
                    continue
                p = os.path.join(base, fn)
                txt = open(p, encoding='utf-8', errors='ignore').read()
                if old_ar in txt:
                    left.append(os.path.relpath(p, ROOT))
    print('files still showing an old spelling:', len(left), left[:10])


if __name__ == '__main__':
    main()
