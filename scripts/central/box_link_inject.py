# -*- coding: utf-8 -*-
"""Put the «إحصائيات المباراة كاملة» button on every match page that has a box score.

The box page lives at p/box-<match_id>.html; the match page must point at it, otherwise the
statistics are invisible from the page people actually visit. Idempotent: a page that already
links its box page is left alone.

Usage: box_link_inject.py [ROOT]
"""
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
BTN = ('<p><a href="box-%d.html" style="display:inline-block;background:#1B2A41;color:#fff;'
       'border-radius:10px;padding:10px 16px;text-decoration:none;font-weight:700">'
       'إحصائيات المباراة كاملة: أرقام اللاعبين والأرباع</a></p>')


def main():
    c = sqlite3.connect(DB)
    mids = [r[0] for r in c.execute('SELECT DISTINCT match_id FROM box_scores')]
    done = 0
    for mid in mids:
        path = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
        if not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8').read()
        if 'box-%d.html' % mid in s:
            continue
        anchor = re.search(r'<p><b>مكان المباراة:</b>.*?</p>', s, re.S)
        if not anchor:
            # older match shells carry no venue line: drop the button after the competition line
            anchor = re.search(r'<p>البطولة:.*?</p>', s, re.S)
        if not anchor:
            continue
        s = s[:anchor.end()] + BTN % mid + s[anchor.end():]
        open(path, 'w', encoding='utf-8').write(s)
        done += 1
    print('box_link_inject: %d match pages linked to their box page' % done)


if __name__ == '__main__':
    main()
