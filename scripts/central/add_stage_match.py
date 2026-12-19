#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add one fixture that is missing from a stage, then rebuild what shows it.

Used when a match exists in the official schedule but was never entered: it inserts the row,
builds its match page through the site's own generator, adds its card to the stage page and
refreshes the stage's tables. It never guesses: date, time, both teams and the venue must be
given, and the teams must already belong to the stage.

Usage: add_stage_match.py ROOT STAGE_ID --a "الغابة" --b "بلاتينيوم" --date 2026-12-20 \
         --time 16:00 --venue "صالة جامعة عين شمس" [--group 298] [--dry]
"""
import datetime
import io
import os
import sqlite3
import subprocess
import sys

DB = "/tmp/central/multi_v3.db"


def opt(name):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == "--" + name and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith("--" + name + "="):
            return a.split("=", 1)[1]
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    stage = int(args[0])
    a, b = opt("a"), opt("b")
    date, time = opt("date"), opt("time")
    venue = opt("venue")
    group = opt("group")
    missing = [k for k, v in (("a", a), ("b", b), ("date", date), ("time", time), ("venue", venue)) if not v]
    if missing:
        sys.exit("missing: " + ", ".join(missing) + " — nothing is invented, give every value")
    try:
        datetime.date(*[int(x) for x in date.split("-")])
    except Exception:
        sys.exit("bad --date, expected yyyy-mm-dd")
    if len(time.split(":")) != 2:
        sys.exit("bad --time, expected HH:MM (24h)")

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    teams = {r["name_ar"]: r["id"] for r in con.execute(
        "select distinct t.id, t.name_ar from matches m join teams t on t.id in (m.team_a_id, m.team_b_id) "
        "where m.stage_id=?", (stage,))}
    for nm in (a, b):
        if nm not in teams:
            sys.exit("team %r is not in stage %d (teams: %s)" % (nm, stage, ", ".join(sorted(teams))))
    vrow = con.execute("select id, map_url from venues where name_ar=?", (venue,)).fetchone()
    if not vrow:
        sys.exit("venue %r not found — pick an existing venue row, do not create one" % venue)
    gid = int(group) if group else None
    if gid is None:
        g = con.execute("select id from groups where stage_id=? order by id limit 1", (stage,)).fetchone()
        gid = g["id"] if g else None
    dup = con.execute("select id from matches where stage_id=? and team_a_id=? and team_b_id=? and match_date=?",
                      (stage, teams[a], teams[b], date)).fetchone()
    if dup:
        sys.exit("already there: m-%d" % dup["id"])
    if dry:
        print("would add: %s × %s on %s %s at %s (stage %d, group %s)" % (a, b, date, time, venue, stage, gid))
        return
    cur = con.execute("insert into matches(tournament_id, stage_id, group_id, match_date, match_time, venue_id, "
                      "team_a_id, team_b_id, status, is_walkover) "
                      "select tournament_id, ?, ?, ?, ?, ?, ?, ?, 'scheduled', 0 from stages where id=?",
                      (stage, gid, date, time, vrow["id"], teams[a], teams[b], stage))
    mid = cur.lastrowid
    con.commit()
    print("added m-%d" % mid)
    subprocess.run([sys.executable, os.path.join(root, "scripts/central/mk_match_pages_only.py"), root, str(mid)], check=False)
    subprocess.run([sys.executable, os.path.join(root, "scripts/central/stage_cards_add.py"), root, str(stage)], check=False)


if __name__ == "__main__":
    main()
