# -*- coding: utf-8 -*-
"""Quarter scores and top scorers on the WBLA match pages, read from wbla_official.json
(the official record). Idempotent: the block sits between <!--WQ--> and <!--/WQ-->.
Run: wbla_quarters_block.py [ROOT]
"""
import io, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
OFF = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_official.json'), encoding='utf8'))['matches']
AR_D = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


def names():
    d = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']
    return {c['team_id']: c for c in d}


C = names()
done = 0
for m in OFF:
    q = m.get('quarters')
    if not q:
        continue
    mid = m['match_id']
    a, b = C.get(m['team_a']), C.get(m['team_b'])
    if not a or not b:
        continue
    tot_a, tot_b = sum(q['a']), sum(q['b'])
    rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        ar(i + 1), ar(q['a'][i]), ar(q['b'][i])) for i in range(4))
    top = m.get('top_scorers') or []
    ar_top = en_top = ''
    if top:
        bits_ar, bits_en = [], []
        for t in top:
            c = C.get(t['team']) or {}
            bits_ar.append('%s (%s) %s نقطة' % (t['name'], short_ar(c) if c else '', ar(t['pts'])))
            bits_en.append('%s (%s) %d pts' % (t['name'], c.get('en', ''), t['pts']))
        ar_top = '<p>أفضل مسجلة: %s.</p>' % ' · '.join(bits_ar)
        en_top = '<p>Top scorers: %s.</p>' % ' · '.join(bits_en)
    def short_ar(c):
        mm = re.search(r'\(([^)]+)\)', c.get('ar', ''))
        return mm.group(1) if mm else re.sub(r'\s*\([^)]*\)\s*$', '', c['ar_full']).strip()
    na, nb = short_ar(a), short_ar(b)
    ar_block = ('<!--WQ--><h2>الأرباع</h2><table class="wb-t" style="max-width:460px"><thead><tr>'
                '<th>الربع</th><th>%s</th><th>%s</th></tr></thead><tbody>%s'
                '<tr><td><b>المجموع</b></td><td><b>%s</b></td><td><b>%s</b></td></tr>'
                '</tbody></table>%s<!--/WQ-->') % (na, nb, rows, ar(tot_a), ar(tot_b), ar_top)
    en_block = ('<!--WQ--><h2>Quarter scores</h2><table class="wb-t" style="max-width:460px"><thead><tr>'
                '<th>Quarter</th><th>%s</th><th>%s</th></tr></thead><tbody>%s'
                '<tr><td><b>Total</b></td><td><b>%d</b></td><td><b>%d</b></td></tr>'
                '</tbody></table>%s<!--/WQ-->') % (a['en'], b['en'], rows, tot_a, tot_b, en_top)
    for path, blk in ((os.path.join(ROOT, 'p', 'm-%d.html' % mid), ar_block),
                      (os.path.join(ROOT, 'en/p', 'm-%d.html' % mid), en_block)):
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf8').read()
        if '<!--WQ-->' in s:
            s = re.sub(r'<!--WQ-->.*?<!--/WQ-->', lambda _m: blk, s, count=1, flags=re.S)
        else:
            i = s.find('<!--SHR-->')
            if i < 0:
                i = s.rfind('</body>')
            s = s[:i] + blk + s[i:]
        io.open(path, 'w', encoding='utf8').write(s)
        done += 1
print('match pages with quarters:', done)
