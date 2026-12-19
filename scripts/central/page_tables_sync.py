#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sync the standings tables embedded in a competition page with the database.

Some competition pages carry their own hand-built group tables (not the g-<id> pages), so a
result entered later leaves those tables behind. This finds each <table class="stt"> whose team
names match a group in the database, rewrites the numbers and re-orders the rows by rank.

Usage: page_tables_sync.py PAGE GROUP_ID [GROUP_ID ...] [--dry]
"""
import html
import io
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
E = html.escape
TD = 'style="border:1px solid #ddd;padding:8px;font-size:15px"'


def main():
    page = sys.argv[1]
    gids = [int(x) for x in sys.argv[2:] if x.isdigit()]
    dry = "--dry" in sys.argv
    con = sqlite3.connect(DB)
    cur = con.cursor()
    groups = {}
    for gid in gids:
        rows = cur.execute(
            "select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.pts "
            "from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",
            (gid,)).fetchall()
        groups[frozenset(r[1] for r in rows)] = rows

    s = io.open(page, encoding="utf8").read()
    changed = 0
    only = None
    for a in sys.argv:
        if a.startswith("--index="):
            only = {int(x) for x in a.split("=", 1)[1].split(",") if x.strip()}
    for pos, m in enumerate(list(re.finditer(r'<table class="stt".*?</table>', s, re.S)), 1):
        block = m.group(0)
        if only and pos not in only:
            continue
        names = re.findall(r'<a class="tl"[^>]*>([^<]+)</a>', block)
        key = frozenset(names)
        if key not in groups:
            continue
        rows = groups[key]
        head = block[:block.index("<tbody>") + len("<tbody>")]
        new_rows = []
        for rank, name, p, w, l, pf, pa, pts in rows:
            diff = pf - pa
            diff_s = ("+%d" % diff) if diff > 0 else ("%d" % diff if diff < 0 else "0")
            new_rows.append(
                '<tr><td %s>%d</td><td %s><a class="tl" href="%s">%s</a></td>'
                '<td %s>%d</td><td %s>%d</td><td %s>%d</td><td %s>%d</td>'
                '<td %s>%d</td><td %s>%s</td><td %s>%d</td></tr>'
                % (TD, rank, TD, _link(block, name), E(name), TD, p, TD, w, TD, l,
                   TD, pf, TD, pa, TD, diff_s, TD, pts))
        new_block = head + "".join(new_rows) + "</tbody></table>"
        if new_block != block:
            s = s.replace(block, new_block, 1)
            changed += 1
    if not dry:
        io.open(page, "w", encoding="utf8").write(s)
    print("%s: %d tables synced%s" % (page.split("/")[-1], changed, " (dry)" if dry else ""))


def _link(block, name):
    m = re.search(r'<a class="tl" href="([^"]+)">%s</a>' % re.escape(name), block)
    return m.group(1) if m else "#"


if __name__ == "__main__":
    main()
