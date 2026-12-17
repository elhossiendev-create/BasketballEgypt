# -*- coding: utf-8 -*-
"""Inject a «المراكز النهائية» block into a competition page from final_placements.json.

The block is marker-based (<!--PLACEMENTS--> … <!--/PLACEMENTS-->) and idempotent: re-running
replaces the previous block. It is inserted just before <h2>الترتيب</h2> when present,
otherwise before the first stage block.

Usage: final_placements.py [ROOT]
"""
import io
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final_placements.json')
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def build(spec):
    rows = ''
    for item in sorted(spec.get('places', []), key=lambda x: x['place']):
        place = str(item['place']).translate(AR)
        page = item.get('page')
        name = item['team']
        if page and os.path.exists(os.path.join(ROOT, 'p', page)):
            cell = '<a class="tl" href="%s">%s</a>' % (page, name)
        else:
            cell = name
        rows += ('<tr><td style="border:1px solid #ddd;padding:8px;font-size:15px">%s</td>'
                 '<td style="border:1px solid #ddd;padding:8px;font-size:15px">%s</td></tr>' % (place, cell))
    return ('<!--PLACEMENTS--><h2>المراكز النهائية</h2>'
            '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
            '<thead><tr><th style="border:1px solid #ddd;padding:8px;font-size:14px">المركز</th>'
            '<th style="border:1px solid #ddd;padding:8px;font-size:14px">الفريق</th></tr></thead>'
            '<tbody>' + rows + '</tbody></table></div><!--/PLACEMENTS-->')


def main():
    spec = json.load(io.open(DATA, encoding='utf-8'))
    for page_name, page_spec in spec.items():
        path = os.path.join(ROOT, 'p', page_name)
        if not os.path.exists(path):
            print('missing page %s' % page_name)
            continue
        s = io.open(path, encoding='utf-8').read()
        block = build(page_spec)
        s2 = re.sub(r'<!--PLACEMENTS-->.*?<!--/PLACEMENTS-->', '', s, flags=re.S)
        body = s2.find('post-body')
        body = body if body > 0 else 0
        pos = s2.find('<h2>الترتيب</h2>', body)
        if pos < 0:
            pos = s2.find('<h2', body)
        if pos < 0:
            print('no anchor in %s' % page_name)
            continue
        out = s2[:pos] + block + s2[pos:]
        if out != s:
            io.open(path, 'w', encoding='utf-8').write(out)
            print('placements written %s (%d places)' % (page_name, len(page_spec.get('places', []))))
        else:
            print('unchanged %s' % page_name)


main()
