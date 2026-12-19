#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the owner's source line under a group's standings table: «الجدول من الجدول الرسمي للمنطقة».

The owner (19 Dec 2026) said the tables that were entered from the region's official sheet must
carry that line under them and must not be recomputed from the database.

Usage: group_table_source_note.py ROOT GROUP_ID [GROUP_ID ...] [--dry]
"""
import io
import os
import re
import sqlite3
import sys

NOTE = '<p class="src" style="font-size:12px;color:#6b7280;margin:6px 0 14px">الجدول من الجدول الرسمي للمنطقة</p>'
DB = "/tmp/central/multi_v3.db"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    for gid in [int(a) for a in args]:
        stage = con.execute("select stage_id from groups where id=?", (gid,)).fetchone()[0]
        for rel in ("p/g-%d.html" % gid, "p/st-%d.html" % stage):
            path = os.path.join(root, rel)
            if not os.path.exists(path):
                continue
            s = io.open(path, encoding="utf8").read()
            if NOTE in s:
                print("%s: note already there" % rel)
                continue
            tbl = re.search(r"<table.*?</table>", s, re.S)
            if not tbl:
                print("%s: no table" % rel)
                continue
            s = s[:tbl.end()] + NOTE + s[tbl.end():]
            if not dry:
                io.open(path, "w", encoding="utf8").write(s)
            print("%s: note added%s" % (rel, " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
