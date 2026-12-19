#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Placement-group tables with the head-to-head tie-break the owner asked for (19 Dec 2026).

Rule (owner via Main, 19 Dec 2026): in the placement groups (5-8, 9-12, 13-16 ...) a tie on
points is broken by the score difference in the matches between the tied teams themselves —
not by the overall point difference. When two teams met twice (there and back), the two
matches are added together.

The table is computed over every finished match between the group's teams in that tournament
(so both rounds count), which is what produces the final placement.

Usage: placement_h2h.py [--write] [--tournament N]
  without --write it only prints what it finds (ties, current order, new order)
"""
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
PLACE = re.compile(r"الترتيب من|المراكز \d+\s*-\s*\d+|الخامس إلى الثامن|المراكز 5-8|المراكز 9-16")


def main():
    write = "--write" in sys.argv
    only_t = None
    for a in sys.argv:
        if a.startswith("--tournament="):
            only_t = int(a.split("=", 1)[1])
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    q = ("select g.id gid, g.name_ar gname, g.stage_id sid, s.tournament_id tid, t.name_ar tname "
         "from groups g join stages s on s.id=g.stage_id join tournaments t on t.id=s.tournament_id")
    groups = [r for r in cur.execute(q) if PLACE.search(r["gname"] or "")]
    if only_t:
        groups = [g for g in groups if g["tid"] == only_t]

    for g in groups:
        teams = [r["team_id"] for r in cur.execute(
            "select team_id from group_teams where group_id=?", (g["gid"],))]
        if len(teams) < 2:
            teams = [r[0] for r in cur.execute(
                "select distinct team_a_id from matches where group_id=? "
                "union select distinct team_b_id from matches where group_id=?", (g["gid"], g["gid"]))]
        tset = set(teams)
        names = {r["id"]: r["name_ar"] for r in cur.execute("select id,name_ar from teams")}
        ms = [r for r in cur.execute(
            "select team_a_id a, team_b_id b, score_a sa, score_b sb from matches "
            "where tournament_id=? and status='finished' and score_a is not null", (g["tid"],))
            if r["a"] in tset and r["b"] in tset]
        if not ms:
            continue
        st = {t: dict(p=0, w=0, l=0, pf=0, pa=0) for t in tset}
        for m in ms:
            a, b, sa, sb = m["a"], m["b"], m["sa"], m["sb"]
            st[a]["p"] += 1; st[b]["p"] += 1
            st[a]["pf"] += sa; st[a]["pa"] += sb
            st[b]["pf"] += sb; st[b]["pa"] += sa
            if sa > sb:
                st[a]["w"] += 1; st[b]["l"] += 1
            else:
                st[b]["w"] += 1; st[a]["l"] += 1
        pts = {t: st[t]["w"] * 2 + st[t]["l"] for t in tset}

        def h2h(t, rivals):
            d = 0
            for m in ms:
                a, b, sa, sb = m["a"], m["b"], m["sa"], m["sb"]
                if t == a and b in rivals:
                    d += sa - sb
                elif t == b and a in rivals:
                    d += sb - sa
            return d

        order = sorted(tset, key=lambda t: (-pts[t], -h2h(t, {x for x in tset if pts[x] == pts[t]} - {t}),
                                            -(st[t]["pf"] - st[t]["pa"]), -st[t]["pf"]))
        tied = {}
        for t in tset:
            tied.setdefault(pts[t], []).append(t)
        ties = {k: v for k, v in tied.items() if len(v) > 1}
        cur_order = [r["team_id"] for r in cur.execute(
            "select team_id from standings where group_id=? order by rank", (g["gid"],))]
        cur_order = [t for t in cur_order if t in tset]
        changed = cur_order != order
        if not ties and not changed:
            continue
        print("\n== group %d (%s) tour %d — %d matches, %d teams" % (g["gid"], g["gname"], g["tid"], len(ms), len(tset)))
        for t in order:
            print("   %-22s p%d w%d l%d pts%d diff%+d h2h%+d" % (
                names[t], st[t]["p"], st[t]["w"], st[t]["l"], pts[t],
                st[t]["pf"] - st[t]["pa"], h2h(t, {x for x in tset if pts[x] == pts[t]} - {t})))
        if ties:
            for k, v in ties.items():
                print("   TIE at %d pts: %s%s" % (k, "، ".join(names[t] for t in v),
                                                  "  (>2 teams)" if len(v) > 2 else ""))
        if changed:
            print("   ORDER CHANGES: was %s -> now %s" % (
                [names[t] for t in cur_order], [names[t] for t in order]))
            if write:
                for rank, t in enumerate(order, 1):
                    cur.execute("update standings set rank=? where group_id=? and team_id=?", (rank, g["gid"], t))
                con.commit()
                print("   written")
    if write:
        print("\nstandings ranks updated")


if __name__ == "__main__":
    main()
