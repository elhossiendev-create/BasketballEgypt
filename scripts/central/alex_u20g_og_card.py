# -*- coding: utf-8 -*-
"""Share card for the Alexandria U20 girls tournament (site identity, no people).

The tournament page was previewing with a team photo borrowed from another page, so the
link looked like a different competition. This draws a 1200x630 card in the site's own
colours: tournament name, champion, and the play-off score. No player or team photo.

Usage: alex_u20g_og_card.py [ROOT]
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
OUT = os.path.join(ROOT, 'img', 'alex-u20-girls-2026-og.jpg')

ORANGE = (232, 89, 12)
NAVY = (27, 42, 65)
CREAM = (255, 244, 232)
WHITE = (255, 255, 255)
SAND = (242, 217, 191)

FONT_DIR = '/usr/share/fonts/truetype/noto/'
BA = FONT_DIR + 'NotoSansArabic-Bold.ttf'
RA = FONT_DIR + 'NotoSansArabic-Regular.ttf'
BL = FONT_DIR + 'NotoSans-Bold.ttf'


def FA(sz):
    return ImageFont.truetype(BA, sz)


def FR(sz):
    return ImageFont.truetype(RA, sz)


def FL(sz):
    return ImageFont.truetype(BL, sz)


RTL = {'direction': 'rtl'}

W, H = 1200, 630
im = Image.new('RGB', (W, H), CREAM)
d = ImageDraw.Draw(im)

# header
d.rectangle([0, 0, W, 84], fill=NAVY)
cx, cy, r = 1130, 42, 28
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE)
d.arc([cx - r, cy - r, cx + r, cy + r], 60, 300, fill=NAVY, width=3)
d.arc([cx - r - 20, cy - r, cx + r + 20, cy + r], 120, 240, fill=NAVY, width=3)
d.line([cx - r, cy, cx + r, cy], fill=NAVY, width=3)
d.line([cx, cy - r, cx, cy + r], fill=NAVY, width=3)
d.text((580, 32), 'Egy Basketball', font=FL(34), fill=WHITE, anchor='mm')
d.text((580, 64), 'كرة السلة في مصر', font=FR(20), fill=(255, 227, 209), anchor='mm', **RTL)

# footer
d.rectangle([0, 584, W, 630], fill=NAVY)
d.text((600, 607), 'egybasketball.com', font=FL(26), fill=ORANGE, anchor='mm')

# tournament name
d.text((600, 140), 'بطولة الإسكندرية شابات تحت 20 سنة', font=FA(54), fill=NAVY, anchor='mm', **RTL)
d.text((600, 200), '2026/2027', font=FL(38), fill=ORANGE, anchor='mm')

# champion box
d.rounded_rectangle([150, 250, 1050, 460], radius=26, fill=WHITE, outline=SAND, width=3)
d.text((600, 312), 'البطل', font=FR(32), fill=ORANGE, anchor='mm', **RTL)
d.text((600, 385), 'سموحة', font=FA(72), fill=NAVY, anchor='mm', **RTL)

# play-off line
d.text((600, 512), 'النهائي: سموحة 81 - 65 سبورتنج', font=FA(36), fill=NAVY, anchor='mm', **RTL)
d.text((600, 556), '20 ديسمبر 2026 - الإسكندرية', font=FR(26), fill=(90, 104, 124), anchor='mm', **RTL)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
im.save(OUT, quality=88, optimize=True)
print('saved', OUT, os.path.getsize(OUT) // 1024, 'KB')
