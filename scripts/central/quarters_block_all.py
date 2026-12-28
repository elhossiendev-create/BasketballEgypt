# -*- coding: utf-8 -*-
"""Quarter-by-quarter scores (Q1–Q4 + total) on every match page that has them.

Owner's request (28 Dec 2026): every Alianz match shows its four quarters on the match page, not just
the final score. Generalised the same day so any finished match with four stored quarters shows them,
whatever the competition (women's Murtabit final included). The numbers come from box_team_stats (q1..q4), which are filled only from the
official federation platform / FIBA LiveStats game page. A match missing any quarter is skipped —
nothing is guessed.

Idempotent: the block sits between <!--aq-start--> and <!--aq-end--> and is rewritten on every run.

Usage: quarters_block_all.py [ROOT]
"""
import html
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = html.escape
START, END = '<!--aq-start-->', '<!--aq-end-->'

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
names = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from teams')}
names_en = {r['id']: (r['name_en'] or r['name_ar']) for r in db.execute('select id,name_en,name_ar from teams')}
rows = db.execute("""select b.match_id, b.team_id, b.q1,b.q2,b.q3,b.q4, m.team_a_id, m.team_b_id
                     from box_team_stats b join matches m on m.id=b.match_id
                     where m.status='finished'
                       and b.q1 is not null and b.q2 is not null and b.q3 is not null and b.q4 is not null""",
                  ).fetchall()
by_match = {}
for r in rows:
    by_match.setdefault(r['match_id'], {})[r['team_id']] = (r['q1'], r['q2'], r['q3'], r['q4'])

LABELS = {
    'ar': ('نتيجة الأرباع', 'الفريق', ('الربع ١', 'الربع ٢', 'الربع ٣', 'الربع ٤'), 'المجموع'),
    'en': ('Quarter scores', 'Team', ('Q1', 'Q2', 'Q3', 'Q4'), 'Total'),
}


def block(mid, qs, a, b, lang):
    title, team_h, qh, tot_h = LABELS[lang]
    nm = names if lang == 'ar' else names_en
    cells = ''
    for t in (a, b):
        cells += ('<tr><td style="border:1px solid #ddd;padding:3px 8px">%s</td>%s'
                  '<td style="border:1px solid #ddd;padding:3px 8px"><b>%d</b></td></tr>'
                  % (E(nm.get(t, '')), ''.join('<td style="border:1px solid #ddd;padding:3px 8px">%d</td>' % q
                                               for q in qs[t]), sum(qs[t])))
    heads = ''.join('<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">%s</th>' % E(h)
                    for h in (team_h,) + qh + (tot_h,))
    return (START + '<div dir="%s" style="margin:14px 0"><h3 style="font-size:16px;color:#1B2A41;margin:0 0 6px">%s</h3>'
            '<table dir="%s" style="border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></div>' % ('rtl' if lang == 'ar' else 'ltr', E(title),
                                                 'rtl' if lang == 'ar' else 'ltr', heads, cells) + END)


# Only a match whose four quarters add up to its final score on both sides is rendered: a sheet that
# does not reconcile is not published (nothing is guessed or "fixed" here).
valid = {}
for mid, qs in by_match.items():
    m = db.execute('select team_a_id a, team_b_id b, score_a, score_b from matches where id=?', (mid,)).fetchone()
    if not m or m['a'] not in qs or m['b'] not in qs:
        continue
    if sum(qs[m['a']]) != m['score_a'] or sum(qs[m['b']]) != m['score_b']:
        continue
    valid[mid] = qs
by_match = valid

# A page that carries a block but no longer qualifies (bad sums, result removed) loses the block.
import glob as _glob
for _path in sorted(_glob.glob(os.path.join(ROOT, 'p/m-*.html')) +
                    _glob.glob(os.path.join(ROOT, 'en/p/m-*.html'))):
    _s = io.open(_path, encoding='utf8').read()
    if START in _s:
        _t = re.sub(re.escape(START) + '.*?' + re.escape(END), '', _s, flags=re.S)
        if _t != _s:
            io.open(_path, 'w', encoding='utf8').write(_t)

made = 0
for mid, qs in by_match.items():
    m = db.execute('select team_a_id a, team_b_id b from matches where id=?', (mid,)).fetchone()
    if not m or m['a'] not in qs or m['b'] not in qs:
        continue
    for rel, lang in (('p/m-%d.html' % mid, 'ar'), ('en/p/m-%d.html' % mid, 'en')):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf8').read()
        s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
        blk = block(mid, qs, m['a'], m['b'], lang)
        i = s.find('<div class="nw">')
        at = i + len('<div class="nw">') if i != -1 else s.find('<body')
        if at == -1:
            continue
        s = s[:at] + blk + s[at:]
        io.open(path, 'w', encoding='utf8').write(s)
        made += 1
print('quarters_block_all: %d page(s) carry the quarter table' % made)
