#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add/refresh one standings table per group on a stage page that holds several groups (p/st-<id>.html).

The stage page lists each group with a «ترتيب ونتائج <group> …» line and a team list but no table.
This inserts the group's table from the DB right after that line (or refreshes the table that
already follows it), keeping the page's usual standings style and the team links.

Usage: stage_group_tables.py ROOT STAGE_ID [STAGE_ID ...] [--dry]
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
E = html.escape
TD = '<td style="padding:6px;border-bottom:1px solid #ddd">%s</td>'
COLS = ("played", "wins", "losses", "pf", "pa", "diff", "pts")
HDR = ("#", "الفريق", "لعب", "فوز", "خسارة", "له", "عليه", "الفارق", "النقاط")


def fmt(col, r):
    v = r[col]
    if v is None:
        return "0"
    if col == "diff":
        return ("⁦+%d⁩" % v) if v > 0 else ("⁦%d⁩" % v)
    return str(v)


def table_for(rows, links):
    out = ['<table class="stt" style="width:100%;border-collapse:collapse"><thead><tr>']
    out += ['<th scope="col" style="padding:6px">%s</th>' % h for h in HDR]
    out.append("</tr></thead><tbody>")
    for k, r in enumerate(rows, 1):
        href = links.get(r["team_id"])
        nm = ('<a href="%s">%s</a>' % (href, E(r["name"]))) if href else E(r["name"])
        out.append("<tr>" + TD % k + TD % nm + "".join(TD % fmt(c, r) for c in COLS) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    for stage in [int(a) for a in args]:
        path = os.path.join(root, "p/st-%d.html" % stage)
        if not os.path.exists(path):
            print("st-%d: no page" % stage)
            continue
        s = io.open(path, encoding="utf8").read()
        made = 0
        for g in con.execute("select id, name_ar from groups where stage_id=? order by id desc", (stage,)):
            rows = list(con.execute(
                "select s.team_id, t.name_ar name, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts "
                "from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank", (g["id"],)))
            if not rows:
                continue
            links = {}
            for tid, nm in con.execute("select id,name_ar from teams where id in (%s)" %
                                       ",".join(str(r["team_id"]) for r in rows)):
                m = re.search(r'<a href="([^"]+)">%s</a>' % re.escape(E(nm)), s)
                if m:
                    links[tid] = m.group(1)
            anchor = re.search(r'<p>ترتيب ونتائج %s[^<]*</p>' % re.escape(E(g["name_ar"])), s)
            if not anchor:
                # page has no per-group paragraph: put the table under a heading, after the intro line
                intro = re.search(r'<div class="nw">.*?</h2>\s*<p>.*?</p>', s, re.S) or re.search(r'<div class="nw"><p>.*?</p>', s, re.S)
                if not intro:
                    print("st-%d g-%d: no anchor at all" % (stage, g["id"]))
                    continue
                block = "<h2>ترتيب %s</h2>%s" % (E(g["name_ar"]), table_for(rows, links))
                if block in s:
                    made += 1
                    continue
                s = s[:intro.end()] + block + s[intro.end():]
                made += 1
                continue
            after = s[anchor.end():anchor.end() + 60]
            # the table may sit inside a <div class="gt-wrap"> wrapper (group_tables_full_*.py)
            if re.match(r'\s*(<div class="gt-wrap">\s*)?<table', after):
                tbl = re.match(r'\s*(?:<div class="gt-wrap">\s*)?<table.*?</table>(?:\s*</div>)?',
                               s[anchor.end():], re.S)
                s = s[:anchor.end()] + table_for(rows, links) + s[anchor.end() + tbl.end():]
            else:
                s = s[:anchor.end()] + table_for(rows, links) + s[anchor.end():]
            made += 1
        if made and not dry:
            io.open(path, "w", encoding="utf8").write(s)
        print("st-%d: %d group tables %s" % (stage, made, "(dry)" if dry else ""))


if __name__ == "__main__":
    main()
