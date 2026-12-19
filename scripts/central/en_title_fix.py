#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the English name into the <title> and headings of an English page that still shows Arabic.

Owner decision (19 Dec 2026): English pages carry the English name of the team / venue / club —
the official form where one exists, otherwise the usual transliteration (teams.name_en,
names_en for venues and clubs).

Usage: en_title_fix.py ROOT [--dry]
"""
import glob
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
AR = re.compile(r"[\u0600-\u06FF]")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = (args[0] if args and args[0].startswith("/") else "/tmp/gm").rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    team = {r["id"]: (r["name_ar"], r["name_en"]) for r in con.execute("select id,name_ar,name_en from teams where coalesce(name_en,'')<>''")}
    venue = {r["id"]: (r["name_ar"], r["name_en"]) for r in con.execute("select id,name_ar,name_en from names_en where kind='venue' and coalesce(name_en,'')<>''")}
    club = {r["id"]: (r["name_ar"], r["name_en"]) for r in con.execute("select id,name_ar,name_en from names_en where kind='club' and coalesce(name_en,'')<>''")}
    by_ar = {}
    for r in con.execute("select name_ar,name_en from names_en where coalesce(name_en,'')<>''"):
        by_ar.setdefault(r["name_ar"], r["name_en"])
    for r in con.execute("select name_ar,name_en from teams where coalesce(name_en,'')<>''"):
        by_ar.setdefault(r["name_ar"], r["name_en"])
    fixed = 0
    for f in glob.glob(os.path.join(root, "en/p/*.html")):
        s = io.open(f, encoding="utf8").read()
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if not m or not AR.search(m.group(1)):
            continue
        base = os.path.basename(f)
        pair = None
        mm = re.match(r"t-tm-(\d+)\.html$", base)
        if mm:
            pair = team.get(int(mm.group(1)))
        if pair is None:
            mm = re.match(r"en-v-(\d+)\.html$", base)
            if mm:
                pair = venue.get(int(mm.group(1)))
        if pair is None:
            mm = re.match(r"club-.*?-?(\d+)?\.html$", base)
            if mm and mm.group(1):
                pair = club.get(int(mm.group(1)))
        if not pair:
            # fall back to the Arabic name printed in the title
            t = m.group(1)
            for ar_name, en_name in by_ar.items():
                if ar_name and ar_name in t:
                    pair = (ar_name, en_name)
                    break
        if not pair:
            continue
        ar, en = pair
        if not en:
            continue
        n = s.count(ar)
        s = s.replace(html.escape(ar), html.escape(en)).replace(ar, en)
        if n and not dry:
            io.open(f, "w", encoding="utf8").write(s)
        fixed += 1
    print("english pages renamed:", fixed, "(dry)" if dry else "")


if __name__ == "__main__":
    main()
