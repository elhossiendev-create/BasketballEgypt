# -*- coding: utf-8 -*-
"""جداول الدورة المجمعة في أول الصفحة (owner 22 Dec 2026).

Owner: on a competition page whose phase was played over two round robins, the first thing after
the page title is the tables — الدورة المجمعة الأولى and الدورة المجمعة الثانية, each with its two
group tables (المراكز ١–٤ / ٥–٨) — and the matches come after them. Before this, the tables sat
inside each stage block, below the fixtures.

Ranking is computed from each stage's own finished matches (win 2, loss 1; difference, then points
for), grouped by the stage's groups, so nothing is copied from a stale table.

Usage: tables_first.py ROOT PAGE STAGE_ID[,STAGE_ID...] [--apply]

Applied so far (owner 22 Dec 2026): p/c-u18-boys.html (252,314), p/c-u18-girls.html (258,315),
p/c-alex-u18-boys.html (223,269), p/c-alex-u20-girls.html (95,243).

Deliberately NOT applied — Main's call 22 Dec, leave as they are and do not raise them again:
  * p/c-alex-u20-boys.html (235,273): neither stage has group-linked results, so there is nothing
    to compute a table from. Do it only if results with group ids appear later.
  * p/c-cairo-u14-boys.html and p/c-u14-boys.html (5,268): «قبل نهائي السوبر» (27 matches) +
    «النهائيات» (12) is not two equal round robins, and the same two stages sit on two pages.
  * p/c-cairo-u20-boys.html and p/c-u20-boys.html (84,259): 4 of the second stage's pairings are new,
    so it is not a full second round robin.
"""
import io, os, re, sqlite3, sys
from collections import defaultdict

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
APPLY = '--apply' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT, PAGE = args[0].rstrip('/'), args[1]
STAGES = [int(x) for x in args[2].split(',')]
MARK_S, MARK_E = '<!--TABLES-FIRST-->', '<!--/TABLES-FIRST-->'
TD = 'padding:7px 6px;border-bottom:1px solid #eee;text-align:center'
TH = ('padding:7px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;'
      'background:#FFF4E8')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
names = {r['id']: (r['name_ar'], r['slug']) for r in c.execute('SELECT id,name_ar,slug FROM teams')}


def table(rows, start=1):
    out = ['<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 14px">'
           '<thead><tr>' + ''.join('<th style="%s">%s</th>' % (TH, h)
                                   for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'))
           + '</tr></thead><tbody>']
    for i, (tid, d) in enumerate(rows, start):
        nm, slug = names.get(tid, ('—', None))
        link = ('<a class="tl" href="t-%s.html">%s</a>' % (slug, nm)) if slug else nm
        out.append('<tr><td style="%s">%d</td><td style="%s;text-align:right">%s</td>'
                   '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td>'
                   '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%+d</td>'
                   '<td style="%s"><b>%d</b></td></tr>'
                   % (TD, i, TD, link, TD, d['p'], TD, d['w'], TD, d['l'], TD, d['pf'], TD, d['pa'],
                      TD, d['pf'] - d['pa'], TD, d['pts']))
    out.append('</tbody></table>')
    return ''.join(out)


def stage_block(sid):
    st = c.execute('SELECT name_ar FROM stages WHERE id=?', (sid,)).fetchone()
    groups = c.execute('SELECT id,name_ar,ordinal FROM groups WHERE stage_id=? ORDER BY ordinal', (sid,)).fetchall()
    if not groups:
        return ''
    parts = []
    head = ('<h2 style="font-size:20px;color:#1B2A41;margin:18px 0 6px;border-bottom:3px solid #E8590C;'
            'padding-bottom:4px">%s</h2>' % st['name_ar'])
    for g in groups:
        teams = [r['team_id'] for r in c.execute('SELECT team_id FROM group_teams WHERE group_id=?', (g['id'],))]
        S = defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
        for r in c.execute('SELECT team_a_id a,team_b_id b,score_a sa,score_b sb,status FROM matches WHERE stage_id=? AND group_id=?',
                           (sid, g['id'])):
            if r['status'] != 'finished' or r['sa'] is None:
                continue
            a, b, sa, sb = r['a'], r['b'], r['sa'], r['sb']
            for t in (a, b):
                S[t]['p'] += 1
            S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
            if sa > sb:
                S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += 1
            else:
                S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += 1
        order = sorted(S.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
        if not order:
            continue
        parts.append('<h3 style="font-size:16px;color:#1B2A41;margin:12px 0 4px">%s</h3>' % g['name_ar'])
        parts.append(table(order))
    if len(parts) == 0:
        return ''            # no results yet: no heading and no table, the fixtures speak for it
    return head + ''.join(parts)


p = os.path.join(ROOT, PAGE)
s = io.open(p, encoding='utf8').read()
# the page's own title (its <h1> is hidden by the site shell, so the block carries it visibly)
h1m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
title = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h1m.group(1))).strip() if h1m else ''
title_html = ('<div style="font-size:23px;font-weight:800;color:#1B2A41;line-height:1.5;margin:4px 0 12px">%s</div>'
              % title) if title else ''
block = MARK_S + title_html + ''.join(stage_block(x) for x in STAGES) + MARK_E
# drop a previous copy of the block
s = re.sub(re.escape(MARK_S) + r'.*?' + re.escape(MARK_E), '', s, flags=re.S)
# remove the tables that still sit inside each stage block (they now live at the top)
for sid in STAGES:
    m = re.search(r'<details class="grp stg" id="st%d"' % sid, s)
    if not m:
        continue
    start = m.start()
    nxt = re.search(r'<details class="grp stg" id="st', s[start + 10:])
    end = start + 10 + nxt.start() if nxt else len(s)
    seg = s[start:end]
    seg2 = re.sub(r'<h3[^>]*>المراكز [^<]*</h3>\s*<table.*?</table>', '', seg, flags=re.S)
    s = s[:start] + seg2 + s[end:]
h1 = re.search(r'</h1>', s)
if not h1:
    raise SystemExit('no h1 in ' + PAGE)
s = s[:h1.end()] + block + s[h1.end():]
if APPLY:
    io.open(p, 'w', encoding='utf8').write(s)
print('%s: stages %s -> %d chars of tables %s' % (PAGE, STAGES, len(block), '' if APPLY else '(dry)'))
