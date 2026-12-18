# -*- coding: utf-8 -*-
"""Append missing finished WBLA matches (tournament 115) to p/wbla-2026-results.html as result cards.
Additive only: existing cards are kept, new ones are inserted in date order inside the «النتائج» block.
Country labels come from the cards already on the page (no guessing).
"""
import sqlite3, io, re, html, os
from datetime import datetime
E = html.escape
R = '/tmp/gm'; P = R + '/p/wbla-2026-results.html'; TID = 115
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
q = db.execute
AR_M = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def d(x):
    y,m,dd = map(int, x.split('-')); return '%d %s %d' % (dd, AR_M[m-1], y)
t = io.open(P, encoding='utf-8').read()
have = set(re.findall(r'wbla-match-(\d+)\.html', t))
# country map from existing cards: <span>NAME</span><em>COUNTRY</em>
cmap = {}
for m in re.finditer(r'<span>([^<]+)</span><em>([^<]+)</em>', t):
    cmap[m.group(1).strip()] = m.group(2).strip()
rows = q("""select m.id,m.match_date,m.match_time,m.score_a,m.score_b,ta.name_ar ta,tb.name_ar tb,s.name_ar st,g.name_ar g
            from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
            left join stages s on s.id=m.stage_id left join groups g on g.id=m.group_id
            where m.tournament_id=? and m.status='finished' and m.score_a is not null
            order by m.match_date, coalesce(m.match_time,'99:99')""", (TID,)).fetchall()
new = [r for r in rows if str(r['id']) not in have]
print('existing cards', len(have), 'missing', len(new))
def card(r):
    stage = (r['st'] or '').replace('المباريات القادمة','')
    grp = r['g'] or ''
    head = d(r['match_date']) + (' · ' + E(stage) if stage else '') + (' · ' + E(grp) if grp else '') + (' · ' + E(r['match_time']) if r['match_time'] else '')
    def rt(nm, sc):
        c = cmap.get(nm, '')
        return '<div class="rt"><span>%s</span><em>%s</em><b>%d</b></div>' % (E(nm), E(c), sc)
    return ('<div class="res"><div class="rh">%s</div><div class="rb">%s%s</div>'
            '<p style="margin:8px 0 0;font-size:13px"><a class="wb-a" href="wbla-match-%d.html">صفحة المباراة والإحصاءات</a></p></div>'
            % (head, rt(r['ta'], r['score_a']), rt(r['tb'], r['score_b']), r['id']))
if new:
    anchor = '<h2 id="res">النتائج</h2>' if '<h2 id="res">النتائج</h2>' in t else None
    m = re.search(r'<h2[^>]*>\s*النتائج\s*</h2>', t)
    assert m, 'results heading not found'
    ins = ''.join(card(r) for r in new)
    # insert after the heading, before the first existing card (newest-first page order is date asc already)
    t = t[:m.end()] + ins + t[m.end():]
    io.open(P, 'w', encoding='utf-8').write(t)
    print('inserted', len(new))
