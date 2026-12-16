#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the WBLA result card (1080x1350) for a finished game.

Everything on the card comes from the caller's JSON: the two teams, the score, the round,
the venue and the performers as read from the official scoresheet. Nothing is inferred, and a
stat the sheet does not carry is simply not put on the card.

Usage: wbla_result_card.py data.json out.png
  data.json: {"comp": "...", "a_ar": "...", "a_en": "...", "a_score": 93,
              "b_ar": "...", "b_en": "...", "b_score": 64,
              "status": "انتهت", "date": "الجمعة ١١ ديسمبر ٢٠٢٦", "venue": "صالة الأمير عبد الله الفيصل – الجزيرة — القاهرة",
              "stars_title": "أفضل اللاعبات في المباراة",
              "cols": ["نقاط", "متابعات", "تمريرات"],
              "rows": [["دجينيبا نديابي", "24", "5", "3"], ...]}
"""
import json
import os
import subprocess
import sys
import tempfile

data = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(here, 'reels/wbla_2026/result_card.html'), encoding='utf-8').read()

# the site's own star of the match: the same formula the leaders page uses
star = data.pop('star', None)
if star:
    minutes = star.get('minutes') or 0
    if isinstance(minutes, str) and ':' in minutes:
        a, b_ = minutes.split(':')[:2]
        minutes = int(a) + int(b_) / 60.0
    rating = star['pts'] + 1.2 * star['reb'] + 1.5 * star['ast'] + 0.1 * float(minutes)
    data['star_name'] = star['name']
    data['star_rating'] = '%.1f' % rating
else:
    data['star_name'] = ''
    data['star_rating'] = ''

data['tops'] = ('<p style="margin:10px 0 0;font-size:20px;color:#FFF4E8;text-align:center">%s</p>'
               % data['tops']) if data.get('tops') else ''
cols = ''.join('<th class="v">%s</th>' % c for c in data.get('cols', []))
rows = ''.join('<tr><td class="n">%s</td>%s</tr>'
               % (r[0], ''.join('<td class="v">%s</td>' % v for v in r[1:])) for r in data.get('rows', []))

html = tpl
for k, v in data.items():
    if k in ('cols', 'rows'):
        continue
    html = html.replace('{{%s}}' % k, str(v))
html = html.replace('{{cols}}', cols).replace('{{rows}}', rows)
if not data.get('star_name'):
    html = html.replace('<div class="star">', '<div class="star" style="display:none">')
if not data.get('rows'):
    # no performers yet: the card carries the result only, with no empty table on the image
    html = html.replace('<div class="stars">', '<div class="stars" style="display:none">')
    # and the block sits centred instead of leaving the lower half empty
    html = html.replace('justify-content:flex-start', 'justify-content:center')

tmp = tempfile.mkdtemp()
hp = os.path.join(tmp, 'card.html')
open(hp, 'w', encoding='utf-8').write(html)
subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                '--force-device-scale-factor=1', '--window-size=1080,1350', '--screenshot=' + out,
                'file://' + hp], check=True, capture_output=True)
from PIL import Image
im = Image.open(out)
if im.size != (1080, 1350):
    im = im.resize((1080, 1350), Image.LANCZOS)
    im.save(out)
print('wrote', out, im.size)
