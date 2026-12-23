# -*- coding: utf-8 -*-
"""Add the missing match cards of a stage to a competition page, using the page's own card markup.

The stage cards on a competition page are written once (by the poster generator) and later only
refreshed in place, so a match recorded afterwards never gets a card. This adds one card per match of
the stage that the page does not show yet, right at the top of that stage's card list, in the same
`<div class="mc" data-mu="m-<id>.html">` shape the rest of the page uses. Idempotent: a card already
on the page (anywhere) is left alone.

Usage: stage_card_add.py ROOT PAGE STAGE_ID
"""
import html
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
E = html.escape
AR_MONTH = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_DAY = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}


def date_ar(d):
    import datetime
    y, m, day = int(d[:4]), int(d[5:7]), int(d[8:10])
    wd = datetime.date(y, m, day).weekday()
    return '%s %d %s %d' % (AR_DAY[wd], day, AR_MONTH[m - 1], y)


def time_ar(t):
    if not t:
        return ''
    hh, mm = t.split(':')[:2]
    h = int(hh)
    suffix = 'ص' if h < 12 else 'م'
    h12 = h % 12 or 12
    return ('%d:%s %s' % (h12, mm, suffix)) if mm != '00' else ('%d %s' % (h12, suffix))


def fix_counts(h, stage):
    """the «المباريات (N)» and day-group «(N)» counters follow the cards actually in the block"""
    i = h.find('id="st%d"' % stage)
    if i < 0:
        return h
    j = h.find('id="st', i + 8)
    end = j if j > 0 else len(h)
    sec = h[i:end]
    chunks = re.split(r'(?=<details class="grp dt">)', sec)
    fixed = []
    for ch in chunks:
        n = ch.count('class="mc')
        ch = re.sub(r'(<summary>[^<()]*\()(\d+)(\))', lambda m: m.group(1) + str(n) + m.group(3), ch, count=1) if 'grp dt' in ch else ch
        fixed.append(ch)
    sec = ''.join(fixed)
    total = sec.count('class="mc')
    sec = re.sub(r'(<summary>المباريات \()(\d+)(\))', lambda m: m.group(1) + str(total) + m.group(3), sec, count=1)
    return h[:i] + sec + h[end:]


def main():
    root, page, stage = sys.argv[1], sys.argv[2], int(sys.argv[3])
    path = root.rstrip('/') + '/' + page if not page.startswith('/') else page
    h = open(path, encoding='utf-8').read()
    c = sqlite3.connect(DB)
    rows = list(c.execute("""select m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status,
                                    ta.name_ar, tb.name_ar, t.name_ar, v.name_ar
                             from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                             join tournaments t on t.id=m.tournament_id
                             left join venues v on v.id=m.venue_id
                             where m.stage_id=? order by m.match_date, m.match_time, m.id""", (stage,)))
    added = 0
    for mid, d, tm, sa, sb, st, a, b, tn, venue in rows:
        if 'm-%d.html' % mid in h:
            continue
        done = sa is not None and sb is not None
        hw, aw = (sa or 0) > (sb or 0), (sb or 0) > (sa or 0)
        score = ('<b class="sv">%d</b>' % sa if sa is not None else '')
        score_b = ('<b class="sv">%d</b>' % sb if sb is not None else '')
        state = '<span class="fin">انتهت</span>' if st == 'finished' else ('<span class="postp">مؤجلة</span>' if st == 'postponed' else '')
        meta = ' | '.join(x for x in (time_ar(tm), venue) if x)
        card = ('<div class="mc%s" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                '<div class="vs"><span class="tb%s"><span class="tl">%s</span>%s%s</span><span class="vsm">–</span>'
                '<span class="tb%s"><span class="tl">%s</span>%s%s</span></div>'
                '<small>%s%s</small></div>'
                % (' done' if done else '', mid, mid, E(tn), date_ar(d),
                   ' win' if hw else '', E(a), score, '<i class="wchk">✓</i>' if hw else '',
                   ' win' if aw else '', E(b), score_b, '<i class="wchk">✓</i>' if aw else '',
                   state, (' | ' + meta) if meta else ''))
        anchor = 'id="st%d"' % stage
        i = h.find(anchor)
        if i < 0:
            print('stage anchor %s not found' % anchor)
            return 1
        j = h.find('<div class="mc', i)
        if j < 0:
            print('no card list after %s' % anchor)
            return 1
        h = h[:j] + card + h[j:]
        added += 1
    h = fix_counts(h, stage)
    open(path, 'w', encoding='utf-8').write(h)
    print('stage_card_add: %d card(s) added to %s for stage %d' % (added, page, stage))
    return 0


if __name__ == '__main__':
    sys.exit(main())
