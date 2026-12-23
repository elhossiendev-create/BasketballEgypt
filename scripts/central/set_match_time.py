#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اضبط ساعة ماتش محدد: الداتابيز + صفحة الماتش (عربي/إنجليزي) + المرحلة + صفحة البطولة + بانل الهوم.

Owner via Main (23 Dec 2026): «ماتش الجمعة ٢٥/١٢ سبورتنج أ × سموحة أ … ٠٩:٠٠ = ٩ الصبح. سجّله
09:00 ص واعتمده وانشره في المرحلة وفي مباريات الجمعة».

Usage: set_match_time.py ROOT --match ID --time HH:MM [--apply]
"""
import os, re, sqlite3, sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
args = sys.argv[1:]
def opt(n, d=None):
    return args[args.index(n) + 1] if n in args else d
APPLY = '--apply' in args
MID = int(opt('--match', 5775))
TIME = opt('--time', '09:00')
DB = '/tmp/central/multi_v3.db'

AR_D = '٠١٢٣٤٥٦٧٨٩'
def ar_num(s):
    return ''.join(AR_D[int(ch)] if ch.isdigit() else ch for ch in s)


def label(t):
    h, m = [int(x) for x in t.split(':')]
    if h < 12:
        return '%d:%02d ص' % (h, m)
    return '%d:%02d م' % (h - 12 if h > 12 else 12, m)


c = sqlite3.connect(DB)
c.execute("update matches set match_time=? where id=?", (TIME, MID))
c.commit()
print('db: match', MID, 'time', TIME)

lab = label(TIME)
changed = []
for path, lang in ((ROOT + '/p/m-%d.html' % MID, 'ar'), (ROOT + '/en/p/m-%d.html' % MID, 'en')):
    if not os.path.exists(path):
        print('missing', path)
        continue
    s = open(path, encoding='utf8').read()
    o = s
    # card: empty time slot, or a time already there (a correction re-runs this script)
    s = re.sub(r'<small>\s*(?:\d{1,2}:\d{2} [صم] )?\| 📍', '<small>%s | 📍' % lab, s, count=1)
    # description sentence: append the time before the closing full stop
    s = re.sub(r'((?:ديسمبر|December) 2026)(، \d{1,2}:\d{2} [صم]| at \d{2}:\d{2})?(\.</p>)',
               (r'\1، %s\3' % lab) if lang == 'ar' else (r'\1 at %s\3' % TIME), s, count=1)
    # English page: the fixture is a details table — add a Time row after Date
    if lang == 'en' and '>Time<' in s:
        s = re.sub(r'(>Time</td><td style="border:1px solid #bbb;padding:5px">)[^<]*(</td>)', r'\g<1>%s\g<2>' % TIME, s, count=1)
    if lang == 'en' and '>Time<' not in s:
        s = re.sub(r'(<td style="border:1px solid #bbb;padding:5px">[^<]*2026</td></tr>)',
                   r'\1<tr><td style="border:1px solid #bbb;padding:5px;background:#FFF3EA;font-weight:700">Time</td>'
                   r'<td style="border:1px solid #bbb;padding:5px">%s</td></tr>' % TIME, s, count=1)
    # structured data start time
    s = re.sub(r'("startDate": "\d{4}-\d{2}-\d{2})(")', r'\1T%s\2' % TIME, s, count=1)
    if s != o:
        if APPLY:
            open(path, 'w', encoding='utf8').write(s)
        changed.append(path)
print('match pages changed:', len(changed))

# the site-wide matches list carries its own copy of the card
for path in (ROOT + '/p/matches.html', ROOT + '/en/p/en-matches.html'):
    if not os.path.exists(path):
        continue
    s = open(path, encoding='utf8').read()
    i = s.find('data-mu="m-%d.html"' % MID)
    if i < 0:
        print('matches list: card not found in', os.path.basename(path))
        continue
    j = s.find('</div>', i + 4000)
    seg = s[i:i + 4000]
    new_seg = re.sub(r'<small>\s*(?:\d{1,2}:\d{2} [صم] )?\| 📍', '<small>%s | 📍' % lab, seg, count=1)
    if new_seg != seg:
        if APPLY:
            open(path, 'w', encoding='utf8').write(s[:i] + new_seg + s[i + 4000:])
        print('matches list updated:', os.path.basename(path))
