# -*- coding: utf-8 -*-
"""Give a coach page its own share image.

Coach pages are built from another coach's page as a shell, and the shell carries that page's
og:image / twitter:image. This sets both to the given image (adding the tags when the page has
none). Usage: coach_share_image.py ROOT PAGE IMAGE_URL [IMAGE_URL ...]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGES = sys.argv[2:-1]
IMG = sys.argv[-1]

for page in PAGES:
    p = os.path.join(ROOT, page)
    s = io.open(p, encoding='utf-8').read()
    before = s
    s = re.sub(r"(<meta content=')[^']*(' property='og:image'/>)", lambda m: m.group(1) + IMG + m.group(2), s)
    s = re.sub(r'(<meta content=")[^"]*(" property="og:image"/>)', lambda m: m.group(1) + IMG + m.group(2), s)
    s = re.sub(r"(<meta content=')[^']*(' name='twitter:image'/>)", lambda m: m.group(1) + IMG + m.group(2), s)
    s = re.sub(r'(<meta content=")[^"]*(" name="twitter:image"/>)', lambda m: m.group(1) + IMG + m.group(2), s)
    if "property='og:image'" not in s and 'property="og:image"' not in s:
        s = s.replace("<meta content='1200' property='og:image:width'/>",
                      "<meta content='%s' property='og:image'/><meta content='1200' property='og:image:width'/>" % IMG, 1)
    if s != before:
        io.open(p, 'w', encoding='utf-8').write(s)
        print('share image set on', page, '->', IMG)
    else:
        print('unchanged', page)
