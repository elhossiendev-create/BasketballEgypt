#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh the match cards inside one stage section (<details id="st<N>">) of a tournament page.

The merged tournament pages (p/c-*.html) embed their own copies of the stage match cards, so a
result entered after the page was built never shows there. This rewrites each card of the given
stage in place from the database: score, status, time, venue and the «done» class. The team page
links (<a class="tl" href="t-...">) and the date link are kept as they are.

Usage: page_stage_cards.py ROOT PAGE STAGE_ID [--dry]
       page_stage_cards.py /tmp/gm p/c-cairo-u14-boys.html 270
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
    return "%s:%s %s" % (ar(h % 12 or 12), ar(m), "ص" if h < 12 else "م")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    root = "/tmp/gm"
    if args and args[0].startswith("/"):
        root = args.pop(0).rstrip("/")
    page_rel, stage = args[0], int(args[1])
    page = os.path.join(root, page_rel)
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
    if not rows:
        sys.exit("no matches in stage %d" % stage)

    s = io.open(page, encoding="utf8").read()
    m = re.search(r'<details class="pv-stg" id="st%d">' % stage, s)
    if not m:
        sys.exit("stage section st%d not found in %s" % (stage, page_rel))
    start = m.start()
    nxt = re.search(r'<details class="pv-stg" id="st\d+">', s[m.end():])
    end = m.end() + nxt.start() if nxt else len(s)
    block = s[start:end]

    parts = re.split(r'(?=<div class="mc)', block)
    out = [parts[0]]
    changed = 0
    for seg in parts[1:]:
        mm = re.match(r'<div class="mc[^"]*" data-mu="m-(\d+)\.html">', seg)
        if not mm or int(mm.group(1)) not in rows:
            out.append(seg)
            continue
        r = rows[int(mm.group(1))]
        if not r["na"] or not r["nb"]:
            out.append(seg)
            continue
        fin = r["status"] == "finished" and r["score_a"] is not None and r["score_b"] is not None
        # keep the team links / map link already on the card
        # orient by the database: team_a on the right, team_b on the left, keeping each team's own link
        links = re.findall(r'<a class="tl"[^>]*>.*?</a>', seg, re.S)
        def _pick(name):
            for L in links:
                txt = re.sub(r'<[^>]+>', '', L).strip()
                if txt == E(name).strip() or txt == name.strip():
                    return L
            return '<span class="tl">%s</span>' % E(name)
        la = _pick(r["na"])
        lb = _pick(r["nb"])
        mp = re.search(r'<a class="mp".*?</a>', seg, re.S)
        mp_html = mp.group(0) if mp else ""
        if fin:
            vs = ('<div class="vs"><span class="tb%s">%s<b class="sv">%d</b>%s</span>'
                  '<span class="vsm">–</span><span class="tb%s">%s<b class="sv">%d</b>%s</span></div>'
                  % (" win" if r["score_a"] > r["score_b"] else "", la, r["score_a"],
                     '<i class="wchk">✓</i>' if r["score_a"] > r["score_b"] else "",
                     " win" if r["score_b"] > r["score_a"] else "", lb, r["score_b"],
                     '<i class="wchk">✓</i>' if r["score_b"] > r["score_a"] else ""))
            stat = '<span class="fin">انتهت</span>'
        else:
            vs = ('<div class="vs"><span class="tb">%s</span><span class="vsm">–</span>'
                  '<span class="tb">%s</span></div>' % (la, lb))
            stat = ""
        venue = E(r["vn"]) if r["vn"] else ""
        head = re.search(r'<small><a href="m-\d+\.html">.*?</a></small>', seg, re.S)
        if not head:
            out.append(seg)
            continue
        # date line: keep its date part, refresh the time
        head_html = head.group(0)
        if r["match_time"]:
            if re.search(r'·\s*[\d٠-٩]+:[\d٠-٩]+\s*[صم]?', head_html):
                head_html = re.sub(r'(·\s*)[\d٠-٩]+:[\d٠-٩]+\s*[صم]?',
                                   lambda x: x.group(1) + atime(r["match_time"]), head_html, count=1)
            else:
                head_html = head_html.replace('</a></small>', ' · %s</a></small>' % atime(r["match_time"]), 1)
        bits = [x for x in (stat, venue) if x]
        if mp_html:
            bits.append(mp_html)
        small = '<small>%s</small>' % " | ".join(bits)
        seg2 = re.sub(r'^<div class="mc[^"]*"', '<div class="mc%s"' % (" done" if fin else ""), seg, count=1)
        mvs = re.search(r'<div class="vs">.*?</div>', seg2, re.S)
        if not mvs:
            out.append(seg)
            continue
        seg2 = seg2[:mvs.start()] + vs + seg2[mvs.end():]
        msmall = re.search(r'<small>(?:(?!<a href="m-).)*?</small>', seg2[mvs.start() + len(vs):], re.S)
        if msmall:
            a = mvs.start() + len(vs) + msmall.start()
            b = mvs.start() + len(vs) + msmall.end()
            seg2 = seg2[:a] + small + seg2[b:]
        # date line time refresh
        seg2 = re.sub(r'<small><a href="m-\d+\.html">.*?</a></small>', lambda _x: head_html, seg2, count=1, flags=re.S)
        out.append(seg2)
        changed += 1
    s2 = s[:start] + "".join(out) + s[end:]
    if not dry:
        io.open(page, "w", encoding="utf8").write(s2)
    print("%s st%d: %d cards refreshed%s" % (page_rel, stage, changed, " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
