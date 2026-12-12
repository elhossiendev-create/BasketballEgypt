# -*- coding: utf-8 -*-
"""Store the WBLA 2026 per-game player lines in the database.

The tournament match pages already carry each team's player table as it was read from the
official scoresheet: shirt number, name, position, minutes, points, rebounds, assists. This
script reads those tables back out of the published pages and writes one row per player into
the canonical `box_scores` table (row_type='player'), so the leaders page can be built from
every game instead of one.

Only the seven fields the sheet block actually shows are stored; steals, blocks and shooting
splits stay NULL until they are read from a sheet that carries them - nothing is inferred.

Idempotent: the rows of each match it owns are deleted and rewritten. Usage:
  wbla_boxscores.py ROOT [--db PATH]
"""
import json
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
if '--db' in sys.argv:
    DB = sys.argv[sys.argv.index('--db') + 1]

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
"""

ROW = re.compile(r'<tr><td>(\d+)</td><td>([^<]+)</td><td>([^<]*)</td><td>([\d:]+)</td>'
                 r'<td>(\d+)</td><td>(\d+)</td><td>(\d+)</td></tr>')
BLOCK = re.compile(r'<div class="wm-tmb"><h4><a class="wm-a" href="wbla-team-(\d+)\.html">')


def parse_page(path):
    s = open(path, encoding='utf-8').read()
    parts = BLOCK.split(s)
    out = []
    for i in range(1, len(parts), 2):
        team_id = int(parts[i])
        block = parts[i + 1]
        table_start = block.find('لاعبات المباراة')
        block = block[table_start:] if table_start >= 0 else block
        rows = []
        for m in ROW.finditer(block):
            rows.append(dict(jersey=m.group(1), name=m.group(2).strip(), pos=m.group(3).strip(),
                             minutes=m.group(4), pts=int(m.group(5)), trb=int(m.group(6)),
                             ast=int(m.group(7))))
        if rows:
            out.append((team_id, rows))
    return out


db = sqlite3.connect(DB)
db.executescript(SCHEMA)
db.row_factory = sqlite3.Row
tids = {r[0] for r in db.execute('select id from teams')}
matches = [r['id'] for r in db.execute(
    "select id from matches where tournament_id = 115 and status = 'finished'")]

# matches whose official lines live in wbla_official.json are authoritative: never rebuild them
# from the page tables, or a page-only parse would drop the columns the sheet carries
try:
    _off = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       'wbla_official.json'), encoding='utf-8'))
    OFFICIAL = {m['match_id'] for m in _off.get('matches', [])}
except Exception:
    OFFICIAL = set()
matches = [m for m in matches if m not in OFFICIAL]

written = 0
for mid in matches:
    p = os.path.join(ROOT, 'p', 'wbla-match-%d.html' % mid)
    if not os.path.exists(p):
        continue
    blocks = parse_page(p)
    if not blocks:
        print('  no player table on match %d' % mid)
        continue
    db.execute('delete from box_scores where match_id = ?', (mid,))
    order = 0
    for team_id, rows in blocks:
        if team_id not in tids:
            print('  team %d not in the database, skipped' % team_id)
            continue
        for r in rows:
            order += 1
            db.execute(
                'insert into box_scores(match_id, team_id, row_type, sort_order, jersey, name_ar,'
                ' name_en, minutes, pts, trb, ast) values(?,?,?,?,?,?,?,?,?,?,?)',
                (mid, team_id, 'player', order, r['jersey'], r['name'], r['name'],
                 r['minutes'], r['pts'], r['trb'], r['ast']))
            written += 1
db.commit()
n = db.execute('select count(*) from box_scores where match_id in (%s)'
               % ','.join('?' * len(matches)) if matches else 'select 0', matches).fetchone()[0]
print('wbla box scores: %d matches, %d player rows written (stored rows now: %d)'
      % (len(matches), written, n))
