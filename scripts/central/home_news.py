# -*- coding: utf-8 -*-
"""Rebuild the homepage "آخر الأخبار" block: newest first, at most two items per competition,
plus yesterday's and today's finished results as short items. Usage: home_news.py ROOT [YYYY-MM-DD]"""
import datetime, html, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TZ = datetime.timezone(datetime.timedelta(hours=2))
TODAY = (datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2
         else datetime.datetime.now(TZ).date())
CAP_TOTAL = 10
CAP_PER_COMP = 2
E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
      7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
db = sqlite3.connect('/tmp/central/multi_v3.db')


def ar_date(iso):
    try:
        d = datetime.date.fromisoformat(iso)
    except Exception:
        return ''
    return '%s %d %s %d' % (WD[d.weekday()], d.day, MO[d.month], d.year)


def news_items():
    rows = db.execute("""select slug, title_ar, summary_ar, label, published_on, keywords
                         from news where status='published' and published_on is not null
                         order by published_on desc, slug desc""").fetchall()
    out = []
    for slug, title, summary, label, pub, kw in rows:
        comp = (label or '').strip()
        out.append({'date': pub, 'comp': comp, 'title': title or '', 'summary': summary or '',
                    'href': 'p/%s.html' % slug, 'key': slug})
    return out


def result_items():
    days = [(TODAY, 'النهاردة'), (TODAY - datetime.timedelta(days=1), 'أمس')]
    out = []
    for day, tag in days:
        rows = db.execute("""select m.id, m.score_a, m.score_b, ta.name_ar, tb.name_ar, t.name_ar
                             from matches m join tournaments t on t.id=m.tournament_id
                             join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                             where m.match_date=? and m.status='finished'
                               and m.score_a is not null and m.score_b is not null
                             order by m.match_time, m.id""", (day.isoformat(),)).fetchall()
        for mid, sa, sb, a, b, tn in rows:
            out.append({'date': day.isoformat(), 'comp': tn or '',
                        'title': '%s %d – %d %s' % (a, sa, sb, b),
                        'summary': '', 'href': 'p/m-%d.html' % mid, 'key': 'm-%d' % mid})
    return out


def card(it):
    small = '%s | %s' % (it['comp'], ar_date(it['date'])) if it['comp'] else ar_date(it['date'])
    body = '<div class="nw"><small>%s</small><h3><a href="%s">%s</a></h3>%s</div>' % (
        E(small), it['href'], E(it['title']),
        ('<p>%s</p>' % E(it['summary'])) if it['summary'] else '')
    return '<!--CHN-->%s<!--/CHN-->' % body


SENIOR = ('السوبر', 'الممتاز', 'المرتبط', 'الكأس')


def build():
    res = result_items()
    res.sort(key=lambda x: (0 if any(w in (x['comp'] or '') for w in SENIOR) else 1, x['comp']))
    items = res[:5] + news_items()
    items.sort(key=lambda x: (x['date'], 0 if x['key'].startswith('m-') else 1), reverse=True)
    picked, per, seen = [], {}, set()
    for it in items:
        if it['key'] in seen:
            continue
        c = it['comp'] or '-'
        if per.get(c, 0) >= CAP_PER_COMP:
            continue
        per[c] = per.get(c, 0) + 1
        seen.add(it['key'])
        picked.append(it)
        if len(picked) >= CAP_TOTAL:
            break
    return ''.join(card(x) for x in picked)


def rebuild(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div class="news">')
    if i < 0:
        return False
    depth, pos = 0, i
    while True:
        o = s.find('<div', pos)
        c = s.find('</div>', pos)
        if c < 0:
            return False
        if 0 <= o < c:
            depth += 1; pos = o + 4
        else:
            depth -= 1; pos = c + 6
            if depth == 0:
                break
    s = s[:i] + '<div class="news">' + build() + s[pos:]
    open(path, 'w', encoding='utf-8').write(s)
    return True


if __name__ == '__main__':
    print('index.html', 'rebuilt' if rebuild(os.path.join(ROOT, 'index.html')) else 'no news block')
