# -*- coding: utf-8 -*-
"""أبطال منطقة البحيرة ٢٠٢٦/٢٠٢٧ على صفحات البطولة وصفحة المنطقة (قرار المالك ٢ يناير ٢٠٢٧).

من الصفحة الرسمية لمنطقة البحيرة لكرة السلة (قراءة عامة، ٢ يناير ٢٠٢٧):
  • مركز شباب الحرية — بطل دوري منطقة البحيرة شباب تحت ٢٠ سنة (بوست ٢٧ ديسمبر ١٢:٣٤ ص)
  • ألعاب دمنهور — بطل ناشئين تحت ١٦ سنة (بوست ٢٧ ديسمبر ١٢:٣١ ص)
  • ألعاب دمنهور — بطل ناشئين تحت ١٨ سنة (بوست ٢٣ ديسمبر ٦:٠١ م)
ومصدر رابع من المالك نفسه (٢ يناير ٢٠٢٧): مركز شباب الحرية بطل منطقة البحيرة ناشئين تحت ١٤ سنة.

بلوك بادج بس، من غير أي نتايج أو جداول. idempotent: بيمسح البلوك ويكتبه تاني.
Usage: beheira_champions_2027_01_02.py [ROOT] [--apply]
"""
import os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
START, END = '<!--BCHAMP:start-->', '<!--BCHAMP:end-->'
SRC = ('المصادر: بوسترات الصفحة الرسمية لمنطقة البحيرة لكرة السلة (٢٣ و٢٧ ديسمبر ٢٠٢٦)، '
       'والحسين محمود محمد (٢ يناير ٢٠٢٧) لتحت ١٤ سنة أولاد.')

CHAMPS = [
    ('p/s-beheira-u20.html', [['بطل دوري منطقة البحيرة شباب تحت ٢٠ سنة ٢٠٢٦/٢٠٢٧', 'مركز شباب الحرية']]),
    ('p/s-beheira-u16.html', [['بطل منطقة البحيرة ناشئين تحت ١٦ سنة ٢٠٢٦/٢٠٢٧', 'ألعاب دمنهور']]),
    ('p/s-beheira-u18.html', [['بطل منطقة البحيرة ناشئين تحت ١٨ سنة ٢٠٢٦/٢٠٢٧', 'ألعاب دمنهور']]),
    ('p/s-beheira-u14.html', [['بطل منطقة البحيرة ناشئين تحت ١٤ سنة ٢٠٢٦/٢٠٢٧', 'مركز شباب الحرية'],
                               ['بطل منطقة البحيرة ناشئات تحت ١٤ سنة ٢٠٢٦/٢٠٢٧', 'راية']]),
]
ZONE = ('p/z-beheira.html', [
    ['بطل دوري منطقة البحيرة شباب تحت ٢٠ سنة ٢٠٢٦/٢٠٢٧', 'مركز شباب الحرية'],
    ['بطل منطقة البحيرة ناشئين تحت ١٨ سنة ٢٠٢٦/٢٠٢٧', 'ألعاب دمنهور'],
    ['بطل منطقة البحيرة ناشئين تحت ١٦ سنة ٢٠٢٦/٢٠٢٧', 'ألعاب دمنهور'],
    ['بطل منطقة البحيرة ناشئين تحت ١٤ سنة ٢٠٢٦/٢٠٢٧', 'مركز شباب الحرية'],
    ['بطل منطقة البحيرة ناشئات تحت ١٤ سنة ٢٠٢٦/٢٠٢٧', 'راية'],
])

def block(items):
    lines = ''.join('<div style="margin:2px 0">🏆 <b>%s:</b> %s</div>' % (t, c) for t, c in items)
    return (START +
            '<div style="background:#1B2A41;color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:12px 0;font-size:17px;line-height:1.9">'
            + lines +
            '<div style="font-size:12px;opacity:.85;margin-top:6px">' + SRC + '</div></div>' + END)


# سجل البطل في الداتابيز (tournament_champion) — مصدر واحد للحقيقة
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import champion_policy
DB = '/tmp/central/multi_v3.db'
DB_ROWS = [(49, 'مركز شباب الحرية'), (41, 'ألعاب دمنهور'), (33, 'ألعاب دمنهور'),
           (25, 'مركز شباب الحرية'), (29, 'راية')]
blocked = champion_policy.load()
if APPLY:
    c = sqlite3.connect(DB)
    for tid, champ in DB_ROWS:
        if tid in blocked:
            print('champion blocked by policy, not recorded:', tid)
            continue
        c.execute('insert or replace into tournament_champion(tournament_id,champion) values(?,?)', (tid, champ))
    c.commit(); c.close()
    print('tournament_champion updated:', DB_ROWS)

jobs = list(CHAMPS) + [ZONE]
for rel, items in jobs:
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', rel)
        continue
    s = open(path, encoding='utf8').read()
    orig = s
    b = block(items)
    if START in s and END in s:
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END), b, s, flags=re.S)
        action = 'replaced'
    else:
        s = re.sub(r'(</h1>)', r'\1' + b, s, count=1)
        action = 'inserted'
    if s != orig and APPLY:
        open(path, 'w', encoding='utf8').write(s)
    print('beheira champions %s: %s (%d line%s)%s' % (rel, action, len(items), '' if len(items) == 1 else 's', '' if APPLY else ' [dry-run]'))
