#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the owner's line under a table whose top place is shared: «المركز الأول يحتاج مباراة فاصلة لتحديد البطل».

Owner rule (19 Dec 2026): a tie on points at the top of a deciding group is settled by a play-off
match, never by picking a champion from the table. The line goes under that group's table only.

Usage: tie_playoff_note.py ROOT GROUP_ID [GROUP_ID ...] [--dry]
"""
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
NOTE = '<p class="rrt-note" style="font-size:13px;color:#8a3b00;background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:8px 12px;margin:8px 0 14px">المركز الأول يحتاج مباراة فاصلة لتحديد البطل</p>'


def cell_text(seg):
    return re.sub(r"<[^>]+>", "", seg).strip()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    for gid in [int(a) for a in args]:
        rows = list(con.execute("select t.name_ar n from standings s join teams t on t.id=s.team_id where s.group_id=?", (gid,)))
        names = {r["n"] for r in rows}
        stage = con.execute("select stage_id from groups where id=?", (gid,)).fetchone()[0]
        extra = [x.split("=",1)[1] for x in sys.argv[1:] if x.startswith("--page=")]
        for rel in tuple("p/g-%d.html" % gid for _ in (0,)) + ("p/st-%d.html" % stage,) + tuple(extra):
            path = os.path.join(root, rel)
            if not os.path.exists(path):
                continue
            s = io.open(path, encoding="utf8").read()
            done = 0
            for t in reversed(list(re.finditer(r"<table.*?</table>", s, re.S))):
                inside = set()
                for tr in re.findall(r"<tr[^>]*>.*?</tr>", t.group(0), re.S):
                    tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
                    if len(tds) >= 2:
                        inside.add(cell_text(tds[1]))
                if inside and inside <= names:
                    if NOTE in s[t.end():t.end() + 80]:
                        continue
                    s = s[:t.end()] + NOTE + s[t.end():]
                    done += 1
            if done:
                if not dry:
                    io.open(path, "w", encoding="utf8").write(s)
                print("%s: note added (%d table)%s" % (rel, done, " (dry)" if dry else ""))
            else:
                print("%s: no matching table" % rel)


if __name__ == "__main__":
    main()
