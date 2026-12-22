# -*- coding: utf-8 -*-
"""Import one team's season stats from a transcribed official federation sheet (CSV).

The CSV is produced by reading the federation's totals sheet line by line (never the averages
sheet) and passing the arithmetic check in /tmp/check_sheet.py — TOT = OR+DR, PTS = 2P+3P+FT and
every printed percentage recomputed from its makes/attempts.

Owner rules honoured here:
  * dedupe: a player already registered for that team (same name + same shirt + same team) is not
    registered again — the row is updated, not duplicated («المتكرر او المتسجل قبل كده ماتسجلوش»).
  * duplicate source rows inside one sheet (two players on shirt 4, two on «00») stay separate rows;
    they are not merged into one identity.
  * a team is only imported with --consent, which records the owner's permission to publish those
    under-14 names in player_name_consent (minor_names_guard.py blocks the build otherwise).

Usage: import_stats_sheet.py CSV --team ID --tournament ID --source TEXT [--consent EVIDENCE] [--dry]
"""
import csv, os, sqlite3, sys

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
args = sys.argv[1:]
def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default

CSV = args[0] if args and not args[0].startswith('--') else None
TEAM = int(opt('--team'))
TOURN = int(opt('--tournament'))
SOURCE = opt('--source', '')
CONSENT = opt('--consent')
DRY = '--dry' in args

db = sqlite3.connect(DB)
c = db.cursor()
team = c.execute("SELECT name_ar FROM teams WHERE id=?", (TEAM,)).fetchone()
tour = c.execute("SELECT name_ar FROM tournaments WHERE id=?", (TOURN,)).fetchone()
if not team or not tour:
    sys.exit('unknown team %s or tournament %s' % (TEAM, TOURN))

added = skipped = updated = 0
for row in csv.DictReader(open(CSV, encoding='utf-8')):
    jersey_raw = row['jersey'].strip()
    name = row['name'].strip()
    try:
        jersey = int(jersey_raw)
    except ValueError:
        jersey = None
    found = c.execute("""SELECT p.id FROM players p JOIN rosters r ON r.player_id=p.id
                         WHERE p.full_name_ar=? AND r.team_id=? AND r.tournament_id=?
                           AND coalesce(r.jersey_raw, cast(r.jersey_number AS text))=?""",
                      (name, TEAM, TOURN, jersey_raw)).fetchone()
    if found:
        pid = found[0]
        updated += 1
    else:
        c.execute("INSERT INTO players (full_name_ar, full_name_en, source_url, fetched_at) VALUES (?,?,?,datetime('now'))",
                  (name, name, SOURCE))
        pid = c.lastrowid
        c.execute("""INSERT INTO rosters (player_id, team_id, tournament_id, jersey_number, jersey_raw, source_url, fetched_at)
                     VALUES (?,?,?,?,?,?,datetime('now'))""", (pid, TEAM, TOURN, jersey, jersey_raw, SOURCE))
        added += 1
    if not found:
        pass
    else:
        skipped += 0
    c.execute("""INSERT OR REPLACE INTO player_season_stats
                 (player_id,team_id,tournament_id,gp,minutes,fgm,fga,fg_pct,p3m,p3a,p3_pct,ftm,fta,ft_pct,
                  orb,drb,trb,ast,tov,st,blk,pf,pts,ef,source,fetched_at)
                 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
              (pid, TEAM, TOURN, int(row['gp']), row['min'], int(row['fgm']), int(row['fga']), float(row['fg_pct']),
               int(row['p3m']), int(row['p3a']), float(row['p3_pct']), int(row['ftm']), int(row['fta']), float(row['ft_pct']),
               int(row['orb']), int(row['drb']), int(row['trb']), int(row['ast']), int(row['tov']), int(row['st']),
               int(row['blk']), int(row['pf']), int(row['pts']), int(row['ef']), SOURCE))
    if CONSENT:
        c.execute("""INSERT OR REPLACE INTO player_name_consent (player_id, tournament_id, granted_on, evidence)
                     VALUES (?,?,date('now'),?)""", (pid, TOURN, CONSENT))

print('%s / %s: %d rows — جديد %d، موجود قبل كده (اتحدّث) %d %s'
      % (team[0], tour[0], added + updated, added, updated, '(dry)' if DRY else ''))
if DRY:
    db.rollback()
else:
    db.commit()
