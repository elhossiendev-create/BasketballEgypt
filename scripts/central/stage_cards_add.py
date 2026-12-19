#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add cards to a stage page for matches that were entered after the page was built.

The stage page (p/st-<id>.html) was rendered once, so a fixture added later (a knockout round, a
rescheduled match) has a match page but no card on the stage page. This appends a card for every
match of the stage that is missing from the page, in the page's own card markup.

Usage: stage_cards_add.py ROOT STAGE_ID [STAGE_ID ...] [--dry]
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
MON = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
DAY = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


def ar(n):
    return "".join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def atime(t):
    if not t:
        return ""
    h, m = t.split(":")[:2]
    h = int(h)
    return "%s:%s %s" % (ar(h % 12 or 12), ar(m), "ص" if h < 12 else "م")


def adate(d):
    import datetime
    y, m, dd = [int(x) for x in d.split("-")]
    wd = DAY[datetime.date(y, m, dd).weekday()]
    return "%s %d %s %d" % (wd, dd, MON[m - 1], y)


def card(mid, a, b, sa, sb, date, time, venue, mapurl, tourn, stage, fin):
    head = '<small><a href="m-%d.html">%s — %s | %s</a></small>' % (mid, E(tourn), E(stage), adate(date))
    if fin:
        vs = ('<div class="vs"><span class="tb%s"><span class="tl">%s</span><b class="sv">%d</b>%s</span>'
              '<span class="vsm">–</span><span class="tb%s"><span class="tl">%s</span><b class="sv">%d</b>%s</span></div>'
              % (" win" if sa > sb else "", E(a), sa, '<i class="wchk">✓</i>' if sa > sb else "",
                 " win" if sb > sa else "", E(b), sb, '<i class="wchk">✓</i>' if sb > sa else ""))
        stat = '<span class="fin">انتهت</span>'
    else:
        vs = ('<div class="vs"><span class="tb"><span class="tl">%s</span></span><span class="vsm">–</span>'
              '<span class="tb"><span class="tl">%s</span></span></div>' % (E(a), E(b)))
        stat = ""
    bits = [x for x in (stat, atime(time), E(venue) if venue else "") if x]
    if mapurl:
        bits.append('<a class="mp" href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>' % E(mapurl))
    return ('<div class="mc%s" data-mu="m-%d.html">%s%s<small>%s</small></div>'
            % (" done" if fin else "", mid, head, vs, " | ".join(bits)))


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
        have = {int(x) for x in re.findall(r'data-mu="m-(\d+)\.html"', s)}
        rows = list(con.execute(
            "select m.id, m.match_date d, m.match_time t, m.status, m.score_a, m.score_b, "
            "ta.name_ar a, tb.name_ar b, v.name_ar vn, v.map_url vmu, t2.name_ar tn, st.name_ar stn "
            "from matches m join stages st on st.id=m.stage_id join tournaments t2 on t2.id=st.tournament_id "
            "left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id "
            "left join venues v on v.id=m.venue_id where m.stage_id=? order by m.match_date, m.match_time, m.id", (stage,)))
        add = []
        for r in rows:
            if r["id"] in have or not r["a"] or not r["b"] or not r["d"]:
                continue
            if not os.path.exists(os.path.join(root, "p", "m-%d.html" % r["id"])):
                continue
            fin = r["status"] == "finished" and r["score_a"] is not None and r["score_b"] is not None
            add.append(card(r["id"], r["a"], r["b"], r["score_a"] or 0, r["score_b"] or 0,
                            r["d"], r["t"], r["vn"], r["vmu"], r["tn"], r["stn"], fin))
        if not add:
            print("st-%d: nothing to add" % stage)
            continue
        anchor = s.find('<div class="nw"><h2>مراحل البطولة بالترتيب</h2>')
        if anchor < 0:
            anchor = s.rfind("</div>")
        s = s[:anchor] + "".join(add) + s[anchor:]
        if not dry:
            io.open(path, "w", encoding="utf8").write(s)
        print("st-%d: %d cards added%s" % (stage, len(add), " (dry)" if dry else ""))


if __name__ == "__main__":
    main()
