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
               ta.name_ar, tb.name_ar, v.name_ar, t.name_ar, ag.code, ag.max_age, sg.name_ar, m.id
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
    for (tm, st, sa, sb, ia, ib, na, nb, vn, tn, code, agmax, sgn, mid) in rows:
        key = rank(catg(code), tn or '', sgn or '', agmax or '', day.isoformat(), tm or '')
        out.append((key, tm, st, sa, sb, na, nb, vn, tn, mid))
    out.sort(key=lambda x: x[0])
    return out


def card(item, show_date=None):
    _k, tm, st, sa, sb, na, nb, vn, tn, mid = item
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
    return ('<div class="v2-match"><div class="lg">%s</div><div class="row">'
            '<div class="tm">%s</div><div class="sc" style="font-size:15px;color:#E8590C">%s</div>'
            '<div class="tm" style="text-align:left">%s</div></div>%s</div>'
            % (lg, E(na), E(mid_txt), E(nb),
               ('<div class="meta">%s</div>' % meta) if meta else ''))


def pane(today, offset):
    day = today + datetime.timedelta(days=offset)
    items = day_matches(day)[:CAP]
    label = None
    if offset != 0:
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
    return ''.join(card(it, label) for it in items)


def rebuild(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div class="v2-matches">')
    if i < 0:
        return False
    depth = 0
    pos = i
    while True:
        o = s.find('<div', pos)
        c = s.find('</div>', pos)
        if c < 0:
            return False
        if 0 <= o < c:
            depth += 1
            pos = o + 4
        else:
            depth -= 1
            pos = c + 6
            if depth == 0:
                break
    block = ['<div class="v2-matches">',
             '<div class="v2-sec"><h2>مباريات اليوم</h2><a href="p/matches.html">كل المباريات</a></div>',
             '<div class="v2-tabs" role="tablist">'
             '<button class="v2-tab" role="tab" aria-selected="true" data-tab="today">اليوم</button>'
             '<button class="v2-tab" role="tab" aria-selected="false" data-tab="yesterday">أمس</button>'
             '<button class="v2-tab" role="tab" aria-selected="false" data-tab="tomorrow">غدًا</button></div>']
    for offset, name in ((0, 'today'), (-1, 'yesterday'), (1, 'tomorrow')):
        hidden = '' if offset == 0 else ' hidden'
        block.append('<div class="v2-pane" data-pane="%s"%s>%s</div>' % (name, hidden, pane(TODAY, offset)))
    block.append('</div>')
    s = s[:i] + ''.join(block) + s[pos:]
    open(path, 'w', encoding='utf-8').write(s)
    return True


if __name__ == '__main__':
    for rel in ('index.html',):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            print(rel, 'rebuilt' if rebuild(p) else 'no st-home block')
