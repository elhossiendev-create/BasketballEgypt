#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Champion banner for the Cairo U14 boys Elite final (stage 270).

The site's generic champion rule only fires on a stage literally named «النهائي», so the
Elite final («نهائي دوري النخبة — ناشئين ١٤ سنة») never produced a champion. This script reads
the final from the database and writes an idempotent banner (<!--ELCH--> ... <!--/ELCH-->) at the
top of the body of the stage page and the competition page.

Usage: cairo_u14_elite_champion.py ROOT
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
STAGE = 270
E = html.escape
AR_D = "٠١٢٣٤٥٦٧٨٩"


def ar(n):
    return "".join(AR_D[int(c)] if c.isdigit() else c for c in str(n))
PAGES = ["p/st-270.html", "p/c-u14-boys.html"]


def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm").rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute(
        "select m.id, m.score_a, m.score_b, ta.name_ar na, tb.name_ar nb from matches m "
        "join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id "
        "where m.stage_id=? and m.match_date='2026-12-19' and m.status='finished' "
        "and m.score_a is not null order by m.match_time desc limit 1", (STAGE,)).fetchone()
    if not row:
        print("elite champion: no finished final yet")
        return
    win = row["na"] if row["score_a"] > row["score_b"] else row["nb"]
    banner = ('<!--ELCH--><p style="background:#E8590C;color:#fff;border-radius:10px;padding:9px 12px;'
              'font-weight:800;font-size:17px;text-align:center;margin:0 0 10px">'
              '\U0001F3C6 البطل — %s: بطولة النخبة تحت ١٤ سنة، منطقة القاهرة ٢٠٢٦/٢٠٢٧'
              ' (النهائي %s–%s)</p><!--/ELCH-->'
              % (E(win), ar(max(row["score_a"], row["score_b"])), ar(min(row["score_a"], row["score_b"]))))
    for rel in PAGES:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print("%s: missing" % rel)
            continue
        s = io.open(p, encoding="utf8").read()
        s = re.sub(r"<!--ELCH-->.*?<!--/ELCH-->", "", s, flags=re.S)
        m = re.search(r"<div class='post-body[^>]*>", s) or re.search(r"<h1[^>]*>.*?</h1>", s, re.S)
        if not m:
            print("%s: no body anchor" % rel)
            continue
        s = s[:m.end()] + banner + s[m.end():]
        io.open(p, "w", encoding="utf8").write(s)
        print("%s: champion banner = %s" % (rel, win))


if __name__ == "__main__":
    main()
