#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill the one combined standings table a tournament page shows for a stage that has several groups.

The tournament hub page (p/c-*.html) prints a single table per stage listing every team of the
stage. When the stage is split into groups the rows come group by group (group 1's ranking, then
group 2's), numbered continuously, with each team's own figures from its group's standings.

Usage: stage_combined_table.py ROOT PAGE STAGE_ID [--dry]
"""
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
TD = '<td style="border:1px solid #bbb;padding:4px">%s</td>'


def diff(n):
    n = n or 0
    return "\u200e+%d\u200e" % n if n > 0 else "\u200e%d\u200e" % n


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    rel, stage = args[0], int(args[1])
    path = os.path.join(root, rel)
    s = io.open(path, encoding="utf8").read()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = []
    for g in con.execute("select id from groups where stage_id=? order by id", (stage,)):
        rows += list(con.execute(
            "select s.team_id, t.name_ar name, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts "
            "from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank", (g["id"],)))
    if not rows:
        print("st-%d: no standings" % stage)
        return
    sec = re.search(r'<details[^>]*id="st%d"' % stage, s)
    if not sec:
        print("st-%d: section not found" % stage)
        return
    nxt = re.search(r'<details[^>]*class="[^"]*stg[^"]*"[^>]*id="st\d+"', s[sec.end():])
    stop = sec.end() + nxt.start() if nxt else len(s)
    block = s[sec.start():stop]
    tbl = re.search(r"<table.*?</table>", block, re.S)
    if not tbl:
        print("st-%d: no table" % stage)
        return
    links = {}
    for r in rows:
        m = re.search(r'<a href="([^"]+)"[^>]*>%s</a>' % re.escape(r["name"]), tbl.group(0))
        if m:
            links[r["team_id"]] = m.group(1)
    out = ['<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>']
    for h in ("#", "الفريق", "لعب", "فوز", "خسارة", "له", "عليه", "الفارق", "النقاط"):
        out.append('<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>' % h)
    out.append("</tr></thead><tbody>")
    for k, r in enumerate(rows, 1):
        href = links.get(r["team_id"])
        nm = '<a href="%s">%s</a>' % (href, r["name"]) if href else r["name"]
        out.append("<tr>" + TD % k + TD % nm + TD % r["played"] + TD % r["wins"] + TD % r["losses"] +
                   TD % r["pf"] + TD % r["pa"] + TD % diff(r["diff"]) + TD % ("<b>%d</b>" % r["pts"]) + "</tr>")
    out.append("</tbody></table>")
    block = block[:tbl.start()] + "".join(out) + block[tbl.end():]
    s = s[:sec.start()] + block + s[stop:]
    if not dry:
        io.open(path, "w", encoding="utf8").write(s)
    print("%s st-%d: %d rows%s" % (rel, stage, len(rows), " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
