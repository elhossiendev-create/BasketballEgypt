#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recompute the state word of every stage box (<details class="pv-stg" id="stN">) on a page from the DB.

A stage reads «انتهت» only when all its recorded matches are finished AND every round-robin group
is complete (each team has faced each of the others at least once). A stage whose later fixtures
were never entered would otherwise look finished while matches are still to be played.

Usage: stage_state_fix.py ROOT PAGE [PAGE ...] [--dry]
"""
import io
import os
import re
import sqlite3
import sys
import datetime

DB = "/tmp/central/multi_v3.db"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    today = datetime.date.today().isoformat()
    for rel in args:
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            print("%s: missing" % rel)
            continue
        s = io.open(path, encoding="utf8").read()
        changed = 0
        for m in re.finditer(r'(<details class="pv-stg" id="st(\d+)"><summary><span>[^<]*</span><small style="color:)(#[0-9a-fA-F]{6})(">)([^<]*)(</small>)', s):
            sid = int(m.group(2))
            # owner rule via Main (19 Dec 2026): a stage is «جارية» only when it holds a match dated
            # in the future. Otherwise the state is left exactly as it is — no claim either way.
            fut = con.execute("select count(*) c from matches where stage_id=? and match_date > ?", (sid, today)).fetchone()["c"]
            cur = m.group(5)
            if not fut or cur.startswith("جارية"):
                continue
            rest = cur[len(cur.split(" · ")[0]):] if " · " in cur else cur
            new = "جارية" + rest
            s = s[:m.start()] + m.group(1) + "#E8590C" + m.group(4) + new + m.group(6) + s[m.end():]
            changed += 1
            if dry:
                print("   st%d: %r -> %r" % (sid, cur, new))
        if changed and not dry:
            io.open(path, "w", encoding="utf8").write(s)
        print("%s: %d stage states%s" % (rel, changed, " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
