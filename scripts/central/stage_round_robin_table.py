#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round-robin table for a stage, with the head-to-head tie-break, injected into its page.

Points: win 2, loss 1 (the federation's system used across the site).
Tie-break (owner via Main, 19 Dec 2026): among teams level on points, the score difference in
the matches between those teams decides — not the overall difference; two legs are added.

Usage: stage_round_robin_table.py ROOT STAGE_ID [--dry]
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
E = html.escape
MARK_A, MARK_B = "<!--RRT-->", "<!--/RRT-->"
AR_D = "٠١٢٣٤٥٦٧٨٩"


def ar(n):
    return "".join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm").rstrip("/")
    stage = int(sys.argv[2])
    dry = "--dry" in sys.argv
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    names = {r["id"]: r["name_ar"] for r in cur.execute("select id,name_ar from teams")}
    ms = [r for r in cur.execute(
        "select team_a_id a, team_b_id b, score_a sa, score_b sb, status st from matches "
        "where stage_id=?", (stage,)) if r["a"] and r["b"]]
    st = {}
    for m in ms:
        for t in (m["a"], m["b"]):
            st.setdefault(t, dict(p=0, w=0, l=0, pf=0, pa=0))
        if m["st"] != "finished" or m["sa"] is None:
            continue
        a, b, sa, sb = m["a"], m["b"], m["sa"], m["sb"]
        st[a]["p"] += 1; st[b]["p"] += 1
        st[a]["pf"] += sa; st[a]["pa"] += sb
        st[b]["pf"] += sb; st[b]["pa"] += sa
        if sa > sb:
            st[a]["w"] += 1; st[b]["l"] += 1
        else:
            st[b]["w"] += 1; st[a]["l"] += 1
    if not st:
        sys.exit("no matches in stage %d" % stage)
    pts = {t: st[t]["w"] * 2 + st[t]["l"] for t in st}

    def h2h(t):
        rivals = {x for x in st if pts[x] == pts[t]} - {t}
        d = 0
        for m in ms:
            if m["st"] != "finished" or m["sa"] is None:
                continue
            if t == m["a"] and m["b"] in rivals:
                d += m["sa"] - m["sb"]
            elif t == m["b"] and m["a"] in rivals:
                d += m["sb"] - m["sa"]
        return d

    order = sorted(st, key=lambda t: (-pts[t], -h2h(t), -(st[t]["pf"] - st[t]["pa"]), -st[t]["pf"]))
    th = 'style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff;font-size:14px"'
    td = 'style="border:1px solid #ddd;padding:7px;font-size:14px"'
    out = ['<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">جدول الدورة المجمعة</h2>',
           '<div style="overflow-x:auto"><table class="rrt" style="width:100%;border-collapse:collapse;text-align:center">',
           '<thead><tr>']
    for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'):
        out.append('<th %s>%s</th>' % (th, h))
    out.append('</tr></thead><tbody>')
    for i, t in enumerate(order, 1):
        diff = st[t]["pf"] - st[t]["pa"]
        ds = ("+" + ar(diff)) if diff > 0 else (ar(diff) if diff < 0 else "٠")
        out.append('<tr><td %s>%s</td><td %s>%s</td><td %s>%s</td><td %s>%s</td><td %s>%s</td>'
                   '<td %s>%s</td><td %s>%s</td><td %s>%s</td><td %s><b>%s</b></td></tr>'
                   % (td, ar(i), td, E(names[t]), td, ar(st[t]["p"]), td, ar(st[t]["w"]),
                      td, ar(st[t]["l"]), td, ar(st[t]["pf"]), td, ar(st[t]["pa"]), td, ds,
                      td, ar(pts[t])))
    out.append('</tbody></table></div>')
    out.append('<p style="font-size:13px;color:#5A6A80;margin:4px 0 0">فوز نقطتان وخسارة نقطة، '
               'والتعادل في النقاط بيتحسم بفارق الاسكور في الماتشات المباشرة بين الفريقين.</p>')
    block = MARK_A + "".join(out) + MARK_B

    pages = [os.path.join(root, "p", "st-%d.html" % stage)]
    for a in sys.argv:
        if a.startswith("--also="):
            pages.append(os.path.join(root, a.split("=", 1)[1]))

    for page in pages:
        if not os.path.exists(page):
            print("missing %s" % page)
            continue
        s = io.open(page, encoding="utf8").read()
        s = re.sub(MARK_A + ".*?" + MARK_B, "", s, flags=re.S)
        anchor = re.search(r'<h2[^>]*>\s*المباريات\s*</h2>', s)
        if anchor:
            s = s[:anchor.start()] + block + s[anchor.start():]
        else:
            ch = s.find("<!--/ELCH-->")
            if ch > 0:
                pos = ch + len("<!--/ELCH-->")
                s = s[:pos] + block + s[pos:]
            else:
                print("no anchor in %s" % page)
                continue
        if not dry:
            io.open(page, "w", encoding="utf8").write(s)
        print("%s: table of %d teams injected%s" % (os.path.basename(page), len(order), " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
