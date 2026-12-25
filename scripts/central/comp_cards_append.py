#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append a stage's match cards (under an <h3> stage heading) to a competition page's matches section.

For a stage that was created after its competition page was rendered. Cards follow the page's own
markup; a match without a verified score shows the site's dash, never a word like «لم تُعلن».
Team links are taken from the page itself, so nothing points at a page that does not exist.

Usage: comp_cards_append.py ROOT PAGE STAGE_ID [--apply]
"""
import html
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
E = html.escape


def _full_ar(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[dt.weekday()], dt.day, MO[dt.month], dt.year)


def adate(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[dt.weekday()], dt.day, MO[dt.month], dt.year)


def atime(t):
    if not t:
        return ''
    h, m = [int(x) for x in t.split(':')[:2]]
    return '%d:%02d %s' % (h % 12 or 12, m, 'ص' if h < 12 else 'م')


def main():
    root = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
    args = [a for a in sys.argv[1:] if not a.startswith('/') and not a.startswith('--')]
    page_rel, sid = args[0], int(args[1])
    apply_ = '--apply' in sys.argv
    path = os.path.join(root, page_rel)
    s = open(path, encoding='utf-8').read()
    if 'data-mu="m-%d.html"' % 0 and ('id="st%d"' % sid) in s:
        print('stage block already present'); return 0

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    st = con.execute('select s.name_ar, t.name_ar tname from stages s join tournaments t on t.id=s.tournament_id'
                     ' where s.id=?', (sid,)).fetchone()
    rows = con.execute(
        'select m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status, m.result_missing,'
        ' ta.name_ar an, tb.name_ar bn, v.name_ar vn'
        ' from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id'
        ' left join venues v on v.id=m.venue_id where m.stage_id=? order by m.match_date, m.match_time, m.id',
        (sid,)).fetchall()
    if not rows:
        sys.exit('stage %d has no matches' % sid)

    def tlink(nm):
        m = re.search(r'<a class="tl" href="([^"]+)">' + re.escape(nm) + r'</a>', s)
        return m.group(1) if m else None

    cards = []
    for r in rows:
        la, lb = tlink(r['an'] or ''), tlink(r['bn'] or '')
        a = ('<a class="tl" href="%s">%s</a>' % (la, E(r['an'] or ''))) if la else E(r['an'] or '')
        b = ('<a class="tl" href="%s">%s</a>' % (lb, E(r['bn'] or ''))) if lb else E(r['bn'] or '')
        if r['score_a'] is not None and r['score_b'] is not None:
            mid_html = ('<span class="tb">%s<b class="sv">%d</b></span><span class="vsm">–</span>'
                        '<span class="tb">%s<b class="sv">%d</b></span>' % (a, r['score_a'], b, r['score_b']))
        else:
            mid_html = ('<span class="tb">%s<b class="sv">—</b></span><span class="vsm">–</span>'
                        '<span class="tb">%s<b class="sv">—</b></span>' % (a, b))
        bits = ['<span class="fin">انتهت</span>'] if r['status'] == 'finished' else []
        t = atime(r['match_time'])
        if t:
            bits.append(t)
        if r['vn']:
            bits.append('📍 ' + E(r['vn']))
        has_page = os.path.exists(os.path.join(root, 'p', 'm-%d.html' % r['id']))
        head = ('<a href="m-%d.html">%s</a>' % (r['id'], E('%s | %s' % (st['tname'], adate(r['match_date']))))
                if has_page else E('%s | %s' % (st['tname'], adate(r['match_date']))))
        cards.append('<div class="mc%s"%s><small>%s</small><div class="vs">%s</div><small>%s</small></div>'
                     % (' done' if r['status'] == 'finished' else '',
                        (' data-mu="m-%d.html"' % r['id']) if has_page else '', head, mid_html, ' | '.join(bits)))
    block = '<h3 style="font-size:16px;color:#1B2A41;margin:18px 0 6px">%s</h3>' % E(st['name_ar']) + ''.join(cards)

    anchor = s.find('المباريات والنتائج')
    if anchor < 0:
        sys.exit('matches section not found in %s' % page_rel)
    nxt = s.find('<h2', anchor + 10)
    cut = nxt if nxt > 0 else len(s)
    if apply_:
        open(path, 'w', encoding='utf-8').write(s[:cut] + block + s[cut:])
    print('%s stage %d (%s): %d cards %s' % (page_rel, sid, st['name_ar'], len(cards), '' if apply_ else '(dry)'))

    # keep the page's own summary line in step with the new totals
    con2 = sqlite3.connect(DB)
    tid = con2.execute('select tournament_id from stages where id=?', (sid,)).fetchone()[0]
    n, stg, d1, d2 = con2.execute('select count(*), count(distinct stage_id), min(match_date), max(match_date)'
                                 ' from matches where tournament_id=?', (tid,)).fetchone()
    if apply_:
        txt = open(path, encoding='utf-8').read()
        txt = re.sub(r'\d+ مباريات في (?:\d+ مرحلة|مرحلتين|\d+ مراحل)، من [^،]+ إلى [^،]+',
                     '%d مباريات في %s، من %s إلى %s' % (n, 'مرحلتين' if stg == 2 else ('%d مراحل' % stg),
                                                        _full_ar(d1), _full_ar(d2)), txt, count=1)
        open(path, 'w', encoding='utf-8').write(txt)
    return 0


if __name__ == '__main__':
    sys.exit(main())
