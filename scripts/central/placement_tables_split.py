# -*- coding: utf-8 -*-
"""Split an 8-team placement phase into two tables (owner rule via Main, 20 Dec 2026):
«المراكز ١–٤» and «المراكز ٥–٨», each with its own title, instead of one 8-team table.
Ranking is computed from the stage's finished matches (win 2, loss 1; tie-break: difference, then points for).
Usage: placement_tables_split.py ROOT PAGE STAGE_ID [--dry]
"""
import io, os, re, sqlite3, sys
from collections import defaultdict

DB = '/tmp/central/multi_v3.db'
TD = 'padding:7px 6px;border-bottom:1px solid #eee;text-align:center'
TH = 'padding:7px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;background:#FFF4E8'

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    root = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
    if args and args[0].startswith('/'):
        args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    names = {r['id']: (r['name_ar'], r['slug']) for r in con.execute('select id,name_ar,slug from teams')}
    rows = [dict(r) for r in con.execute("select team_a_id a,team_b_id b,score_a sa,score_b sb,status from matches where stage_id=?", (sid,))]
    S = defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
    for r in rows:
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
    if len(order) < 6:
        print('placement_tables_split: only %d teams in stage %d, nothing to split' % (len(order), sid))
        return

    def link(t):
        nm, slug = names.get(t, ('—', None))
        return '<a class="tl" href="t-%s.html">%s</a>' % (slug, nm) if slug else nm

    def table(chunk, start):
        out = ['<table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px;margin:6px 0 16px">'
               '<thead><tr><th style="%s">#</th><th style="%s">الفريق</th><th style="%s">لعب</th><th style="%s">فوز</th>'
               '<th style="%s">خسارة</th><th style="%s">له</th><th style="%s">عليه</th><th style="%s">الفارق</th>'
               '<th style="%s">النقاط</th></tr></thead><tbody>' % ((TH,) * 9)]
        for i, (t, d) in enumerate(chunk, start):
            out.append('<tr><td style="%s">%d</td><td style="%s;text-align:right">%s</td><td style="%s">%d</td>'
                       '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td>'
                       '<td style="%s">%+d</td><td style="%s"><b>%d</b></td></tr>'
                       % (TD, i, TD, link(t), TD, d['p'], TD, d['w'], TD, d['l'], TD, d['pf'], TD, d['pa'],
                          TD, d['pf'] - d['pa'], TD, d['pts']))
        out.append('</tbody></table>')
        return ''.join(out)

    block = ('<!--split-placement-start-->'
             '<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">المراكز ١–٤</h3>' + table(order[:4], 1) +
             '<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">المراكز ٥–٨</h3>' + table(order[4:8], 5) +
             '<!--split-placement-end-->')

    path = os.path.join(root, page)
    s = io.open(path, encoding='utf8').read()
    orig = s
    s = re.sub(r'<!--split-placement-start-->.*?<!--split-placement-end-->', '', s, flags=re.S)
    m = re.search(r'<details class="pv-stg"[^>]*id="st%d">' % sid, s)
    if not m:
        print('placement_tables_split: stage block st%d not found in %s' % (sid, page))
        return
    close = s.find('</details>', m.end())
    s = s[:close] + block + s[close:]
    if s != orig and not dry:
        io.open(path, 'w', encoding='utf8').write(s)
    print('placement_tables_split: %s stage %d -> %d teams split 1-4 / 5-8%s'
          % (page, sid, len(order), ' (dry)' if dry else ''))

if __name__ == '__main__':
    main()
