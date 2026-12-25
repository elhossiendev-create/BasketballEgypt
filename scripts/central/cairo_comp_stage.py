# -*- coding: utf-8 -*-
"""Rebuild ONE stage block inside a Cairo competition page (c-*.html) from the DB.
Card markup matches the page's existing blocks. Idempotent: an existing stage block is
replaced in place, a missing one is appended after the last stage block.
Usage: cairo_comp_stage.py PAGE STAGE_ID [--dry]
"""
import sqlite3, sys, re, html, datetime, os

DB = '/tmp/central/multi_v3.db'
P = sys.argv[1]
SID = int(sys.argv[2])
DRY = '--dry' in sys.argv
E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
CS = 'border:1px solid #bbb;padding:4px'

c = sqlite3.connect(DB)
st = c.execute('select s.id,s.tournament_id,s.name_ar,s.has_standings,t.name_ar from stages s join tournaments t on t.id=s.tournament_id where s.id=?', (SID,)).fetchone()
if not st:
    sys.exit('stage %d not found' % SID)
sid, tid, sname, has_std, tname = st
season = '2026/2027'

page = open(P, encoding='utf8').read()

# team name -> href already used on this page (club page links)
links = {}
for href, name in re.findall(r'<a class="tl" href="([^"]+)">([^<]+)</a>', page):
    links.setdefault(html.unescape(name).strip(), href)


def tlink(nm):
    h = links.get(nm)
    return '<a class="tl" href="%s">%s</a>' % (h, E(nm)) if h else E(nm)


def time_ar(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    return '%02d:%s %s' % (h % 12 or 12, m, 'م' if h >= 12 else 'ص')


def dlabel(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[dt.weekday()], dt.day, MON[dt.month - 1], dt.year)


def dshort(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %02d/%02d' % (WD[dt.weekday()], dt.day, dt.month)


ms = c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,ta.name_ar,tb.name_ar,v.name_ar,m.team_a_id,m.team_b_id
  from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
  left join venues v on v.id=m.venue_id where m.stage_id=? order by m.match_date,m.match_time,m.id""", (SID,)).fetchall()
if not ms:
    sys.exit('stage %d has no matches' % SID)

# ---- matches block (day-grouped cards)
days = {}
for r in ms:
    days.setdefault(r[1], []).append(r)
cards = ''
for d in sorted(days):
    inner = ''
    for mid, dd, tm, stt, sa, sb, na, nb, vn, ia, ib in days[d]:
        done = sa is not None and sb is not None
        missing = (not done) and stt == 'finished'
        if done:
            sc = '<span class="sc">%d - %d</span>' % (sa, sb)
        elif missing:
            sc = '<span class="sc">\u2014</span>'
        else:
            sc = '<span class="sc">%s</span>' % time_ar(tm)
        if done:
            stat = '<span class="fin">انتهت</span>'
        elif missing:
            stat = ''
        elif stt == 'postponed':
            stat = '<span class="pst">مؤجلة</span>'
        else:
            stat = ''  # owner rule: the word «قادمة» never appears on a match card
        mp = ''
        inner += ('<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                  '<div class="vs"><span class="tl">%s</span> %s <span class="tl">%s</span></div>'
                  '<small>%s</small></div>') % (
            mid, mid, E(tname), E(dlabel(dd)), tlink(na or ''), sc, tlink(nb or ''), ' | '.join([x for x in (stat, time_ar(tm), ('📍 '+E(vn)) if vn else '', mp) if x]))
    cards += '<details class="grp dt"><summary>%s (%d)</summary><div class="gin"><div class="mcl">%s</div></div></details>' % (E(dshort(d)), len(days[d]), inner)
matches_block = '<details class="grp"><summary>المباريات (%d)</summary><div class="gin">%s</div></details>' % (len(ms), cards)

std_block = ''  # standings are kept verbatim from the existing block (see below)

new_block = ('<details class="grp stg" id="st%d" open><summary><a class="shl" href="#st%d">%s (%d)</a></summary>'
             '<div class="gin">%s%s</div></details>') % (sid, sid, E(sname), len(ms), std_block, matches_block)


def block_end(s, start):
    """index just past the matching </details> for the <details at start"""
    i, depth = start, 0
    while True:
        o = s.find('<details', i)
        cl = s.find('</details>', i)
        if cl < 0:
            return -1
        if 0 <= o < cl:
            depth += 1
            i = o + 8
        else:
            depth -= 1
            i = cl + 10
            if depth == 0:
                return i


marker = 'id="st%d"' % sid
out = page
if marker in page:
    s0 = page.rfind('<details', 0, page.find(marker))
    e0 = block_end(page, s0)
    old = page[s0:e0]
    k = old.find('<summary>الترتيب</summary>')
    if k >= 0:
        ds = old.rfind('<details', 0, k)
        de = block_end(old, ds)
        std_block = old[ds:de]
        new_block = ('<details class="grp stg" id="st%d" open><summary><a class="shl" href="#st%d">%s (%d)</a></summary>'
                     '<div class="gin">%s%s</div></details>') % (sid, sid, E(sname), len(ms), std_block, matches_block)
    out = page[:s0] + new_block + page[e0:]
    action = 'replaced'
else:
    lasts = [m.start() for m in re.finditer(r'<details class="grp stg"', page)]
    if not lasts:
        sys.exit('no stage blocks found in page')
    e0 = block_end(page, lasts[-1])
    out = page[:e0] + new_block + page[e0:]
    action = 'appended after last stage'

print('page %s | stage %d (%s) | %d matches | %s | standings %s | changed %s'
      % (os.path.basename(P), sid, sname, len(ms), action, bool(has_std), out != page))
if not DRY and out != page:
    open(P, 'w', encoding='utf8').write(out)
    print('written')
