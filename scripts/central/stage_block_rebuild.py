# -*- coding: utf-8 -*-
"""Rebuild one stage block (<details class="pv-stg" id="stN">) on a competition page from the DB.

A stage block was rendered once, so after a result lands its cards keep «×», its summary still says
«انتهت» for a half-played round, and the placement table never appears. This rewrites the whole block
for that stage: summary (state, team count, match count), the group table when the stage has one, and
one card per match with its score/status. Everything else on the page is left untouched. Idempotent.

Usage: stage_block_rebuild.py ROOT PAGE STAGE_ID
"""
import html
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
E = html.escape
TD = 'border:1px solid #bbb;padding:4px'
TH = 'border:1px solid #bbb;padding:4px;background:#eee'
AR_MONTH = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_DAY = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}


def date_ar(d):
    import datetime
    y, m, day = int(d[:4]), int(d[5:7]), int(d[8:10])
    return '%s %d %s %d' % (AR_DAY[datetime.date(y, m, day).weekday()], day, AR_MONTH[m - 1], y)


def time_ar(t):
    if not t:
        return ''
    hh, mm = t.split(':')[:2]
    h = int(hh)
    return ('%d:%s %s' % (h % 12 or 12, mm, 'ص' if h < 12 else 'م'))


def main():
    root, page, stage = sys.argv[1].rstrip('/'), sys.argv[2], int(sys.argv[3])
    path = '%s/%s' % (root, page)
    h = open(path, encoding='utf-8').read()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    name = c.execute("select name_ar from stages where id=?", (stage,)).fetchone()[0]
    rows = list(c.execute("""select m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status,
                                    ta.id aid, ta.name_ar a, tb.id bid, tb.name_ar b, v.name_ar venue
                             from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                             left join venues v on v.id=m.venue_id
                             where m.stage_id=? order by m.match_date, m.match_time, m.id""", (stage,)))
    teams = {r['aid'] for r in rows} | {r['bid'] for r in rows}
    finished = [r for r in rows if r['status'] == 'finished' and r['score_a'] is not None]
    upcoming = [r for r in rows if r['status'] != 'finished']
    state = 'انتهت' if rows and not upcoming else ('جارية' if finished else '')
    # group table, when the stage has a group with standings
    gid = c.execute("select id from groups where stage_id=? order by ordinal limit 1", (stage,)).fetchone()
    table = ''
    if gid:
        st = list(c.execute("""select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts
                               from standings s join teams t on t.id=s.team_id
                               where s.group_id=? order by s.rank""", (gid[0],)))
        if st:
            body = ''.join(
                '<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
                '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%+d</td>'
                '<td style="%s"><b>%d</b></td></tr>'
                % (TD, r[0], TD, E(r[1]), TD, r[2], TD, r[3], TD, r[4], TD, r[5], TD, r[6], TD, r[7], TD, r[8]) for r in st)
            head = ''.join('<th style="%s">%s</th>' % (TH, x) for x in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'))
            table = ('<div class="tw" style="margin:8px 0"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
                     '<thead><tr>' + head + '</tr></thead><tbody>' + body + '</tbody></table></div>')
    cards = []
    for r in rows:
        done = r['status'] == 'finished' and r['score_a'] is not None
        hw = done and r['score_a'] > r['score_b']
        aw = done and r['score_b'] > r['score_a']
        cards.append('<div class="mc%s" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
                     '<div class="vs"><span class="tb%s"><a class="tl" href="t-tm-%05d.html">%s</a>%s%s</span><span class="vsm">–</span>'
                     '<span class="tb%s"><a class="tl" href="t-tm-%05d.html">%s</a>%s%s</span></div><small>%s%s</small></div>'
                     % (' done' if done else '', r['id'], r['id'], E(name), date_ar(r['match_date']),
                        ' win' if hw else '', r['aid'], E(r['a']), '<b class="sv">%d</b>' % r['score_a'] if done else '',
                        '<i class="wchk">✓</i>' if hw else '',
                        ' win' if aw else '', r['bid'], E(r['b']), '<b class="sv">%d</b>' % r['score_b'] if done else '',
                        '<i class="wchk">✓</i>' if aw else '',
                        ('<span class="fin">انتهت</span>' if done else ''),
                        ' | '.join(x for x in (time_ar(r['match_time']), r['venue']) if x) and
                        (' | ' + ' | '.join(x for x in (time_ar(r['match_time']), r['venue']) if x))))
    block = ('<details class="pv-stg" id="st%d" open><summary><span>%s</span><small style="color:#2e7d32">%s · %d فرق · %d مباراة</small></summary>'
             '<div class="pv-ms">%s%s</div></details>' % (stage, E(name), state, len(teams), len(rows), table, ''.join(cards)))
    m = re.search(r'<details class="pv-stg" id="st%d".*?</details>(?=<details class="pv-stg"|</div>|<script|$)' % stage, h, re.S)
    if not m:
        print('stage block %d not found in %s' % (stage, page))
        return 1
    h = h[:m.start()] + block + h[m.end():]
    open(path, 'w', encoding='utf-8').write(h)
    print('stage_block_rebuild: st-%d rebuilt on %s (%d matches, %d teams, %s)' % (stage, page, len(rows), len(teams), state or 'no state'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
