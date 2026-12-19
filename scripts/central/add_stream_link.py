# -*- coding: utf-8 -*-
"""Put a «فين تتفرج» (where to watch) line on a match page, and only on pages that have one.

Owner rule (via Main, 19 Dec 2026): the live-stream block appears only on the match pages that
actually carry a stream link - never as an empty placeholder.

Usage:
    add_stream_link.py MATCH_ID URL [--remove]
"""
import os
import re
import sys

ROOT = '/tmp/gm'
MARK = '<!--STREAM-->'


def main():
    if len(sys.argv) < 3:
        print('usage: add_stream_link.py MATCH_ID URL [--remove]')
        return 2
    mid, url = sys.argv[1], sys.argv[2]
    remove = '--remove' in sys.argv
    path = os.path.join(ROOT, 'p', 'm-%s.html' % mid)
    if not os.path.exists(path):
        print('no page for match %s' % mid)
        return 1
    s = open(path, encoding='utf-8').read()
    s = re.sub(re.escape(MARK) + r'<p[^>]*>.*?</p>', '', s, flags=re.S)
    if not remove:
        block = (MARK + '<p style="background:#FFF3EA;border:1px solid #E8590C;border-radius:10px;'
                 'padding:10px 14px;font-weight:700">فين تتفرج: '
                 '<a href="%s" target="_blank" rel="noopener">بث مباشر على يوتيوب</a></p>' % url)
        anchor = re.search(r'<p><b>مكان المباراة:</b>.*?</p>', s, re.S)
        if not anchor:
            print('no venue paragraph on the page - nothing inserted')
            return 1
        s = s[:anchor.end()] + block + s[anchor.end():]
    open(path, 'w', encoding='utf-8').write(s)
    print('%s stream block on m-%s.html' % ('removed' if remove else 'added', mid))
    return 0


if __name__ == '__main__':
    sys.exit(main())
