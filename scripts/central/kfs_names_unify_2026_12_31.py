# -*- coding: utf-8 -*-
"""One club name per club, Kafr El-Sheikh tables included (owner via Main, 31 Dec 2026).

The KFS region pages printed the federation sheet's short names («تنمية شبابية دسوق», «م.ش الشمارقة»,
«نادي دسوق أ») while the same clubs are named in full elsewhere. This normalises the published table
names, the club record and the senior team label, and rewrites the team-link text on the built pages
(«دسوق» → «نادي دسوق»). Numbers, order and every other word stay as published.

Idempotent. Usage: kfs_names_unify_2026_12_31.py [ROOT] [--apply]
"""
import glob, io, os, re, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
KFS_T = (66, 67, 68, 69, 70, 71, 118)
FIX = [('تنمية شبابية دسوق', 'مركز التنمية الشبابية بدسوق'),
       ('م.ش الشمارقة', 'مركز شباب الشمارقة'),
       ('م ش الشمارقة', 'مركز شباب الشمارقة'),
       ('نادي دسوق أ', 'نادي دسوق (أ)'),
       ('نادي دسوق ب', 'نادي دسوق (ب)'),
       ('نادي كفرالشيخ', 'نادي كفر الشيخ')]
c = sqlite3.connect(DB)
n = 0
for old, new in FIX:
    rows = c.execute("select id from imported_standings where tournament_id in (%s) and team_name=?" %
                     ','.join('?' * len(KFS_T)), KFS_T + (old,)).fetchall()
    if rows:
        n += len(rows)
        print('table rows %s -> %s : %d' % (old, new, len(rows)))
        if APPLY:
            c.execute("update imported_standings set team_name=? where tournament_id in (%s) and team_name=?" %
                      ','.join('?' * len(KFS_T)), (new,) + KFS_T + (old,))
# club 253 «تنمية شبابية دسوق» -> full name (slug follows so the importer stays idempotent)
cl = c.execute("select id from clubs where id=253 and name_ar='تنمية شبابية دسوق'").fetchone()
if cl:
    print('club 253 -> مركز التنمية الشبابية بدسوق')
    if APPLY:
        c.execute("update clubs set name_ar='مركز التنمية الشبابية بدسوق', slug='r10:مركز التنمية الشبابية بدسوق' where id=253")
# senior team «دسوق» -> «نادي دسوق»
tm = c.execute("select id from teams where id=298 and name_ar='دسوق'").fetchone()
if tm:
    print('team 298 دسوق -> نادي دسوق')
    if APPLY:
        c.execute("update teams set name_ar='نادي دسوق' where id=298")
if APPLY:
    c.commit()
# the link table that names team 298 in results/standings blocks
if APPLY:
    c.execute("update team_page_link set name='نادي دسوق' where team_id=298 and lang='ar' and name='دسوق'")
    c.commit()
# page text: every link that shows team 298 as «دسوق»
SLUGS = ('t-team-298.html', 't-desouk.html', 't-sr-first-men-desouk.html')
pages = 0
for f in glob.glob(ROOT + '/p/*.html') + glob.glob(ROOT + '/en/p/*.html'):
    s = io.open(f, encoding='utf8').read(); o = s
    for sl in SLUGS:
        s = s.replace('href="%s">دسوق<' % sl, 'href="%s">نادي دسوق<' % sl)
    if s != o:
        pages += 1
        if APPLY:
            io.open(f, 'w', encoding='utf8').write(s)
print('pages with the old team link text:', pages)
# any leftover cell/heading that still prints the bare team name
extra = 0
for f in glob.glob(ROOT + '/p/*.html') + glob.glob(ROOT + '/en/p/*.html'):
    s = io.open(f, encoding='utf8').read(); o = s
    s = s.replace('>دسوق<', '>نادي دسوق<').replace('title="دسوق"', 'title="نادي دسوق"')
    s = s.replace('>دسوق — Desouk<', '>نادي دسوق — Desouk<').replace('<title>دسوق |', '<title>نادي دسوق |')
    if s != o:
        extra += 1
        if APPLY:
            io.open(f, 'w', encoding='utf8').write(s)
print('pages with the bare name:', extra)
# the team pages' own titles/headings
for rel in ('p/t-team-298.html', 'p/t-desouk.html', 'p/t-sr-first-men-desouk.html'):
    f = os.path.join(ROOT, rel)
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding='utf8').read(); o = s
    s = s.replace('<title>دسوق ', '<title>نادي دسوق ')
    s = s.replace(">دسوق</h1>", ">نادي دسوق</h1>")
    s = s.replace('"name":"دسوق"', '"name":"نادي دسوق"').replace('"name": "دسوق"', '"name": "نادي دسوق"')
    s = s.replace('content="دسوق في', 'content="نادي دسوق في')
    if s != o and APPLY:
        io.open(f, 'w', encoding='utf8').write(s); print('team page retitled', rel)
print('applied' if APPLY else 'dry run')
