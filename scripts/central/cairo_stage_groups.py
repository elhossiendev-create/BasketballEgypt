# -*- coding: utf-8 -*-
"""Render ONE grouped stage of a Cairo competition page: each group gets its own block with a
standings table (computed from recorded results) and that group's matches under it.
Usage: cairo_stage_groups.py PAGE STAGE_ID [--dry]
Idempotent: replaces the stage block in place (same <details id="stN"> anchor)."""
import datetime
import html
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
P = sys.argv[1]
SID = int(sys.argv[2])
DRY = '--dry' in sys.argv
E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
TH = 'border:1px solid #bbb;padding:4px;background:#eee'
TD = 'border:1px solid #bbb;padding:4px'

c = sqlite3.connect(DB)
st = c.execute('select s.id,s.name_ar,t.name_ar from stages s join tournaments t on t.id=s.tournament_id where s.id=?', (SID,)).fetchone()
if not st:
    sys.exit('stage %d not found' % SID)
sname, tname = st[1], st[2]

page = open(P, encoding='utf8').read()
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


groups = c.execute('select id,name_ar from groups where stage_id=? order by id', (SID,)).fetchall()
if not groups:
    sys.exit('stage %d has no groups' % SID)

out_groups = ''
total = 0
for gid, gname in groups:
    rows = c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,ta.name_ar,tb.name_ar,
                               v.name_ar,m.team_a_id,m.team_b_id
                        from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
                        left join venues v on v.id=m.venue_id where m.stage_id=? and m.group_id=?
                        order by m.match_date,m.match_time,m.id""", (SID, gid)).fetchall()
    total += len(rows)
    table = {}
    for mid, dd, tm, stt, sa, sb, na, nb, vn, ia, ib in rows:
        for tid_, nm in ((ia, na), (ib, nb)):
            if tid_ and nm:
                table.setdefault(tid_, {'name': nm, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0, 'pts': 0})
        if sa is not None and sb is not None and ia and ib:
            a, b = table[ia], table[ib]
            a['p'] += 1; b['p'] += 1
            a['pf'] += sa; a['pa'] += sb; b['pf'] += sb; b['pa'] += sa
            if sa > sb:
                a['w'] += 1; b['l'] += 1; a['pts'] += 2
            else:
                b['w'] += 1; a['l'] += 1; b['pts'] += 2
    order = sorted(table.values(), key=lambda r: (-r['pts'], -(r['pf'] - r['pa']), -r['pf'], r['name']))
    std = ['<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>']
    std += ['<th style="%s">%s</th>' % (TH, h) for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'النقاط')]
    std.append('</tr></thead><tbody>')
    for i, r in enumerate(order, 1):
        cells = (i, r['name'], r['p'], r['w'], r['l'], r['pf'], r['pa'], r['pts'])
        std.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, tlink(v) if k == 1 else E(str(v)))
                                    for k, v in enumerate(cells)) + '</tr>')
    std.append('</tbody></table></div>')

    days = {}
    for r in rows:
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
            inner += ('<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                      '<div class="vs"><span class="tl">%s</span> %s <span class="tl">%s</span></div>'
                      '<small>%s</small></div>') % (
                mid, mid, E(tname), E(dlabel(dd)), tlink(na or ''), sc, tlink(nb or ''),
                ' | '.join([x for x in (stat, time_ar(tm), ('📍 '+E(vn)) if vn else '') if x]))
        cards += ('<details class="grp dt"><summary>%s (%d)</summary><div class="gin"><div class="mcl">%s</div></div></details>'
                  % (E(dshort(d)), len(days[d]), inner))
    out_groups += ('<details class="grp" open><summary>%s (%d)</summary><div class="gin">%s'
                   '<details class="grp"><summary>المباريات (%d)</summary><div class="gin">%s</div></details>'
                   '</div></details>') % (E(gname), len(rows), ''.join(std), len(rows), cards)

new_block = ('<details class="grp stg" id="st%d" open><summary><a class="shl" href="#st%d">%s (%d)</a></summary>'
             '<div class="gin">%s</div></details>') % (SID, SID, E(sname), total, out_groups)


def block_end(s, start):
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


marker = 'id="st%d"' % SID
if marker not in page:
    sys.exit('stage block %d not on this page' % SID)
s0 = page.rfind('<details', 0, page.find(marker))
e0 = block_end(page, s0)
out = page[:s0] + new_block + page[e0:]
print('page %s | stage %d (%s) | %d groups | %d matches | changed %s'
      % (os.path.basename(P), SID, sname, len(groups), total, out != page))
if not DRY and out != page:
    open(P, 'w', encoding='utf8').write(out)
    print('written')
