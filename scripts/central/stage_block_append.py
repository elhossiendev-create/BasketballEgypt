# -*- coding: utf-8 -*-
"""Append a new stage block («pv-stg») to a competition page from the database.

Used when a stage exists in the database but the page has no block for it yet (for example a
final stage whose matches were recorded after the page was built). Cards follow the page's own
markup; every value comes from the database.

Usage: stage_block_append.py ROOT PAGE STAGE_ID
"""
import html
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
E = html.escape


def clock(t):
    if not t:
        return ''
    h, m = t[:5].split(':')
    h = int(h)
    return '%02d:%s %s' % (h % 12 or 12, m, 'ص' if h < 12 else 'م')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/'); args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    st = con.execute('select s.id,s.name_ar,t.name_ar from stages s join tournaments t on t.id=s.tournament_id where s.id=?', (sid,)).fetchone()
    if not st:
        print('stage not found'); return
    teams = {r['id']: (r['name_ar'], r['slug']) for r in con.execute('select id,name_ar,slug from teams')}
    venues = {r['id']: r['name_ar'] for r in con.execute('select id,name_ar from venues')}
    ms = [dict(r) for r in con.execute('select * from matches where stage_id=? order by match_date,match_time,id', (sid,))]
    if not ms:
        print('no matches'); return
    path = os.path.join(root, page)
    s = open(path, encoding='utf-8').read()
    if 'id="st%d"' % sid in s:
        print('block already exists'); return
    cards = []
    for m in ms:
        d = m['match_date']
        import datetime
        dt = datetime.date.fromisoformat(d)
        day = '%s %d %s %d' % (WD[dt.weekday()], dt.day, MON[dt.month - 1], dt.year)
        def tl(tid):
            nm, slug = teams.get(tid, ('', ''))
            href = 't-tm-%05d.html' % tid if not slug else 't-%s.html' % slug
            return '<a class="tl" href="%s">%s</a>' % (href, E(nm))
        if m['score_a'] is not None:
            win_a = m['score_a'] > m['score_b']
            a = '<span class="tb%s">%s<b class="sv">%d</b>%s</span>' % (' win' if win_a else '', tl(m['team_a_id']), m['score_a'], '<i class="wchk">✓</i>' if win_a else '')
            b = '<span class="tb%s">%s<b class="sv">%d</b>%s</span>' % ('' if win_a else ' win', tl(m['team_b_id']), m['score_b'], '' if win_a else '<i class="wchk">✓</i>')
            vs = a + '<span class="vsm">–</span>' + b
            fin = '<span class="fin">انتهت</span> | '
        else:
            vs = tl(m['team_a_id']) + ' × ' + tl(m['team_b_id'])
            fin = ''
        tail = ' | '.join(x for x in (clock(m['match_time']), E(venues.get(m['venue_id'], ''))) if x)
        cards.append('<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                     '<div class="vs">%s</div><small>%s%s</small></div>'
                     % (m['id'], m['id'], E(st['name_ar']), day, vs, fin, tail))
    blk = ('<details class="pv-stg" id="st%d" open><summary><span>%s</span>'
           '<small style="color:#2e7d32">انتهت · %d فرق · %d مباراة</small></summary><div class="pv-ms">%s</div></details>'
           % (sid, E(st['name_ar']), len({m['team_a_id'] for m in ms} | {m['team_b_id'] for m in ms}), len(ms), ''.join(cards)))
    last = s.rfind('</details>')
    out = s[:last + len('</details>')] + blk + s[last + len('</details>'):]
    open(path, 'w', encoding='utf-8').write(out)
    print('%s: stage %d block added (%d matches)' % (page, sid, len(ms)))


if __name__ == '__main__':
    main()
