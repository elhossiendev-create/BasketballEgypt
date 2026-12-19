# -*- coding: utf-8 -*-
"""English club pages must not carry Arabic-Indic digits in their titles.

A club whose Arabic name starts with «٢٣» produced an English page titled «٢٣ Iolio Club: ...»,
which the publish gate blocks as Arabic in an English title. This converts Arabic-Indic digits to
Latin ones in the English club pages' title, h1, og/twitter titles and share attributes.
Usage: fix_en_club_titles.py [ROOT] [--apply]
"""
import glob, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DIGITS = {ord(a): str(i) for i, a in enumerate('٠١٢٣٤٥٦٧٨٩')}
AR = re.compile(r'[\u0600-\u06FF]')


def latin(s):
    return s.translate(DIGITS)


changed = []
for path in glob.glob(os.path.join(ROOT, 'en/p/club-c*.html')):
    s = io.open(path, encoding='utf-8').read()
    orig = s
    for pat in (r'(<title>)([^<]*)(</title>)',
                r"(<h1 class='post-title entry-title'>)([^<]*)",
                r'(<meta data-seo="1" property="og:title" content=")([^"]*)(")',
                r'(<meta name="twitter:title" content=")([^"]*)(")',
                r'(data-t=")([^"]*)(")'):
        def fix(m):
            head, body, tail = (m.group(1), m.group(2), m.group(3) if m.lastindex and m.lastindex >= 3 else '')
            if AR.search(body) and not re.search(r'[\u0600-\u06FF]', latin(body)):
                return head + latin(body) + tail
            if re.match(r'^[\s٠-٩]*[٠-٩]', body) and AR.search(body):
                return head + latin(body) + tail
            return m.group(0)
        s = re.sub(pat, fix, s, count=1)
    if s != orig:
        changed.append(os.path.basename(path))
        if APPLY:
            io.open(path, 'w', encoding='utf-8').write(s)
print('fix_en_club_titles: %d page(s) %s: %s' % (len(changed), 'updated' if APPLY else 'to update', ', '.join(changed[:6])))
