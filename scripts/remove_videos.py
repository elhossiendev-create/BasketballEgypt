# -*- coding: utf-8 -*-
"""Strip every video block and video reference from the pages (owner decision 2026-12-09).

Removes: div.reel and figure.vidfig wrappers that hold a <video>, the VideoObject
JSON-LD blocks, and the og:video meta tags. Pages are kept, only the video goes.
Usage: python3 remove_videos.py [ROOT]
"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'

REEL = re.compile(r'<div class="reel"[^>]*>(?:(?!<div).)*?</div>', re.S)
VIDFIG = re.compile(r'<figure class="vidfig"[^>]*>.*?</figure>', re.S)
LDJSON = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
OGVID = re.compile(r'<meta[^>]*property="og:video(?::[a-z]+)?"[^>]*>')
OGTYPE = re.compile(r'(<meta[^>]*property="og:type"[^>]*content=")video\.other(")')


def strip(text):
    n = {'reel': 0, 'fig': 0, 'ld': 0, 'og': 0, 'ogtype': 0}

    def reel(m):
        if 'video/' not in m.group(0):
            return m.group(0)
        n['reel'] += 1
        return ''

    def fig(m):
        if 'video/' not in m.group(0) and '<video' not in m.group(0):
            return m.group(0)
        n['fig'] += 1
        return ''

    def ld(m):
        body = m.group(1)
        if 'VideoObject' not in body and '/video/' not in body:
            return m.group(0)
        n['ld'] += 1
        return ''

    out = REEL.sub(reel, text)
    out = VIDFIG.sub(fig, out)
    out = LDJSON.sub(ld, out)
    new, k = OGVID.subn('', out)
    n['og'] += k
    out = new
    out, k = OGTYPE.subn(r'\1article\2', out)
    n['ogtype'] += k
    return out, n


def main():
    total = 0
    for base, _dirs, files in os.walk(ROOT):
        if '/.git' in base or '/_gen' in base:
            continue
        for fn in files:
            if not fn.endswith('.html'):
                continue
            path = os.path.join(base, fn)
            with open(path, encoding='utf8') as f:
                src = f.read()
            if '/video/' not in src and 'og:video' not in src:
                continue
            out, n = strip(src)
            rel = os.path.relpath(path, ROOT)
            left = out.count('/video/')
            if out != src:
                with open(path, 'w', encoding='utf8') as f:
                    f.write(out)
                total += 1
            print('%s reel=%d fig=%d ldjson=%d og=%d ogtype=%d left=%d' % (
                rel, n['reel'], n['fig'], n['ld'], n['og'], n['ogtype'], left))
    print('files changed: %d' % total)


if __name__ == '__main__':
    main()
