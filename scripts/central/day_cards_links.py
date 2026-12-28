# -*- coding: utf-8 -*-
"""Day pages (p/day-YYYY-MM-DD.html): the whole match card opens the match page.

Owner request (28 Dec 2026): on the day pages, tapping anywhere on a match card must open that
match, while the competition name keeps its own link (to the stage page).

The cards are built by more than one generator, so this runs over the finished pages after them:
for every `<div class="mc" data-mu="m-N.html">` card it adds an overlay anchor that covers the card
(`a.ml`) and repoints the card's own head link from the match page to the stage page
(p/st-<stage>.html) when that page exists. Cards that already carry the overlay are left alone.

Usage: day_cards_links.py [ROOT]
"""
import glob
import io
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
OVERLAY = ('<a class="ml" href="m-%s.html" aria-label="%s" style="position:absolute;top:0;right:0;'
           'bottom:0;left:0;z-index:1;border-radius:10px"></a>')
HEAD_LINK = ('<a href="%s" style="position:relative;z-index:2;color:#E8590C;font-weight:700;'
             'text-decoration:underline">%s</a>')

STYLE = ('<style data-mcl="1">.mc a:not(.ml),.mc button{position:relative;z-index:2}'
         '</style>')

CARD = re.compile(
    r'<div class="mc(?P<cls>[^"]*)" data-mu="m-(?P<id>\d+)\.html">'
    r'<small><a href="m-(?P=id)\.html">(?P<head>.*?)</a></small>'
    r'(?P<rest><div class="vs">.*?</div>(?:<small>.*?</small>)?)</div>',
    re.S)


def main():
    db = sqlite3.connect(DB)
    stage_of = {}
    for mid, sid in db.execute('select id, stage_id from matches'):
        stage_of[mid] = sid
    done = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'p', 'day-*.html'))):
        s = io.open(path, encoding='utf8').read()
        if 'data-mcl="1"' not in s and '</head>' in s:
            s = s.replace('</head>', STYLE + '</head>', 1)
            io.open(path, 'w', encoding='utf8').write(s)
        if 'class="ml"' in s:
            continue

        def sub(m):
            mid = int(m.group('id'))
            sid = stage_of.get(mid)
            head = m.group('head')
            href = 'm-%d.html' % mid
            if sid and os.path.exists(os.path.join(ROOT, 'p', 'st-%d.html' % sid)):
                href = 'st-%d.html' % sid
            label = re.sub('<[^>]+>', '', head).split('|')[0].strip()[:80]
            return ('<div class="mc%s" data-mu="m-%d.html" style="position:relative">%s'
                    '<small>%s</small>%s</div>'
                    % (m.group('cls'), mid, OVERLAY % (mid, label.replace('"', '')),
                       HEAD_LINK % (href, head), m.group('rest')))

        new, n = CARD.subn(sub, s)
        if n:
            io.open(path, 'w', encoding='utf8').write(new)
            done += 1
            print('%s: %d cards' % (os.path.basename(path), n))
    print('pages updated:', done)


if __name__ == '__main__':
    main()
