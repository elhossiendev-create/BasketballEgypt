#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh a group's standings table on the pages that show it (p/g-<id>.html, p/st-<stage>.html).

The standings rows are recomputed in the DB (recompute_group_standings.py) but the pages were
rendered once, so the table keeps the old numbers. This rewrites the table from the DB while
keeping the page's own markup: same <table> attributes, same cell styling, same team links.
Rows are re-ordered to the DB rank. When a group page has no table yet, one is inserted after
the intro paragraph in the site's usual standings style.

Usage: group_table_refresh.py ROOT GROUP_ID [GROUP_ID ...] [--dry]
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
E = html.escape
HDR = {"لعب": "played", "فوز": "wins", "خسارة": "losses", "له": "pf", "عليه": "pa",
       "الفارق": "diff", "النقاط": "pts", "نقاط": "pts"}
TD = '<td style="padding:6px;border-bottom:1px solid #ddd">%s</td>'


def fmt(col, row):
    v = row[col]
    if v is None:
        return "0"
    if col == "diff":
        return ("⁦+%d⁩" % v) if v > 0 else ("⁦%d⁩" % v)
    return str(v)


def cell_text(seg):
    return re.sub(r"<[^>]+>", "", seg).strip()


def rewrite_rows(table, rows, links):
    """Keep the table markup, replace the stat cells and re-order the rows."""
    head = re.search(r"<thead>.*?</thead>", table, re.S)
    hsrc = head.group(0) if head else (re.search(r"<tr[^>]*>.*?</tr>", table, re.S).group(0) if "<th" in table else "")
    headers = [cell_text(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", hsrc, re.S)]
    stat_cols = [HDR.get(h) for h in headers[2:]] if len(headers) > 2 else None
    body = re.search(r"<tbody>(.*?)</tbody>", table, re.S)
    inner = body.group(1) if body else table
    trs = re.findall(r"<tr[^>]*>.*?</tr>", inner, re.S)
    by_team = {}
    for tr in trs:
        tds = re.findall(r"<td[^>]*>.*?</td>", tr, re.S)
        if len(tds) < 2:
            continue
        name = cell_text(tds[1])
        by_team[name] = (tr, tds)
    new_rows = []
    for rank, r in enumerate(rows, 1):
        got = by_team.get(r["name"])
        if got:
            tr, tds = got
            if not stat_cols or len(stat_cols) != len(tds) - 2:
                stat_cols = ["played", "wins", "losses", "pf", "pa", "diff", "pts"][:len(tds) - 2]
            out = []
            for i, td in enumerate(tds):
                if i == 0:
                    out.append(re.sub(r">[^<]*<", ">%d<" % rank, td, count=1))
                elif i == 1:
                    out.append(td)
                else:
                    col = stat_cols[i - 2]
                    out.append(td if not col else re.sub(r">[^<]*<", ">%s<" % fmt(col, r), td, count=1))
            new_rows.append(re.sub(r"<td[^>]*>.*?</td>", lambda m, it=iter(out): next(it), tr, flags=re.S))
        else:
            href = links.get(r["team_id"])
            nm = ('<a href="%s">%s</a>' % (href, E(r["name"]))) if href else E(r["name"])
            cols = [c for c in (stat_cols or ["played", "wins", "losses", "pf", "pa", "diff", "pts"]) if c]
            new_rows.append("<tr>" + TD % rank + TD % nm +
                            "".join(TD % fmt(c, r) for c in cols) + "</tr>")
    if body:
        return table[:body.start(1)] + "".join(new_rows) + table[body.end(1):]
    # no <tbody>: keep the header row, replace every row after it
    head = re.search(r"<tr[^>]*>.*?</tr>", table, re.S)
    if not head or "<th" not in head.group(0):
        return table
    last = None
    for last in re.finditer(r"</tr>", table):
        pass
    if last is None:
        return table
    return table[:head.end()] + "".join(new_rows) + table[last.end():]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    extra = [a for a in sys.argv[1:] if a.startswith("--page=")]
    extra = [x.split("=", 1)[1] for x in extra]
    gids = [int(a) for a in args]
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    changed = 0
    for gid in gids:
        rows = list(con.execute(
            "select s.team_id, t.name_ar name, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts "
            "from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank", (gid,)))
        if not rows:
            print("g-%d: no standings rows" % gid)
            continue
        stage = con.execute("select stage_id from groups where id=?", (gid,)).fetchone()[0]
        names = {r["name"] for r in rows}
        for rel in tuple("p/g-%d.html" % gid for _ in (0,)) + ("p/st-%d.html" % stage,) + tuple(extra):
            path = os.path.join(root, rel)
            if not os.path.exists(path):
                continue
            s = io.open(path, encoding="utf8").read()
            links = {}
            for tid, nm in con.execute("select id,name_ar from teams where id in (%s)" %
                                       ",".join(str(r["team_id"]) for r in rows)):
                m = re.search(r'<a href="([^"]+)">%s</a>' % re.escape(E(nm)), s)
                if m:
                    links[tid] = m.group(1)
            tbl = re.search(r"<table.*?</table>", s, re.S)
            if rel in extra:
                # a tournament page holds one table per group inside its stage section:
                # only touch the tables of this group's own stage
                sec = re.search(r'<details[^>]*id="st%d"' % stage, s)
                if not sec:
                    print("g-%d %s: no st%d section" % (gid, rel, stage))
                    continue
                nxt = re.search(r'<details[^>]*class="[^"]*stg[^"]*"[^>]*id="st\d+"',
                                s[sec.end():])
                stop = sec.end() + nxt.start() if nxt else len(s)
                block = s[sec.start():stop]
                cnt = 0
                for t in reversed(list(re.finditer(r"<table.*?</table>", block, re.S))):
                    if sum(1 for n in names if n in t.group(0)) >= 2:
                        block = block[:t.start()] + rewrite_rows(t.group(0), rows, links) + block[t.end():]
                        cnt += 1
                s = s[:sec.start()] + block + s[stop:]
                print("g-%d %s: %d tables" % (gid, rel, cnt))
                if cnt and not dry:
                    io.open(path, "w", encoding="utf8").write(s)
                    changed += 1
                continue
            done = False
            if rel.startswith("p/st-"):
                # a stage page can carry one table per group: rewrite the table that lists this group's teams
                cnt = 0
                for t in reversed(list(re.finditer(r"<table.*?</table>", s, re.S))):
                    inside = set()
                    for tr in re.findall(r"<tr[^>]*>.*?</tr>", t.group(0), re.S):
                        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
                        if len(tds) >= 2:
                            inside.add(cell_text(tds[1]))
                    if inside and inside <= names:
                        s = s[:t.start()] + rewrite_rows(t.group(0), rows, links) + s[t.end():]
                        cnt += 1
                if cnt:
                    done = True
            if not done and tbl and sum(1 for n in names if n in tbl.group(0)) >= 2:
                s = s[:tbl.start()] + rewrite_rows(tbl.group(0), rows, links) + s[tbl.end():]
                done = True
            elif (not done) and rel.startswith("p/st-") and con.execute(
                    "select count(*) from groups where stage_id=?", (stage,)).fetchone()[0] == 1:
                # a stage page that holds a single group: add the table too
                rel = rel + " (single group)"
                path = path.replace(" (single group)", "")
                s = s
                head = ('<table class="stt" style="width:100%;border-collapse:collapse"><thead><tr>'
                        + "".join('<th scope="col" style="padding:6px">%s</th>' % h for h in
                                  ("#", "الفريق", "لعب", "فوز", "خسارة", "له", "عليه", "الفارق", "النقاط"))
                        + "</tr></thead><tbody>")
                body = []
                for k, r in enumerate(rows, 1):
                    href = links.get(r["team_id"])
                    nm = ('<a href="%s">%s</a>' % (href, E(r["name"]))) if href else E(r["name"])
                    body.append("<tr>" + TD % k + TD % nm +
                                "".join(TD % fmt(c, r) for c in ("played", "wins", "losses", "pf", "pa", "diff", "pts")) + "</tr>")
                new = head + "".join(body) + "</tbody></table>"
                m = re.search(r'(<div class="nw"><p>.*?</p>)', s, re.S)
                if m:
                    s = s[:m.end()] + new + s[m.end():]
                    done = True
            elif rel.startswith("p/g-"):
                head = ('<table class="stt" style="width:100%;border-collapse:collapse"><thead><tr>'
                        + "".join('<th scope="col" style="padding:6px">%s</th>' % h for h in
                                  ("#", "الفريق", "لعب", "فوز", "خسارة", "له", "عليه", "الفارق", "النقاط"))
                        + "</tr></thead><tbody>")
                body = []
                for k, r in enumerate(rows, 1):
                    href = links.get(r["team_id"])
                    nm = ('<a href="%s">%s</a>' % (href, E(r["name"]))) if href else E(r["name"])
                    body.append("<tr>" + TD % k + TD % nm +
                                "".join(TD % fmt(c, r) for c in ("played", "wins", "losses", "pf", "pa", "diff", "pts")) + "</tr>")
                new = head + "".join(body) + "</tbody></table>"
                m = re.search(r'(<div class="nw"><p>.*?</p>)', s, re.S)
                if m:
                    s = s[:m.end()] + new + s[m.end():]
                    done = True
            if done and not dry:
                io.open(path, "w", encoding="utf8").write(s)
                changed += 1
            print("g-%d %s: %s" % (gid, rel, "refreshed" if done else "left as is"))
    print("files changed:", changed, "(dry)" if dry else "")


if __name__ == "__main__":
    main()
