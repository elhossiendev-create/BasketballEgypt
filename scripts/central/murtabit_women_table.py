#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جدول ترتيب دوري المرتبط سيدات محسوب من نتايج المرحلة (stage 168).

نظام النقاط: فوز = 2، خسارة = 1. الترتيب: النقاط ثم فارق النقاط ثم النقاط المسجلة.
الصفحة الرسمية للمنصة مفيهاش جدول جاهز (اتأكدنا 19-12-2026)، فالجدول محسوب من النتايج.

Usage: murtabit_women_table.py ROOT
"""
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
STAGE = 168
MARK = "<!--MW_TABLE-->"
NOTE = ("الجدول محسوب من نتايج المرحلة — المصدر الرسمي للنتايج: "
        '<a href="https://ebl.web.geniussports.com/competitions/?WHurl=%2Fcompetition%2F50118%2Fschedule" '
        'rel="nofollow noopener" target="_blank">منصة الاتحاد</a>')


def table_html(rows, team_link):
    th = ('style="background:#1B2A41;color:#fff;padding:8px 6px;font-size:13px"')
    td = 'style="padding:7px 6px;border-bottom:1px solid #E5E9F0;font-size:14px"'
    out = ['<div style="overflow-x:auto;margin:6px 0 4px">',
           '<table style="width:100%;border-collapse:collapse;text-align:center">',
           '<thead><tr>',
           '<th %s>#</th><th %s style="text-align:right">الفريق</th>'
           '<th %s>لعب</th><th %s>فوز</th><th %s>خسارة</th><th %s>النقاط</th>' % (th, th, th, th, th, th),
           '</tr></thead><tbody>']
    for i, (name, tid, p, w, l, pf, pa, pts) in enumerate(rows, 1):
        nm = team_link(name, tid)
        out.append('<tr><td %s>%d</td><td %s style="text-align:right">%s</td>'
                   '<td %s>%d</td><td %s>%d</td><td %s>%d</td><td %s><b>%d</b></td></tr>'
                   % (td, i, td, nm, td, p, td, w, td, l, td, pts))
    out.append('</tbody></table></div>')
    out.append('<p style="font-size:13px;color:#5A6A80;margin:4px 0 0">%s</p>' % NOTE)
    return MARK + "\n".join(out) + "<!--/MW_TABLE-->"


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gm"
    con = sqlite3.connect(DB)
    cur = con.cursor()
    stat = {}
    for a, b, sa, sb, st in cur.execute(
        "select team_a_id, team_b_id, score_a, score_b, status from matches where stage_id=?", (STAGE,)
    ):
        for t in (a, b):
            stat.setdefault(t, dict(p=0, w=0, l=0, pf=0, pa=0))
        if st != "finished" or sa is None or sb is None:
            continue
        stat[a]["p"] += 1
        stat[b]["p"] += 1
        stat[a]["pf"] += sa
        stat[a]["pa"] += sb
        stat[b]["pf"] += sb
        stat[b]["pa"] += sa
        if sa > sb:
            stat[a]["w"] += 1
            stat[b]["l"] += 1
        else:
            stat[b]["w"] += 1
            stat[a]["l"] += 1
    names = dict(cur.execute("select id, name_ar from teams").fetchall())
    rows = []
    for tid, s in stat.items():
        rows.append((names.get(tid, "?"), tid, s["p"], s["w"], s["l"], s["pf"], s["pa"],
                     s["w"] * 2 + s["l"]))
    rows.sort(key=lambda r: (-r[7], -(r[5] - r[6]), -r[5], r[0]))

    def team_link(name, tid):
        if os.path.exists(os.path.join(root, "p", "tm-%d.html" % tid)):
            return '<a href="tm-%d.html">%s</a>' % (tid, name)
        return name

    block = table_html(rows, team_link)

    def inject(path, anchor_re):
        p = os.path.join(root, path)
        s = open(p, encoding="utf8").read()
        s = re.sub(MARK + ".*?<!--/MW_TABLE-->", "", s, flags=re.S)
        m = re.search(anchor_re, s)
        if not m:
            print("%s: anchor not found" % path)
            return
        s = s[:m.start()] + block + "\n" + s[m.start():]
        open(p, "w", encoding="utf8").write(s)
        print("%s: table injected (%d teams)" % (path, len(rows)))

    inject("p/c-premier-women.html",
           r'<h2[^>]*>\s*مباريات دوري المرتبط سيدات')
    inject("p/standings-murtabit-women.html",
           r"<div class='post-body[^>]*>")


if __name__ == "__main__":
    main()
