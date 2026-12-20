# -*- coding: utf-8 -*-
"""Rebuild the match rows inside one stage block of a tournament page, straight from the database.

The block's rows (div.pv-m) are the only place a stage's matches are listed on the tournament page.
They were injected once and then never refreshed: a fixture that got played kept «×», and some rows
carried doubled team-page hrefs (t-t-….html.html). This rewrites each row from `matches` — date,
time, venue, both teams linked through team_link, and the score when the match is finished.

Never invents anything: a time or a venue the database does not hold is simply absent.
Usage: stage_block_cards.py ROOT PAGE STAGE_ID
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = sys.argv[2]
STAGE = int(sys.argv[3])
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
sys.path.insert(0, '/tmp/central')
import team_link as TL

AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
tid = db.execute("select tournament_id from stages where id=?", (STAGE,)).fetchone()[0]

def ar_time(t):
    if not t:
        return ''
    h, m = [int(x) for x in str(t).split(':')[:2]]
    suffix = 'ص' if h < 12 else 'م'
    h12 = h % 12 or 12
    return '%d:%02d %s' % (h12, m, suffix)

def ar_date(d):
    if not d:
        return ''
    y, mo, day = [int(x) for x in d.split('-')]
    return '%s %d %s %d' % (AR_D[datetime.date(y, mo, day).weekday()], day, AR_M[mo - 1], y)

rows = db.execute("""select m.id, m.match_date, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover,
                            m.team_a_id ia, m.team_b_id ib, coalesce(ta.name_ar, m.slot_a) a,
                            coalesce(tb.name_ar, m.slot_b) b, v.name_ar vn
                     from matches m left join teams ta on ta.id = m.team_a_id
                     left join teams tb on tb.id = m.team_b_id
                     left join venues v on v.id = m.venue_id
                     where m.stage_id = ? and m.status <> 'cancelled'
                     order by m.match_date is null, m.match_date, m.match_time, m.id""", (STAGE,)).fetchall()

def link(team_id, name):
    slug = TL.get(ROOT, tid, team_id) if team_id else None
    if not slug:
        slug = TL.get(ROOT, None, team_id) if team_id else None
    if slug:
        return '<a class="tl" href="%s">%s</a>' % (E(slug), E(name))
    return E(name)

out = []
for r in rows:
    bits = [ar_date(r['match_date']), ar_time(r['match_time'])]
    line = ' · '.join([b for b in bits if b])
    if r['vn']:
        line = (line + ' · ' if line else '') + '📍 ' + r['vn']
    mid = r['id']
    if r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None:
        middle = '<b>%d – %d</b>' % (r['score_a'], r['score_b'])
    elif r['status'] == 'postponed':
        middle = '<span class="vs">×</span>'
    else:
        middle = '<span class="vs">×</span>'
    out.append('<div class="pv-m" data-mu="m-%d.html"><small>%s</small><div>%s %s %s</div></div>'
               % (mid, E(line), link(r['ia'], r['a']), middle, link(r['ib'], r['b'])))

p = os.path.join(ROOT, PAGE)
s = io.open(p, encoding='utf8').read()
m = re.search(r'(<details class="[^"]*\bstg\b[^"]*"[^>]*id="st%d".*?</details>)' % STAGE, s, re.S)
if not m:
    print('stage_block_cards: block st%d not found in %s' % (STAGE, PAGE)); sys.exit(0)
blk = m.group(1)
first = blk.find('<div class="pv-m"')
last = blk.rfind('<div class="pv-m"')
if first < 0:
    print('stage_block_cards: no match rows in st%d' % STAGE); sys.exit(0)
end = blk.find('</div></div>', last) + len('</div></div>')
newblk = blk[:first] + ''.join(out) + blk[end:]
s = s[:m.start(1)] + newblk + s[m.end(1):]
io.open(p, 'w', encoding='utf8').write(s)
print('stage_block_cards: %s st%d -> %d row(s) rebuilt' % (PAGE, STAGE, len(out)))
