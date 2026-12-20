# -*- coding: utf-8 -*-
"""Show the four quarter scores on the WBLA match page and the results page.

Quarter scores live in box_team_stats (q1..q4). The WBLA match pages and the results page did not show
them, so a reader could not see the breakdown. Every number here comes from the database; a match with
any quarter missing is skipped (nothing is guessed). Idempotent marker block.

Usage: wbla_quarters.py ROOT
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = html.escape
START, END = '<!--qtr-start-->', '<!--qtr-end-->'

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
names = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from teams')}
rows = db.execute("""select b.match_id, b.team_id, b.q1,b.q2,b.q3,b.q4, m.team_a_id, m.team_b_id
                     from box_team_stats b join matches m on m.id=b.match_id
                     join tournaments t on t.id=m.tournament_id
                     where t.id=115 and b.q1 is not null and b.q2 is not null
                       and b.q3 is not null and b.q4 is not null""").fetchall()
by_match = {}
for r in rows:
    by_match.setdefault(r['match_id'], {})[r['team_id']] = (r['q1'], r['q2'], r['q3'], r['q4'])
made = 0
for mid, qs in by_match.items():
    m = db.execute('select team_a_id a, team_b_id b from matches where id=?', (mid,)).fetchone()
    if not m or m['a'] not in qs or m['b'] not in qs:
        continue
    ta, tb = m['a'], m['b']
    cells = ''.join('<tr><td style="border:1px solid #ddd;padding:3px 8px">%s</td>%s<td style="border:1px solid #ddd;padding:3px 8px"><b>%d</b></td></tr>'
                    % (E(names.get(t, '')), ''.join('<td style="border:1px solid #ddd;padding:3px 8px">%d</td>' % q for q in qs[t]), sum(qs[t]))
                    for t in (ta, tb))
    block = (START + '<div dir="rtl" style="margin:14px 0"><h3 style="font-size:16px;color:#1B2A41;margin:0 0 6px">نتيجة الأرباع</h3>'
             '<table dir="rtl" style="border-collapse:collapse;font-size:14px"><thead><tr>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">الفريق</th>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">الربع ١</th>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">الربع ٢</th>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">الربع ٣</th>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">الربع ٤</th>'
             '<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">المجموع</th>'
             '</tr></thead><tbody>' + cells + '</tbody></table></div>' + END)
    for f in ('p/m-%d.html' % mid, 'p/wbla-match-%d.html' % mid):
        path = os.path.join(ROOT, f)
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf8').read()
        s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
        if 'm-%d.html' % mid not in s and 'wbla-match-%d.html' % mid not in s:
            pass
        i = s.find('<div class="nw">')
        at = i + len('<div class="nw">') if i != -1 else s.find('<body')
        if at == -1:
            continue
        s = s[:at] + block + s[at:]
        io.open(path, 'w', encoding='utf8').write(s)
        made += 1
# the results page: one compact line under the match row
res = os.path.join(ROOT, 'p/wbla-2026-results.html')
if os.path.exists(res):
    s = io.open(res, encoding='utf8').read()
    s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    for mid, qs in by_match.items():
        m = db.execute('select team_a_id a, team_b_id b from matches where id=?', (mid,)).fetchone()
        if not m or m['a'] not in qs or m['b'] not in qs:
            continue
        link = 'wbla-match-%d.html' % mid
        i = s.find(link)
        if i == -1:
            continue
        j = s.find('</p>', i)
        if j == -1:
            continue
        line = ('<p style="margin:4px 0 0;font-size:13px;color:#444">' + START + 'الأرباع: %s' + END + '</p>') % ' · '.join(
            '%s %s' % (E(names.get(t, '')), '–'.join(str(q) for q in qs[t])) for t in (m['a'], m['b']))
        s = s[:j + len('</p>')] + line + s[j + len('</p>'):]
        made += 1
    io.open(res, 'w', encoding='utf8').write(s)
print('wbla_quarters: %d page(s) carry the quarter table' % made)
