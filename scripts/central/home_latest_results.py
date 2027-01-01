# -*- coding: utf-8 -*-
"""بلوك «أحدث النتائج» في الرئيسية — من الداتابيز، آخر النتايج بالتاريخ.

المالك (عبر Main، ١ يناير ٢٠٢٧ ١١:٠٧ م): البلوك كان واقف على نتايج ٢–٣ ديسمبر؛ عايزه ياخد
آخر النتايج من الداتابيز ويتحدث في كل بيلد. البنية نفسها بنية كروت الرئيسية (v2h-card).
idempotent: بيعيد بناء محتوى v2h-grid اللي جوه قسم «أحدث النتائج» بس.
Usage: home_latest_results.py [ROOT] [--limit N]
"""
import html, io, os, re, sqlite3, sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
LIMIT = 6
if '--limit' in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index('--limit') + 1])
DB = '/tmp/central/multi_v3.db'
E = html.escape
AR = '٠١٢٣٤٥٦٧٨٩'


def mono(name):
    n = (name or '').strip()
    return E(n[0]) if n else ''


def card(row):
    mid, sa, sb, na, nb, stn, stid, vn = row
    win_a = 'v2h-win' if sa > sb else ''
    win_b = 'v2h-win' if sb > sa else ''
    link = 'p/m-%d.html' % mid if os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % mid)) else None
    comp_href = 'p/st-%d.html' % stid if os.path.exists(os.path.join(ROOT, 'p', 'st-%d.html' % stid)) else 'p/results.html'
    a = ('<a class="v2h-ml" href="%s" aria-label="%s × %s"></a>' % (link, E(na), E(nb))) if link else ''
    foot = '<div class="v2h-foot">%s</div>' % E(vn) if vn else ''
    return ('<article class="v2h-card">%s<div class="v2h-top"><div class="v2h-comp"><a href="%s">%s</a></div>'
            '<span class="v2h-chip">انتهت</span></div>\n<div class="v2h-body">'
            '<div class="v2h-team"><span class="v2h-mono">%s</span><div class="v2h-name">%s</div></div>'
            '<div class="v2h-score"><span class="%s">%d</span><i>–</i><span class="%s">%d</span></div>'
            '<div class="v2h-team"><span class="v2h-mono">%s</span><div class="v2h-name">%s</div></div></div>%s</article>'
            % (a, comp_href, E(stn), mono(na), E(na), win_a, sa, win_b, sb, mono(nb), E(nb), foot))


c = sqlite3.connect(DB)
rows = c.execute("""select m.id, m.score_a, m.score_b, ta.name_ar, tb.name_ar,
                           t.name_ar, m.stage_id, v.name_ar
                    from matches m
                    join teams ta on ta.id=m.team_a_id
                    join teams tb on tb.id=m.team_b_id
                    join tournaments t on t.id=m.tournament_id
                    left join venues v on v.id=m.venue_id
                    where m.status='finished' and m.score_a is not null and m.score_b is not null
                    order by m.match_date desc, coalesce(m.match_time,'00:00') desc, m.id desc
                    limit 40""").fetchall()
cards = []
for r in rows:
    if not os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % r[0])):
        continue
    cards.append(card(r))
    if len(cards) >= LIMIT:
        break
if not cards:
    print('no results to show'); sys.exit(0)

p = os.path.join(ROOT, 'index.html')
s = io.open(p, encoding='utf8').read()
i = s.find('أحدث النتائج')
if i < 0:
    print('no latest-results block'); sys.exit(0)
j = s.find('<div class="v2h-grid">', i)
if j < 0:
    print('no grid'); sys.exit(0)
# find the matching </div> of the grid
k = j + len('<div class="v2h-grid">'); depth = 1
while k < len(s) and depth:
    nxt_o = s.find('<div', k); nxt_c = s.find('</div>', k)
    if nxt_c < 0: break
    if 0 <= nxt_o < nxt_c:
        depth += 1; k = nxt_o + 4
    else:
        depth -= 1; k = nxt_c + 6
end = k - 6
new = s[:j] + '<div class="v2h-grid">' + ''.join(cards) + '</div>' + s[end + 6:]
if new != s:
    io.open(p, 'w', encoding='utf8').write(new)
    print('latest results: %d cards written' % len(cards))
else:
    print('latest results: unchanged (%d)' % len(cards))
