# -*- coding: utf-8 -*-
"""Compare poster rows (hardcoded from the images) with what the page currently shows."""
import re, html

def norm(x):
    x = html.unescape(x or '')
    x = re.sub(r'[\u064B-\u0652]', '', x)
    for a, b in [('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي'), ('ؤ', 'و'), ('ئ', 'ي')]:
        x = x.replace(a, b)
    x = re.sub(r'[\s\.\(\)\u00a0]+', '', x)
    for a, b in [('الصيدالقطاميه','صيدالقطاميه'),('طوخ','طوح'),('سيني','سيتي'),('الشباب','الشبان'),
                 ('رايوند','ريباوند'),('ريوند','ريباوند'),('زهورالتجمع','الزهورالتجمع'),
                 ('دجله','واديدجله'),('بتروجت','بتروجيت'),('مشالجزيره','مشالجزيره'),
                 ('جرينهيلزب','جرينهيلزب'),('هيليوبليس','هليوبوليس'),('واديدجلهالوتس','واديدجلهلوتس')]:
        x = x.replace(a, b)
    return x

def cards(page, date):
    s = open('/tmp/gm/p/' + page + '.html', encoding='utf8').read()
    out = []
    chunks = s.split('data-mu="m-')[1:]
    for ch in chunks:
        k = ch.find('الموقع على الخريطة</a>')
        blk = ch[:k + 40] if k > 0 else ch[:1200]
        if date not in html.unescape(blk[:1200]):
            continue
        t = re.findall(r'title="([^"]+)"', blk)
        tm = re.search(r'class="mrm">([^<]+)', blk)
        ven = re.search(r'>([^<>]+) - الموقع على الخريطة', blk)
        court = re.search(r'ملعب (\d+)', blk)
        out.append(dict(a=t[0] if t else '?', b=t[1] if len(t) > 1 else '?',
                        tm=tm.group(1).strip() if tm else '?',
                        ven=ven.group(1).strip() if ven else '?',
                        court=('ملعب ' + court.group(1)) if court else ''))
    return out

POSTERS = {}
ns={}
exec(open('/tmp/central/poster_data.py', encoding='utf8').read(), ns)
POSTERS.update(ns['P'])

for page, (date, rows) in POSTERS.items():
    got = cards(page, date)
    print('#####', page, '| poster', len(rows), '| page', len(got))
    used = set()
    for (a, b, tm, ven, court) in rows:
        hit = None
        for i, c in enumerate(got):
            if i in used:
                continue
            if {norm(a), norm(b)} == {norm(c['a']), norm(c['b'])}:
                hit = i
                break
        if hit is None:
            print('   NOT ON PAGE:', a, '|', b, '|', tm, '|', ven, court)
            continue
        used.add(hit)
        c = got[hit]
        diffs = []
        if tm != c['tm']:
            diffs.append('time poster %s / page %s' % (tm, c['tm']))
        if norm(ven) != norm(c['ven']):
            diffs.append('venue poster %s / page %s' % (ven, c['ven']))
        if court and court != c['court']:
            diffs.append('court poster %s / page %s' % (court, c['court'] or '-'))
        if diffs:
            print('   DIFF %s | %s ::' % (a, b), ' ; '.join(diffs))
    for i, c in enumerate(got):
        if i not in used:
            print('   ONLY ON PAGE:', c['a'], '|', c['b'], '|', c['tm'], '|', c['ven'], c['court'])
