# -*- coding: utf-8 -*-
"""The two English twins the Kafr El-Sheikh region was missing (u14 boys, u16 girls), built from the
same published tables as the Arabic pages and written in natural English. Idempotent.
Usage: kfs_en_missing_2026_12_30.py [ROOT]
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
CODES = [('u14-boys', 68, 'U14 boys'), ('u14-girls', 71, 'U14 girls'), ('u16-boys', 70, 'U16 boys'),
         ('u16-girls', 69, 'U16 girls'), ('u18-boys', 118, 'U18 boys'), ('u18-girls', 66, 'U18 girls'),
         ('u20-boys', 67, 'U20 boys')]
CHAMP = {'u14-boys': ('Desouk Youth Development', 'Kafr El Sheikh Club'),
         'u16-girls': ('Desouk Club', 'Desouk Youth Development Centre')}
JOBS = [('u14-boys', 68, 'U14 boys'), ('u16-girls', 69, 'U16 girls')]
c = sqlite3.connect(DB)
en = {r[0]: (r[1] or r[0]) for r in c.execute('select name_ar, name_en from teams').fetchall()}
FALLBACK = {'مركز التنمية الشبابية بدسوق': 'Desouk Youth Development Centre', 'نادي كفرالشيخ': 'Kafr El Sheikh Club',
            'م ش الشمارقة': 'El Shamarqa Youth Centre', 'م.ش الشمارقة': 'El Shamarqa Youth Centre',
            'نادي سيتي': 'City Club', 'نادي بيلا': 'Bila Club', 'أكاديمية زون': 'Zone Academy',
            'اتحاد دسوق': 'Desouk Union', 'نادي ميت علوان': 'Mit Alwan Club', 'المشروع القومي': 'National Project',
            'نادي دسوق': 'Desouk Club', 'نادي دسوق أ': 'Desouk Club A', 'نادي دسوق ب': 'Desouk Club B',
            'مركز التنمية الشبابية بدسوق': 'Desouk Youth Development Centre'}
for k, v in FALLBACK.items():
    if k not in en or en[k] == k:
        en[k] = v

def chips(cur):
    return ''.join('<a class="chip" href="en-z-kfs-%s.html"%s>%s</a>'
                   % (k, ' style="outline:3px solid #1B2A41"' if k == cur else '', E(n)) for k, _, n in CODES)

for code, tid, agn in JOBS:
    tpl = ROOT + '/en/p/en-z-kfs-u16-boys.html'
    s = io.open(tpl, encoding='utf8').read()
    rows = c.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank', (tid,)).fetchall()
    ch = CHAMP.get(code)
    body = ['<div dir="ltr" style="text-align:left"><h1 class="post-title entry-title">Kafr El-Sheikh %s standings 2026/27</h1>' % agn,
            '<p>Kafr El-Sheikh region basketball, 2026/2027 season: the published table for the %s league, '
            'with every team’s games played, wins, losses, point difference and points.</p>' % agn,
            '<p>%s</p>' % chips(code)]
    if ch:
        body.append('<div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:8px 0;font-weight:800;color:#1B2A41">'
                    '🏆 Season honours: champions %s · runners-up %s</div>' % (E(ch[0]), E(ch[1])))
    if rows:
        CS = 'border:1px solid #bbb;padding:4px'
        body.append('<table dir="ltr" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
                    + ''.join('<th style="%s;background:#eee">%s</th>' % (CS, h) for h in ('#', 'Team', 'P', 'W', 'L', '+/-', 'Pts'))
                    + '</tr></thead><tbody>'
                    + ''.join('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%s</td><td style="%s"><b>%d</b></td></tr>'
                              % (CS, r[0], CS, E(en.get(r[1], r[1])), CS, r[2], CS, r[3], CS, r[4], CS,
                                 ('+%d' % r[5]) if (r[5] or 0) > 0 else str(r[5]), CS, r[6]) for r in rows)
                    + '</tbody></table>')
    body.append('<p>Table as last published by the region. Points as officially published.</p></div>')
    a = s.find("<h1 class='post-title entry-title'>")
    sh = s.find('<!--SHR-->')
    b = s.rfind('</div>', a, sh) + len('</div>') if sh > 0 else -1
    if a < 0 or b < 0:
        print('shell markers not found for', code); continue
    out = s[:a] + ''.join(body) + s[b:]
    out = out.replace('en-z-kfs-u16-boys.html', 'en-z-kfs-%s.html' % code)
    title = 'Kafr El-Sheikh %s Standings — 2026/27 Region League | Egy Basketball' % agn
    desc = ('Full %s table for the 2026/27 Kafr El-Sheikh basketball league: games played, wins, losses, '
            'point difference and points for every team.' % agn)
    out = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, out, count=1)
    out = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + desc + m.group(2), out, count=1)
    out = re.sub(r'(<meta[^>]*property=["\']og:title["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + title + m.group(2), out, count=1)
    io.open(ROOT + '/en/p/en-z-kfs-%s.html' % code, 'w', encoding='utf8').write(out)
    print('wrote en-z-kfs-%s.html' % code)
