# -*- coding: utf-8 -*-
"""Rebuild a day page p/day-YYYY-MM-DD.html from the database (the match cards and the count).

Everything else on the page (shell, title, prev/next links) is left as it is.
Usage: day_pages.py ROOT 2026-12-14 [2026-12-15 ...] [--dry]
"""
import html, os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import match_page_extras as M

E = M.E
ROOT = '/tmp/gm'


def artime(t):
    if not t:
        return ''
    hh, mm = map(int, t.split(':')[:2])
    return '%d:%02d %s' % (hh % 12 or 12, mm, 'ص' if hh < 12 else 'م')


def cards_for(db, day):
    rows = db.execute("""select m.id, m.score_a, m.score_b, m.status, m.is_walkover, m.result_missing,
                                m.match_time, m.team_a_id, m.team_b_id, ta.name_ar a, tb.name_ar b,
                                t.name_ar tour, s.name_ar stage, v.name_ar venue, v.id vid
                         from matches m
                         join teams ta on ta.id = m.team_a_id
                         join teams tb on tb.id = m.team_b_id
                         left join tournaments t on t.id = m.tournament_id
                         left join stages s on s.id = m.stage_id
                         left join venues v on v.id = m.venue_id
                         where m.match_date = ? and m.status != 'cancelled'
                         order by coalesce(nullif(m.match_time,''),'99:99'), m.id""", (day,)).fetchall()
    out = []
    for r in rows:
        slug = {}
        head = '%s — %s | %s' % (r['tour'] or '', r['stage'] or '', M.ar_date(day))
        tail = []
        if r['status'] == 'finished' and r['score_a'] is not None:
            vs = ('<span class="tb">%s<b class="sv">%d</b></span><span class="vsm">–</span>'
                  '<span class="tb">%s<b class="sv">%d</b></span>'
                  % (M.tlink(db, r['team_a_id'], r['a'], slug), r['score_a'],
                     M.tlink(db, r['team_b_id'], r['b'], slug), r['score_b']))
            tail.append('<span class="fin">انتهت</span>')
        elif r['status'] == 'finished':
            vs = '%s <span class="vsm">×</span> %s' % (M.tlink(db, r['team_a_id'], r['a'], slug),
                                                       M.tlink(db, r['team_b_id'], r['b'], slug))
            tail.append('')
        else:
            vs = '%s <span class="vsm">×</span> %s' % (M.tlink(db, r['team_a_id'], r['a'], slug),
                                                       M.tlink(db, r['team_b_id'], r['b'], slug))
            tail.append(artime(r['match_time']) if r['match_time'] else '')
        if r['venue']:
            tail.append('📍 %s' % E(r['venue']))
        # قاعدة المالك: أي لينك إما ليه صفحة أو يتشال — ماتش من غير صفحة يظهر كارت بدون لينك
        if os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % r['id'])):
            out.append('<div class="mc%s" data-mu="m-%d.html"><small><a href="m-%d.html">%s</a></small>'
                       '<div class="vs">%s</div><small>%s</small></div>'
                       % (' done' if r['status'] == 'finished' else '', r['id'], r['id'], E(head), vs,
                          ' | '.join(tail)))
        else:
            out.append('<div class="mc%s"><small>%s</small>'
                       '<div class="vs">%s</div><small>%s</small></div>'
                       % (' done' if r['status'] == 'finished' else '', E(head), vs,
                          ' | '.join(tail)))
    return out


def one(db, day, dry):
    p = os.path.join(ROOT, 'p', 'day-%s.html' % day)
    if not os.path.exists(p):
        return 'day-%s: no page' % day
    s = open(p, encoding='utf-8', errors='ignore').read()
    cards = cards_for(db, day)
    i = s.find('<div class="mc')
    j = s.find('اليوم السابق')
    k = s.rfind('<p', 0, j) if j > 0 else s.find('post-bottom')
    if i < 0 or k < 0 or k < i:
        return 'day-%s: no card block found' % day
    s2 = s[:i] + ''.join(cards) + s[k:]
    # every count phrase on the page (visible text, meta, og, twitter) comes from the cards just built,
    # with the Arabic plural the number needs: 1 مباراة / 2 مباراتان / 3-10 مباريات / 11+ مباراة
    n = len(cards)
    if n == 1:
        phrase = 'مباراة واحدة'
    elif n == 2:
        phrase = 'مباراتان'
    elif 3 <= n <= 10:
        phrase = '%d مباريات' % n
    else:
        phrase = '%d مباراة' % n
    s2 = re.sub(r'(?:\d+ مبار(?:اة|يات)|مباراتان|مباراة واحدة)', phrase, s2)
    if s2 == s:
        return 'day-%s: unchanged (%d cards)' % (day, len(cards))
    if not dry:
        open(p, 'w', encoding='utf-8').write(s2)
    return 'day-%s: %d cards%s' % (day, len(cards), ' (dry)' if dry else '')


def main():
    global ROOT
    a = sys.argv[1:]
    if a and not a[0].startswith('-'):
        ROOT = a.pop(0).rstrip('/')
    M.ROOT = ROOT
    db = sqlite3.connect(M.DB)
    db.row_factory = sqlite3.Row
    for day in [x for x in a if not x.startswith('-')]:
        print(one(db, day, '--dry' in a))
    return 0


if __name__ == '__main__':
    sys.exit(main())
