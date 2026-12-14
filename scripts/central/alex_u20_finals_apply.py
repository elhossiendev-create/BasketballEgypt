# -*- coding: utf-8 -*-
"""Apply the two Alex Zone U20 men finals box scores (14 Dec 2026) to the database and put the
quarter table, attendance, duration and officials on the match pages. The sheet wins over the
site data. Usage: alex_u20_finals_apply.py [ROOT] [--dry]
"""
import io, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
DATA = json.load(io.open(os.path.join(ROOT, 'scripts/central/alex_u20_finals_2026_12_14.json'), encoding='utf8'))
DB = '/tmp/central/multi_v3.db'
if not os.path.exists(DB):
    DB = '/home/sandbox/basketball/central/multi_v3.db'
db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
AR_D = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR_D[int(c)] if c.isdigit() else c for c in str(n))


for m in DATA['matches']:
    mid = m['match_id']
    row = db.execute("select m.*, ta.name_ar a, tb.name_ar b from matches m left join teams ta on ta.id=m.team_a_id "
                     "left join teams tb on tb.id=m.team_b_id where m.id=?", (mid,)).fetchone()
    if not row:
        print('missing match', mid); continue
    print('before', mid, row['match_time'], row['score_a'], row['score_b'], row['status'])
    if not DRY:
        db.execute("update matches set match_time=?, score_a=?, score_b=?, status='finished', result_missing=0, "
                   "is_walkover=0 where id=?", (m['time'], m['score_a'], m['score_b'], mid))
    q = m['quarters']
    rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (ar(i + 1), ar(q['a'][i]), ar(q['b'][i]))
                   for i in range(4))
    extra = []
    if m.get('attendance'):
        extra.append('الحضور: %s' % ar(m['attendance']))
    if m.get('duration'):
        extra.append('مدة المباراة: %s' % m['duration'])
    if m.get('officials'):
        off = m['officials']
        bits = []
        if off.get('crew_chief'):
            bits.append('كرو شيف: %s' % off['crew_chief'])
        if off.get('umpires'):
            bits.append('حكام: %s' % '، '.join(off['umpires']))
        extra.append(' · '.join(bits))
    block = ('<!--ALQ--><h2>الأرباع</h2><table style="width:100%%;max-width:460px;border-collapse:collapse;margin:8px 0">'
             '<thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الربع</th>'
             '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>'
             '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th></tr></thead><tbody>%s'
             '<tr><td style="padding:6px"><b>المجموع</b></td><td style="padding:6px"><b>%s</b></td>'
             '<td style="padding:6px"><b>%s</b></td></tr></tbody></table>%s'
             '<p class="src">المصدر: شيت فيبا الرسمي للمباراة (Game No. %s)، 14 ديسمبر 2026.</p><!--/ALQ-->') % (
        row['a'], row['b'], rows, ar(m['score_a']), ar(m['score_b']),
        ('<p>%s</p>' % ' · '.join(extra)) if extra else '', m['game_no'])
    for path in (os.path.join(ROOT, 'p', 'm-%d.html' % mid),):
        if not os.path.exists(path):
            print('no page', path); continue
        s = io.open(path, encoding='utf8').read()
        if '<!--ALQ-->' in s:
            s = re.sub(r'<!--ALQ-->.*?<!--/ALQ-->', lambda _m: block, s, count=1, flags=re.S)
        else:
            i = s.find('<!--SHR-->')
            if i < 0:
                i = s.rfind('</body>')
            s = s[:i] + block + s[i:]
        if not DRY:
            io.open(path, 'w', encoding='utf8').write(s)
        print('quarters on', path)
if not DRY:
    db.commit()
print('done')
