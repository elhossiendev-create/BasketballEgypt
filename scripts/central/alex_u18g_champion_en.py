# -*- coding: utf-8 -*-
"""Alexandria U18 girls: champion banner on the Arabic page + a proper English twin.

Owner's decision via Main, 21 Dec 2026: the competition is finished (the final round of four
teams, 5-7 December, ended with Smouha 3-0), so the page carries a champion banner in Arabic and
English. The tournament had no English page at all; this builds /en/p/c-alex-u18-girls.html from
the database — every stage's table computed from its finished matches — and pairs it with the
Arabic page through hreflang.

Nothing is invented: tables come from stored results, team names use the site's Latin forms
(names_en, falling back to the stored name), and a stage with no finished match is skipped.

Idempotent: the Arabic banner sits between <!--ALX18CH--> markers and the English page is rebuilt.

Usage: alex_u18g_champion_en.py [ROOT]
"""
import html
import io
import os
import re
import sqlite3
import sys
from collections import defaultdict

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
TID = 12
E = lambda s: html.escape(str(s), quote=True)

STAGE_EN = {
    'الدور التمهيدي الأول': 'First preliminary round',
    'الدور التمهيدي الثاني': 'Second preliminary round',
    'الدور قبل النهائي - الجولة الأولى': 'Semi-final stage — first round',
    'الدور قبل النهائي - الجولة الثانية': 'Semi-final stage — second round',
    'تحديد المراكز من 13 إلى 16': 'Places 13-16',
    'تحديد المراكز من 17 إلى 19': 'Places 17-19',
    'تحديد المراكز من 9 إلى 12': 'Places 9-12',
    'المباريات القادمة': 'Further fixtures',
    'الدور النهائي': 'Final round',
}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
en_names = {r['name_ar']: r['name_en'] for r in db.execute("select name_ar, name_en from names_en where kind='team'")}


def en(n):
    return en_names.get((n or '').strip(), (n or '').strip())


def table_of(matches):
    """W/L/pts/diff from finished matches, ordered the way the site orders a table."""
    st = defaultdict(lambda: [0, 0, 0, 0])  # w, l, pts, diff
    for a, sa, sb, b in matches:
        if sa is None or sb is None:
            continue
        st[a][3] += sa - sb
        st[b][3] += sb - sa
        if sa > sb:
            st[a][0] += 1
            st[b][1] += 1
        else:
            st[b][0] += 1
            st[a][1] += 1
    for v in st.values():
        v[2] = v[0] * 2 + v[1]
    return sorted(st.items(), key=lambda x: (-x[1][2], -x[1][3]))


# ---- the final round: four teams, six matches, no group row ------------------------------
fin_rows = db.execute("""select ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb
                         from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                         where m.stage_id=236 and m.status='finished'""").fetchall()
fin = table_of([(r['a'], r['sa'], r['sb'], r['b']) for r in fin_rows])
if not fin:
    sys.exit('final round has no finished matches — nothing written')
champ = fin[0][0]
runner = fin[1][0] if len(fin) > 1 else ''
champ_w = fin[0][1][0]
champ_l = fin[0][1][1]
complete = len([r for r in fin_rows if r['sa'] is not None]) == 6

def ar_num(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


AR_BANNER = (
    '<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
    'font-size:16px;text-align:center;margin:12px 0">🏆 البطل: %s — %s فوز من %s مباريات في الدور النهائي</p>'
    '<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">الدور النهائي (أربعة فرق، ٥–٧ ديسمبر ٢٠٢٦) '
    'اكتمل بنتيجة %s مباريات من ٦، والبطل محسوم من غير تعادل.</p>'
    % (E(champ), ar_num(champ_w), ar_num(champ_w + champ_l), ar_num(len([r for r in fin_rows if r['sa'] is not None])))
) if complete else ''

ar_page = os.path.join(ROOT, 'p', 'c-alex-u18-girls.html')
s = io.open(ar_page, encoding='utf8').read()
s = re.sub(r'<!--ALX18CH-->.*?<!--/ALX18CH-->', '', s, flags=re.S)
if AR_BANNER:
    m = re.search(r'<h3[^>]*>\s*الدور التمهيدي الأول', s)
    if not m:
        m = re.search(r'<h2|<h3', s)
    s = s[:m.start()] + '<!--ALX18CH-->' + AR_BANNER + '<!--/ALX18CH-->' + s[m.start():]
    io.open(ar_page, 'w', encoding='utf8').write(s)
    print('Arabic page: champion banner (%s)' % champ)

# ---- the English twin ------------------------------------------------------------------
body = []
body.append('<div class="wb-h"><h1>Alexandria U18 girls 2026/2027: results and standings</h1>'
            '<div class="sub2">Alexandria region · 2026/2027 season</div>'
            '<div class="sub">Preliminary rounds, the placement stages and the final round of four teams</div></div>')
body.append('<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
            'font-size:16px;text-align:center;margin:12px 0">🏆 Champion: %s · Runner-up: %s</p>'
            % (E(en(champ)), E(en(runner))))
body.append('<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">The final round (four teams, 5-7 December 2026) '
            'is complete: %d of 6 matches played, and the title is settled without a tie.</p>'
            % len([r for r in fin_rows if r['sa'] is not None]))
body.append('<p><a href="../../p/c-alex-u18-girls.html" hreflang="ar" lang="ar">العربية</a></p>')


def render(title, rows):
    out = ['<h2>%s</h2>' % E(title),
           '<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:center">'
           '<thead><tr>' + ''.join('<th style="background:#fff2e5;padding:7px">%s</th>' % h
                                   for h in ('#', 'Team', 'P', 'W', 'L', 'Diff', 'Pts')) + '</tr></thead><tbody>']
    for i, (name, v) in enumerate(rows, 1):
        d = ('+%d' % v[3]) if v[3] > 0 else str(v[3])
        cells = [i, E(en(name)), v[0] + v[1], v[0], v[1], d, '<b>%d</b>' % v[2]]
        out.append('<tr>' + ''.join('<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>' % c for c in cells) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


stages = db.execute("select id, name_ar from stages where tournament_id=? order by ordinal, id", (TID,)).fetchall()
for st in stages:
    groups = db.execute("select id, name_ar from groups where stage_id=? order by ordinal, id", (st['id'],)).fetchall()
    label = STAGE_EN.get(st['name_ar'].strip(), st['name_ar'])
    if groups:
        for gi, g in enumerate(groups, 1):
            rows = db.execute("""select ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb
                                 from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                                 where m.group_id=? and m.status='finished'""", (g['id'],)).fetchall()
            t = table_of([(r['a'], r['sa'], r['sb'], r['b']) for r in rows])
            if t:
                body.append(render('%s — Group %d' % (label, gi) if len(groups) > 1 else label, t))
    else:
        rows = db.execute("""select ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb
                             from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                             where m.stage_id=? and m.status='finished'""", (st['id'],)).fetchall()
        t = table_of([(r['a'], r['sa'], r['sb'], r['b']) for r in rows])
        if t:
            body.append(render(label, t))

shell_src = io.open(os.path.join(ROOT, 'en/p/c-premier-b-women.html'), encoding='utf8').read()
i = shell_src.find('<div class="wb-h">')
if i < 0:
    i = shell_src.find('<h1')
    i = shell_src.rfind('<', 0, i)
shell = shell_src[:i]
TITLE = 'Alexandria U18 girls 2026/2027: results and standings'
DESC = ('Alexandria U18 girls 2026/2027: every stage table and the final round, where Smouha won the '
        'title with three wins out of three.')
shell = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(TITLE), shell, flags=re.S)
shell = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % E(DESC), shell, count=1)
shell = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>\s*', '', shell)
shell = re.sub(r'<link[^>]*rel=["\']alternate["\'][^>]*>\s*', '', shell)
shell = re.sub(r'<meta[^>]*(?:property|name)=["\'](?:og|twitter):[a-z:_]+["\'][^>]*>\s*', '', shell)
url = SITE + '/en/p/c-alex-u18-girls.html'
IMG = SITE + '/img/og-default-en.jpg'
shell = shell.replace('</head>', (
    '<link rel="canonical" href="%s">\n'
    '<link rel="alternate" hreflang="ar" href="%s/p/c-alex-u18-girls.html">\n'
    '<link rel="alternate" hreflang="en" href="%s">\n'
    '<link rel="alternate" hreflang="x-default" href="%s/p/c-alex-u18-girls.html">\n'
    '<meta property="og:title" content="%s">\n'
    '<meta property="og:description" content="%s">\n'
    '<meta property="og:type" content="website">\n'
    '<meta property="og:url" content="%s">\n'
    '<meta property="og:locale" content="en_US">\n'
    '<meta property="og:site_name" content="Egy Basketball">\n'
    '<meta property="og:image" content="%s">\n'
    '<meta property="og:image:width" content="1200">\n'
    '<meta property="og:image:height" content="630">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
    '<meta name="twitter:title" content="%s">\n'
    '<meta name="twitter:description" content="%s">\n'
    '<meta name="twitter:image" content="%s">\n'
    '</head>') % (url, SITE, url, SITE, E(TITLE), E(DESC), url, IMG, E(TITLE), E(DESC), IMG))
out = shell + ''.join(body) + '</body></html>'
io.open(os.path.join(ROOT, 'en/p/c-alex-u18-girls.html'), 'w', encoding='utf8').write(out)
print('wrote en/p/c-alex-u18-girls.html (%d chars)' % len(out))

# pair the Arabic page with the English one
h = io.open(ar_page, encoding='utf8').read()
if 'hreflang="en"' not in h:
    h = h.replace('<link rel="alternate" hreflang="x-default"',
                  '<link rel="alternate" hreflang="en" href="%s">'
                  '<link rel="alternate" hreflang="x-default"' % url, 1)
    io.open(ar_page, 'w', encoding='utf8').write(h)
    print('Arabic page: en hreflang added')
