#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh the match cards on a stage page (p/st-<id>.html) from the database.

The stage pages were built once and never regenerated, so a card could still show an old
kick-off time or no result after the match was played. This rewrites each card in place:
team order, score, status and time come from the DB; the map link and the date link are kept.

Usage: stage_cards_refresh.py ROOT STAGE_ID [PAGE] [--dry]
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
E = html.escape
AR_D = "٠١٢٣٤٥٦٧٨٩"


def ar(n):
    return "".join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def atime(t):
    if not t:
        return ""
    h, m = t.split(":")[:2]
    h = int(h)
    suffix = "ص" if h < 12 else "م"
    h12 = h % 12 or 12
    return "%s:%s %s" % (ar(h12), ar(m), suffix)


def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm").rstrip("/")
    stage = int(sys.argv[2])
    dry = "--dry" in sys.argv
    # an optional page lets the same rewrite run on a competition page, whose stage block carries
    # the same cards and used to keep an old score after a result was entered
    arg = [a for a in sys.argv[3:] if not a.startswith("--")]
    page = (os.path.join(root, arg[0].lstrip("/")) if arg
            else os.path.join(root, "p", "st-%d.html" % stage))
    if not os.path.exists(page):
        sys.exit("no page %s" % page)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = {r["id"]: r for r in con.execute(
        "select m.id, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover, "
        "ta.name_ar na, tb.name_ar nb, v.name_ar vn from matches m "
        "left join venues v on v.id=m.venue_id "
        "left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id "
        "where m.stage_id=?", (stage,))}

    s = io.open(page, encoding="utf8").read()
    parts = re.split(r'(?=<div class="mc)', s)
    changed = 0
    out = [parts[0]]
    for seg in parts[1:]:
        m = re.match(r'<div class="mc[^"]*" data-mu="m-(\d+)\.html">', seg)
        if not m or int(m.group(1)) not in rows:
            out.append(seg)
            continue
        mid = int(m.group(1))
        r = rows[mid]
        if not r["na"] or not r["nb"]:
            out.append(seg)
            continue
        # keep the map link and the date link of the existing card
        mp = re.search(r'<a class="mp".*?</a>', seg, re.S)
        mp_html = mp.group(0) if mp else ""
        head = re.search(r'<small><a href="m-\d+\.html">.*?</a></small>', seg, re.S)
        head_html = head.group(0) if head else ""
        fin = r["status"] == "finished" and r["score_a"] is not None and r["score_b"] is not None
        if fin:
            vs = ('<div class="vs"><span class="tb"><span class="tl">%s</span><b class="sv">%d</b></span>'
                  '<span class="vsm">–</span><span class="tb"><span class="tl">%s</span>'
                  '<b class="sv">%d</b></span></div>' % (E(r["na"]), r["score_a"], E(r["nb"]), r["score_b"]))
            stat = '<span class="fin">انتهت</span> | '
        else:
            vs = '<div class="vs"><span class="tl">%s</span> × <span class="tl">%s</span></div>' % (E(r["na"]), E(r["nb"]))
            stat = ""
        venue = (" | " + E(r["vn"])) if r["vn"] else ""
        small = '<small>%s%s%s %s</small>' % (stat, atime(r["match_time"]), venue, mp_html)
        # rebuild in place: card class, the vs block, then the small line right after it
        seg2 = re.sub(r'^<div class="mc[^"]*"', '<div class="mc%s"' % (" done" if fin else ""), seg, count=1)
        mvs = re.search(r'<div class="vs">.*?</div>', seg2, re.S)
        if not mvs:
            out.append(seg)
            continue
        seg2 = seg2[:mvs.start()] + vs + seg2[mvs.end():]
        msmall = re.search(r'<small>.*?</small>', seg2[mvs.start() + len(vs):], re.S)
        if msmall:
            a = mvs.start() + len(vs) + msmall.start()
            b = mvs.start() + len(vs) + msmall.end()
            seg2 = seg2[:a] + small + seg2[b:]
        out.append(seg2)
        changed += 1
    s2 = "".join(out)
    if not dry:
        io.open(page, "w", encoding="utf8").write(s2)
    print("%s: %d cards refreshed%s" % (os.path.basename(page), changed, " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
