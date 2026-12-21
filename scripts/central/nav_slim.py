# -*- coding: utf-8 -*-
"""Shorten and tidy the site menu, and complete the «ترتيب إيه؟» sheet.

Owner's review via Main, 21 Dec 2026:
  1. the NBA and EuroLeague history took a lot of room -> they sit under «التاريخ» as two plain
     links instead of two nested fly-outs;
  2. «النتائج» and «الترتيب» were listed twice -> the duplicates inside «المباريات» go, the two
     top-level links stay;
  3. «ارجع للباسكت» and «رجّع كرة السلة» were the same promise twice -> only «رجّع كرة السلة» stays;
  4. the «ترتيب إيه؟» sheet had no youth age groups -> one entry added, and «دوري المرتبط» in that
     sheet now points at the same anchor the menu uses.

Applies to the pages given on the command line (one page for review, then the whole site).

Usage: nav_slim.py ROOT <page> [<page>...]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGES = sys.argv[2:]

NBA_DETAIL = re.compile(r"<details><summary>تاريخ الـNBA</summary>.*?</details>", re.S)
EURO_DETAIL = re.compile(r"<details><summary>تاريخ اليوروباليج</summary>.*?</details>", re.S)
MATCHES_RES = "<a href='results.html'>النتائج</a><a href='standings.html'>الترتيب</a>"
GETBACK_OLD = "<a href='return-to-basket.html'>ارجع للباسكت</a>"
SHEET_ST = "<div class='sheet' dir='rtl' id='sh-st'><h4>ترتيب إيه&#1567;</h4>"

for rel in PAGES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel)
        continue
    s = io.open(p, encoding='utf8').read()
    before = s

    # 1. NBA + EuroLeague history: two plain links instead of two nested lists
    s = NBA_DETAIL.sub("<a href='nba-history.html'>تاريخ الـNBA</a>", s, count=1)
    s = EURO_DETAIL.sub("<a href='euroleague-history.html'>تاريخ اليوروباليج</a>", s, count=1)

    # 2. drop the duplicated النتائج/الترتيب inside «المباريات»
    s = s.replace(MATCHES_RES, '', 1)

    # 3. one «get back into basketball» entry
    s = s.replace(GETBACK_OLD, '', 1)

    # 4. the «ترتيب إيه؟» sheet: same anchor as the menu, plus the youth age groups
    s = s.replace(SHEET_ST + "<a class='o' href='standings.html#d-premier'>🏆 دوري المرتبط</a>",
                  SHEET_ST + "<a class='o' href='standings.html#d-murtabit-men'>🏆 دوري المرتبط</a>"
                            "<a class='o' href='regions.html'>🎖 الفئات السنية والمناطق</a>", 1)

    if s != before:
        io.open(p, 'w', encoding='utf8').write(s)
        print('menu tidied:', rel)
    else:
        print('no change:', rel)
