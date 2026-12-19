#!/usr/bin/env python3
"""Sync the official Egypt Martabet League "Women" schedule/results
(Genius platform, competition 50118) into stage 168 of tournament 87.

Rules:
  * official source is the reference: scores and home/away orientation come from it;
  * a match is identified by date + the two teams (either orientation);
  * an existing row found with the teams reversed gets its teams and scores swapped;
  * a match that is not in the DB is inserted (never a duplicate);
  * nothing is deleted, nothing is invented: a match without an official score
    is stored as scheduled with empty scores.

Usage: murtabit_women_sync.py DATA_JSON [--dry]
"""
import json
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
STAGE = 168
TOUR = 87


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: murtabit_women_sync.py DATA_JSON [--dry]")
    data = json.load(open(sys.argv[1]))
    dry = "--dry" in sys.argv

    venues = data["venues"]
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    ids = {}
    for r in cur.execute(
        "select distinct t.id, t.name_ar from matches m join teams t "
        "on t.id in (m.team_a_id, m.team_b_id) where m.stage_id=?", (STAGE,)
    ):
        ids[r["name_ar"]] = r["id"]

    missing = sorted({n for m in data["matches"] for n in (m["home"], m["away"])} - set(ids))
    if missing:
        sys.exit("teams not found in stage %d: %s" % (STAGE, ", ".join(missing)))

    added = fixed = filled = kept = retimed = 0
    for m in data["matches"]:
        a, b = ids[m["home"]], ids[m["away"]]
        rows = cur.execute(
            "select * from matches where stage_id=? and match_date=? and "
            "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
            (STAGE, m["date"], a, b, b, a),
        ).fetchall()
        if len(rows) > 1:
            sys.exit("ambiguous match %s %s-%s" % (m["date"], m["home"], m["away"]))

        if rows:
            r = rows[0]
            changed = []
            if r["team_a_id"] != a:
                cur.execute(
                    "update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=? where id=?",
                    (a, b, r["score_b"], r["score_a"], r["id"]),
                )
                fixed += 1
                changed.append("orientation")
            if m.get("time") and r["match_time"] != m["time"]:
                cur.execute("update matches set match_time=? where id=?", (m["time"], r["id"]))
                retimed += 1
                changed.append("time")
            if m["sa"] is not None:
                if r["score_a"] != m["sa"] or r["score_b"] != m["sb"] or r["status"] != "finished":
                    cur.execute(
                        "update matches set score_a=?, score_b=?, status='finished', "
                        "result_missing=0 where id=?",
                        (m["sa"], m["sb"], r["id"]),
                    )
                    filled += 1
                    changed.append("score")
            if not changed:
                kept += 1
            if not dry and changed:
                cur.execute(
                    "update matches set notes=coalesce(nullif(notes,''),?) where id=?",
                    ("نتيجة رسمية من منصة الاتحاد (Genius، مسابقة 50118)", r["id"]),
                )
            print("%s m-%s %s %s %s-%s %s" % (
                "fix" if changed else "ok ", r["id"], m["date"], m["home"], m["sa"], m["sb"],
                ",".join(changed) or "unchanged"))
        else:
            status = "finished" if m["sa"] is not None else "scheduled"
            if not dry:
                cur.execute(
                    "insert into matches (tournament_id, stage_id, match_date, match_time, venue_id, "
                    "team_a_id, team_b_id, score_a, score_b, status, is_walkover, result_missing, version, notes) "
                    "values (?,?,?,?,?,?,?,?,?,?,0,0,1,?)",
                    (TOUR, STAGE, m["date"], m["time"], venues.get(m["home"]), a, b,
                     m["sa"], m["sb"], status,
                     "مصدر رسمي: منصة الاتحاد (Genius، مسابقة 50118)"),
                )
            added += 1
            print("new m-? %s %s %s %s-%s %s" % (m["date"], m["home"], m["away"], m["sa"], m["sb"], status))

    if not dry:
        con.commit()
    print("\n%s: added %d, orientation fixed %d, scores filled %d, times corrected %d, unchanged %d"
          % ("DRY" if dry else "APPLIED", added, fixed, filled, retimed, kept))


if __name__ == "__main__":
    main()
