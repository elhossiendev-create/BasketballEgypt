# -*- coding: utf-8 -*-
"""A stage created after the competition page was generated got a block but no link to its own
page (or to its group pages), so the new round-robin was reachable only from a match card.
This adds, idempotently, for the Cairo U20 competitions:
  - the stage line in «نظام البطولة» (st-<id>.html + its match count),
  - a small nav line inside the stage block: صفحة المرحلة · group pages.
Usage: stage_links_inject_2026_12_30.py [ROOT]
"""
import io, re, sqlite3, sys

def _mpl(n):
    return 'مباريات' if 3 <= n <= 10 else 'مباراة'


ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
JOBS = [  # page, stage, [(group id, label)], anchor stage id already in the list
    ('p/c-cairo-u20-girls.html', 343, [(319, 'المراكز 1-4'), (320, 'المراكز 5-8')], 90),
    ('p/c-u20-girls.html', 343, [(319, 'المراكز 1-4'), (320, 'المراكز 5-8')], 90),
    ('p/c-cairo-u20-boys.html', 342, [(318, 'المراكز 1-4')], 259),
    ('p/c-u20-boys.html', 342, [(318, 'المراكز 1-4')], 259),
]
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
names = {r['id']: (r['n'], r['name_ar']) for r in c.execute(
    "select s.id, s.name_ar, (select count(*) from matches m where m.stage_id=s.id) n from stages s where id in (343,342)")}
changed = []
for rel, sid, groups, prev in JOBS:
    p = ROOT + '/' + rel
    try:
        s = io.open(p, encoding='utf8').read()
    except FileNotFoundError:
        continue
    o = s
    n, nm = names.get(sid, (0, ''))
    if 'href="st-%d.html"' % sid not in s:
        li = '<li><a class="tl" href="st-%d.html">%s</a> — %d %s</li>' % (sid, nm, n, _mpl(n))
        m = re.search(r'(<li><a class="tl" href="st-%d\.html">[^<]*</a>[^<]*</li>)' % prev, s)
        if m:
            s = s[:m.end()] + li + s[m.end():]
    # عدد المباريات في قائمة «نظام البطولة» لازم يتبع الداتابيز (كان بيفضل على رقم قديم)
    s = re.sub(r'(href="st-%d\.html">[^<]*</a>)\s*—\s*\d+\s*(مباراة|مباريات)' % sid,
               lambda m: m.group(1) + ' — %d %s' % (n, _mpl(n)), s, count=1)
    if 'id="st%d"' % sid in s and 'class="stnav"' not in s.split('id="st%d"' % sid)[1][:1200]:
        links = ' · '.join('<a class="tl" href="g-%d.html">%s</a>' % (g, lab) for g, lab in groups)
        nav = ('<p class="stnav" style="margin:6px 0 2px;font-size:14px">'
               '<a class="tl" href="st-%d.html">صفحة المرحلة</a> · %s</p>') % (sid, links)
        s = re.sub(r'(<details class="grp stg" id="st%d"[^>]*><summary>.*?</summary>)' % sid,
                   lambda m: m.group(1) + nav, s, count=1, flags=re.S)
    if s != o:
        io.open(p, 'w', encoding='utf8').write(s)
        changed.append(rel)
print('changed', changed)
