#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply the official federation poster's women's times and halls to stage 168.

The federation posts one poster per game day with two times per match: the gold one is the
men's Martabet league and the white one is the women's league (see the poster legend).
This script takes the women's time + hall per match and writes them to the match row.

Usage: murtabit_women_poster_apply.py POSTER_JSON [--dry]
"""
import json
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
STAGE = 168


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: murtabit_women_poster_apply.py POSTER_JSON [--dry]")
    data = json.load(open(sys.argv[1]))
    dry = "--dry" in sys.argv
    date = data["date"]
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    names = {r["name_ar"]: r["id"] for r in cur.execute(
        "select distinct t.id, t.name_ar from matches m join teams t "
        "on t.id in (m.team_a_id, m.team_b_id) where m.stage_id=?", (STAGE,))}
    changed = same = 0
    for m in data["matches"]:
        a, b = names[m["home"]], names[m["away"]]
        row = cur.execute(
            "select * from matches where stage_id=? and match_date=? and "
            "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
            (STAGE, date, a, b, b, a),
        ).fetchone()
        if not row:
            print("MISSING %s %s-%s" % (date, m["home"], m["away"]))
            continue
        diffs = []
        if row["match_time"] != m["time"]:
            diffs.append("time %s->%s" % (row["match_time"], m["time"]))
        if row["venue_id"] != m["venue_id"]:
            diffs.append("venue %s->%s" % (row["venue_id"], m["venue_id"]))
        if not diffs:
            same += 1
            print("ok   m-%d %s × %s %s %s" % (row["id"], m["home"], m["away"], m["time"], m["venue"]))
            continue
        if not dry:
            cur.execute(
                "update matches set match_time=?, venue_id=?, notes=? where id=?",
                (m["time"], m["venue_id"],
                 "توقيت وصالة السيدات من بوستر الاتحاد الرسمي (%s)" % date, row["id"]),
            )
        changed += 1
        print("fix  m-%d %s × %s : %s" % (row["id"], m["home"], m["away"], ", ".join(diffs)))
    if not dry:
        con.commit()
    print("\n%s: %d corrected, %d already matching" % ("DRY" if dry else "APPLIED", changed, same))


if __name__ == "__main__":
    main()
