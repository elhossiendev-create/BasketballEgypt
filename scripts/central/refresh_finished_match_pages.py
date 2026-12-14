# -*- coding: utf-8 -*-
"""Rebuild the Arabic match page of any finished WBLA match whose page does not show the score.

The page generator that writes p/m-<id>.html (scripts/central/seo_pages.py) is disabled in the
nightly build, so a match whose result is recorded in the database keeps a page that still says
"موعد ومكان مباراة" with no result. This step finds exactly those pages and rebuilds only them,
through the same generator, scoped to those match ids. Afterwards the quarter block, the winner
marks and the team-name split are re-applied, so a rebuilt page looks like every other page.

Scope: tournament 115 (WBLA 2026) by default, because other competitions' match pages carry extra
blocks written by their own scripts that a rebuild would drop. Stale pages elsewhere are reported,
never touched. Idempotent: a page that already shows its score is left alone.

Usage: refresh_finished_match_pages.py [ROOT] [--apply] [--all]
"""
import io
import os
import re
import sqlite3
import subprocess
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
ALL = '--all' in sys.argv
DB = os.environ.get('DB_PATH', '/tmp/central/multi_v3.db')
S = os.path.join(ROOT, 'scripts', 'central')
WBLA = 115
AR_D = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def shows_score(path, a, b):
    if not os.path.exists(path):
        return False
    t = io.open(path, encoding='utf-8', errors='replace').read()
    def has(v):
        return ('>%d<' % v) in t or ('>%s<' % ar(v)) in t or ('%d - %d' % (a, b)) in t
    return has(a) and has(b)


def main():
    con = sqlite3.connect(DB)
    q = ("select id, score_a, score_b, tournament_id from matches "
         "where status='finished' and score_a is not null and score_b is not null")
    rows = con.execute(q).fetchall()
    wbla_stale, other_stale = [], []
    for mid, a, b, tid in rows:
        page = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
        if shows_score(page, a, b):
            continue
        (wbla_stale if tid == WBLA else other_stale).append(mid)
    print('finished matches %d | WBLA pages without their score %d | other competitions %d'
          % (len(rows), len(wbla_stale), len(other_stale)))
    if other_stale:
        print('  (not touched, their own scripts own those pages): %s' % other_stale[:12])
    targets = sorted(set(wbla_stale) | (set(other_stale) if ALL else set()))
    if not targets:
        return
    if not APPLY:
        print('  would rebuild: %s' % targets[:20])
        return
    src_path = os.path.join(S, 'seo_pages.py')
    src = io.open(src_path, encoding='utf8').read()
    mloop = "for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:\n"
    assert mloop in src, 'seo_pages.py match loop changed'
    src = src.replace(mloop, mloop + "    if mid not in ONLY_M: continue\n", 1)
    gloop = "for gid,gn,stn,tid,tn,sea,rn,ra,_ in G:\n"
    assert gloop in src, 'seo_pages.py group loop changed'
    src = src.replace(gloop, gloop + "    if gid not in ONLY_G: continue\n", 1)
    # never touch the champion table: the scoped run has no champion data of its own
    champ = 'c.execute("create table if not exists tournament_champion'
    assert champ in src, 'seo_pages.py champion block changed'
    src = src.replace(champ, 'sys.exit(0)\n' + champ, 1)
    src = ("import os,sys\nONLY_M=set(int(x) for x in os.environ.get('ONLY_MIDS','').split(',') if x.strip())\n"
           "ONLY_G=set([-1])\n" + src)
    patched = os.path.join('/tmp/central', 'seo_refresh_only.py')
    io.open(patched, 'w', encoding='utf8').write(src)
    env = dict(os.environ, ONLY_MIDS=','.join(str(x) for x in targets), PYTHONPATH='/tmp/central')
    r = subprocess.run([sys.executable, patched, ROOT], env=env, capture_output=True, text=True)
    print('  generator:', (r.stdout or '').strip()[-160:], (r.stderr or '').strip()[-200:], 'rc', r.returncode)
    for step in ('wbla_quarters_block.py', 'winner_marks.py', 'team_name_split.py', 'normalize_hreflang.py'):
        p = os.path.join(S, step)
        if not os.path.exists(p):
            continue
        r2 = subprocess.run([sys.executable, p, ROOT], capture_output=True, text=True)
        print('  %-24s %s' % (step, (r2.stdout or '').strip()[-120:]))


if __name__ == '__main__':
    main()
