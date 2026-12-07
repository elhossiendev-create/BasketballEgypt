# -*- coding: utf-8 -*-
"""Two fixes on p/match-venues.html:
1. Each row's WhatsApp share link must point at the row's own venue page (some rows shared
   another venue's page).
2. Add the 6 October rental court (v-160) as its own row, right after the «6 أكتوبر» row.
Idempotent: skips the insert when a row for v-160 already exists.
"""
import re, sys

PAGE = '/tmp/gm/p/match-venues.html'
s = open(PAGE, encoding='utf8').read()

# 1) share link inside a row -> that row's own page id
def fix_share(m):
    row = m.group(0)
    a = re.search(r'<a href="v-(\d+)\.html"', row)
    if not a:
        return row
    vid = a.group(1)
    return re.sub(r'(v-)\d+(\.html)', r'\g<1>' + vid + r'\g<2>', row)

rows = re.split(r'(?=<tr data-n=)', s)
fixed = 0
for i, row in enumerate(rows):
    if 'wa.me/?text=' not in row:
        continue
    new = fix_share(re.match(r'[\s\S]*?(?=</tr>)', row)) if False else row
    a = re.search(r'<a href="v-(\d+)\.html"', row)
    if not a:
        continue
    vid = a.group(1)
    head, sep, tail = row.partition('</tr>')
    newhead = re.sub(r'(v-)\d+(\.html)', r'\g<1>' + vid + r'\g<2>', head)
    if newhead != head:
        fixed += 1
        rows[i] = newhead + sep + tail
s = ''.join(rows)
print('share links corrected:', fixed)

# 2) the 6 October rental court row
if 'v-160.html' not in s:
    m = re.search(r'<tr data-n="6 أكتوبر".*?</tr>', s, re.S)
    if not m:
        print('anchor row not found'); sys.exit(1)
    anchor = m.group(0)
    name = 'ملعب كرة سلة للإيجار — مدينة 6 أكتوبر (المحور المركزي)'
    from urllib.parse import quote
    share = quote(name + ' - الجيزة\nhttps://egybasketball.com/p/v-160.html')
    row = anchor
    row = row.replace('data-n="6 أكتوبر"', 'data-n="%s"' % name, 1)
    row = row.replace('data-a="6 أكتوبر"', 'data-a="6 أكتوبر"', 1)
    row = re.sub(r'data-c="[^"]*"', 'data-c=""', row, count=1)
    row = re.sub(r'<a href="v-\d+\.html"([^>]*)>([^<]*)</a>',
                 '<a href="v-160.html"\\1>%s</a>' % name, row, count=1)
    row = re.sub(r'text=[^"]*', 'text=' + share, row, count=1)
    row = re.sub(r'<td>[^<]*(<span class="vst[^"]*">[^<]*</span>)[^<]*</td>\s*</tr>$',
                 '<td>غير متاح</td></tr>', row)
    s = s.replace(anchor, anchor + row, 1)
    print('row inserted for v-160')
else:
    print('v-160 row already present')

open(PAGE, 'w', encoding='utf8').write(s)
