# -*- coding: utf-8 -*-
"""Rebuild the homepage "matches" panes (today / yesterday / tomorrow) from the central DB,
ordered by the one importance rule in match_rank.py. Keeps the existing wrapper and tabs.

Usage: home_matches.py ROOT [YYYY-MM-DD]
"""
import datetime, html, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TZ = datetime.timezone(datetime.timedelta(hours=2))
TODAY = (datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2
         else datetime.datetime.now(TZ).date())
CAP = 12
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match_rank import rank

E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
      7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
db = sqlite3.connect('/tmp/central/multi_v3.db')


def day_matches(day):
    rows = db.execute("""
        select m.match_time, m.status, m.score_a, m.score_b, m.team_a_id, m.team_b_id,
               ta.name_ar, tb.name_ar, v.name_ar, t.name_ar, ag.code, ag.max_age, sg.name_ar, m.id, sg.id
        from matches m
        join tournaments t on t.id = m.tournament_id
        join age_groups ag on ag.id = t.age_group_id
        left join stages sg on sg.id = m.stage_id
        left join teams ta on ta.id = m.team_a_id
        left join teams tb on tb.id = m.team_b_id
        left join venues v on v.id = m.venue_id
        where m.match_date = ? and m.status != 'cancelled'
          and ta.name_ar is not null and tb.name_ar is not null
    """, (day.isoformat(),)).fetchall()
    def catg(code):
        code = code or ''
        if code == 'men-senior': return 'رجال'
        if code == 'women-senior': return 'سيدات'
        if code.startswith('u20'): return 'شباب' if code.endswith('boys') else 'شابات'
        return 'ناشئين' if code.endswith('boys') else 'ناشئات'
    out = []
    for (tm, st, sa, sb, ia, ib, na, nb, vn, tn, code, agmax, sgn, mid, sid) in rows:
        key = rank(catg(code), tn or '', sgn or '', agmax or '', day.isoformat(), tm or '')
        out.append((key, tm, st, sa, sb, na, nb, vn, tn, mid, sid))
    out.sort(key=lambda x: x[0])
    return out


def card(item, show_date=None):
    _k, tm, st, sa, sb, na, nb, vn, tn, mid, sid = item
    if st == 'finished' and sa is not None and sb is not None:
        mid_txt = '%s - %s' % (sa, sb)
    elif st == 'postponed':
        mid_txt = 'مؤجلة'
    else:
        mid_txt = tm or ''
    lg = E(tn or '')
    if show_date:
        lg = '%s · %s' % (lg, show_date)
    meta = E(vn) if vn else ''
    # Owner (28 Dec 2026): tapping anywhere on the card must open the match page; the
    # competition name stays its own link to the stage page. An overlay anchor does both —
    # a link cannot wrap another link, so the competition link sits above the overlay.
    stage_href = ''
    if sid and os.path.exists(os.path.join(ROOT, 'p', 'st-%d.html' % sid)):
        stage_href = 'p/st-%d.html' % sid
    if stage_href:
        lg_html = ('<a class="v2-lg" href="%s" style="position:relative;z-index:2;'
                   'color:#E8590C;font-weight:700;text-decoration:underline">%s</a>'
                   % (stage_href, E(tn or '')))
        if show_date:
            lg_html = '%s · %s' % (lg_html, show_date)
    else:
        lg_html = lg
    match_href = 'p/m-%d.html' % mid
    return ('<div class="v2-match" style="position:relative">'
            '<a class="v2-ml" href="%s" aria-label="%s × %s" '
            'style="position:absolute;top:0;right:0;bottom:0;left:0;z-index:1;border-radius:12px"></a>'
            '<div class="lg">%s</div><div class="row">'
            '<div class="tm">%s</div><div class="sc" style="font-size:15px;color:#E8590C">%s</div>'
            '<div class="tm" style="text-align:left">%s</div></div>%s</div>'
            % (match_href, E(na), E(nb), lg_html, E(na), E(mid_txt), E(nb),
               ('<div class="meta">%s</div>' % meta) if meta else ''))


def pane(today, offset):
    day = today + datetime.timedelta(days=offset)
    items = day_matches(day)[:CAP]
    label = '%s %d %s' % (WD[day.weekday()], day.day, MO[day.month])
    if not items and offset == 0:
        # nothing today: fill from the next days, most important first
        pool = []
        for k in range(1, 8):
            nd = today + datetime.timedelta(days=k)
            for it in day_matches(nd):
                pool.append((it, '%s %d %s' % (WD[nd.weekday()], nd.day, MO[nd.month])))
            if len(pool) >= CAP:
                break
        pool.sort(key=lambda x: x[0][0])
        return ''.join(card(it, lbl) for it, lbl in pool[:CAP])
    if not items:
        return '<p class="v2-empty" style="margin:8px 0;color:#6b7280">مفيش ماتشات</p>'
    return ''.join(card(it, label) for it in items)


def _block_bounds(s):
    """Return (start, end) of the <div class="v2-matches"> element using a depth walk."""
    from html.parser import HTMLParser
    i = s.find('<div class="v2-matches">')
    if i < 0:
        return None

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.depth = 0
            self.end = None
            self.seen = False

        def handle_starttag(self, tag, attrs):
            if tag != 'div':
                return
            d = dict(attrs)
            if not self.seen:
                if d.get('class') == 'v2-matches':
                    self.seen = True
                    self.depth = 1
                return
            self.depth += 1

        def handle_endtag(self, tag):
            if tag != 'div' or not self.seen or self.end is not None:
                return
            self.depth -= 1
            if self.depth == 0:
                self.end = self.getpos()

    # feed from the block start; convert (line, col) back to an absolute index
    prefix = s[:i]
    line0 = prefix.count('\n')
    col0 = i - (prefix.rfind('\n') + 1)
    parser = P()
    parser.feed(s[i:])
    if not parser.end:
        return None
    ln, col = parser.end
    # absolute index of the end tag's '<'
    lines = s.split('\n')
    abs_idx = sum(len(x) + 1 for x in lines[:ln]) + col
    end = s.find('>', abs_idx)
    return i, end + 1 if end > 0 else None


def rebuild(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div class="v2-matches">')
    if i < 0:
        return False
    end = s.find('<!--/STB-->', i)
    if end < 0:
        return False
    block = ['<div class="v2-matches">',
             '<div class="v2-sec"><h2>مباريات اليوم</h2><a href="p/matches.html">كل المباريات</a></div>',
             '<div class="v2-tabs" role="tablist">'
             '<button class="v2-tab" role="tab" aria-selected="false" data-tab="yesterday">أمس</button>'
             '<button class="v2-tab" role="tab" aria-selected="true" data-tab="today">اليوم</button>'
             '<button class="v2-tab" role="tab" aria-selected="false" data-tab="tomorrow">غدًا</button></div>']
    for offset, name in ((0, 'today'), (-1, 'yesterday'), (1, 'tomorrow')):
        hidden = '' if offset == 0 else ' hidden'
        block.append('<div class="v2-pane" data-pane="%s"%s>%s</div>' % (name, hidden, pane(TODAY, offset)))
    block.append('</div>')
    s = s[:i] + ''.join(block) + s[end:]
    open(path, 'w', encoding='utf-8').write(s)
    return True


if __name__ == '__main__':
    for rel in ('index.html',):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            print(rel, 'rebuilt' if rebuild(p) else 'no st-home block')
