# -*- coding: utf-8 -*-
"""Drop home-page news cards whose story page does not exist.

News cards are emitted between <!--CHN--> ... <!--/CHN--> markers. A card that points at a page
that is not in the build would be a dead link (and the news feed is frozen by the owner's rule:
site news stopped, stories live on Facebook). Each marked block whose anchor target is missing is
removed whole, so nothing invented and nothing dead is left on the home page.

Usage:
    prune_dead_news_cards.py ROOT [--apply]
"""
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
BLOCK = re.compile(r'<!--CHN-->.*?<!--/CHN-->', re.S)
HREF = re.compile(r'href="(?![a-z]+:|//|#|/)([^"]*?\.html)"', re.I)


def main():
    dropped = kept = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'scripts', 'data', '.github')]
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(base, f)
            html = open(path, encoding='utf-8').read()
            if '<!--CHN-->' not in html:
                continue
            out = []
            pos = 0
            changed = False
            for m in BLOCK.finditer(html):
                block = m.group(0)
                hrefs = HREF.findall(block)
                if hrefs and all(not os.path.exists(os.path.normpath(os.path.join(base, h))) for h in hrefs):
                    out.append(html[pos:m.start()])
                    pos = m.end()
                    dropped += 1
                    changed = True
                else:
                    kept += 1
            out.append(html[pos:])
            if changed and APPLY:
                open(path, 'w', encoding='utf-8').write(''.join(out))
    print('prune_dead_news_cards: %d cards %s, %d kept' % (dropped, 'dropped' if APPLY else 'would be dropped', kept))
    return 0


if __name__ == '__main__':
    sys.exit(main())
