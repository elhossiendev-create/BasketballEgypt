# -*- coding: utf-8 -*-
"""Owner via Main (31 Dec 2026): the group page table shows له / عليه / الفارق too (like the printed
federation table), readable on a phone, and the top four carry a ↑ promotion mark.

Rewrites the standings table on every p/g-<id>.html from the stored standings rows, keeping the
team links the page already has. Idempotent: a page whose table already carries the marker is
rebuilt the same way. Usage: group_tables_full_2026_12_31.py [ROOT] [--apply]
"""
import html as H
import io, os, re, sqlite3, sys

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (ARGS[0] if ARGS else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
STYLE_ID = 'gt-full-css'
STYLE = ('<style id="%s">.gt-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:6px 0}'
         '.gt-wrap table{min-width:520px;font-size:13px}'
         '.gt-wrap th,.gt-wrap td{padding:6px 5px;white-space:nowrap}'
         '.gt-wrap td.n{white-space:normal;min-width:110px}'
         '.gt-wrap .up{color:#E8590C;font-weight:800}'
         '@media(max-width:480px){.gt-wrap table{font-size:12px}.gt-wrap th,.gt-wrap td{padding:5px 4px}}'
         '</style>')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def rows_for(gid):
    return c.execute("""select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts
                        from standings s join teams t on t.id=s.team_id
                        where s.group_id=? and coalesce(s.withdrawn,0)=0 order by s.rank, s.pts desc""", (gid,)).fetchall()


def build(gid, anchors):
    rs = rows_for(gid)
    if not rs:
        return None
    out = ['<div class="gt-wrap"><table><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th>'
           '<th>له</th><th>عليه</th><th>الفارق</th><th>النقاط</th></tr>']
    for r in rs:
        name = r['name_ar']
        link = anchors.get(name) or H.escape(name)
        mark = ' <span class="up">↑</span>' if (r['rank'] or 0) <= 4 else ''
        diff = r['diff'] if r['diff'] is not None else (r['pf'] or 0) - (r['pa'] or 0)
        out.append('<tr><td>%d</td><td class="n">%s%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                   '<td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (r['rank'], link, mark, r['played'] or 0, r['wins'] or 0, r['losses'] or 0,
                      r['pf'] or 0, r['pa'] or 0, ('%+d' % diff), r['pts'] or 0))
    out.append('</table></div>')
    return ''.join(out)


changed = 0
for fn in sorted(os.listdir(os.path.join(ROOT, 'p'))):
    m = re.match(r'g-(\d+)\.html$', fn)
    if not m:
        continue
    gid = int(m.group(1))
    p = os.path.join(ROOT, 'p', fn)
    s = io.open(p, encoding='utf8').read()
    tm = re.search(r'<table>.*?</table>', s, re.S)
    if not tm:
        continue
    anchors = {}
    for href, name in re.findall(r'<a href="([^"]+)">([^<]+)</a>', tm.group(0)):
        anchors[H.unescape(name).strip()] = '<a href="%s">%s</a>' % (href, name)
    new = build(gid, anchors)
    if not new:
        continue
    s2 = s[:tm.start()] + new + s[tm.end():]
    if STYLE_ID not in s2:
        s2 = s2.replace('</head>', STYLE + '</head>', 1)
    if s2 != s:
        changed += 1
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s2)
print('group pages rewritten:', changed, '| applied' if APPLY else '| dry run')
