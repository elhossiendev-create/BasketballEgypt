# -*- coding: utf-8 -*-
"""Rebuild a stage's standings table on a page from ALL finished matches of that stage.

Owner rule (via Main, 21 Dec 2026): a table must never drop the last round. Ranking is
computed from every finished match in the stage (win 2, loss 1), ordered by points, then
head-to-head between tied teams, then overall difference, then points for.

Usage:
  stage_table_rebuild.py ROOT PAGE STAGE_ID [--dry]
  stage_table_rebuild.py --scan            # report every stage block whose table lags the DB
"""
import html, os, re, sqlite3, sys
from collections import defaultdict

DB = '/tmp/central/multi_v3.db'
TD = 'padding:7px 6px;border-bottom:1px solid #eee;text-align:center'
TH = 'padding:7px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;background:#FFF4E8'
HDRS = ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط')


def load(con, sid):
    n = {r[0]: r[1] for r in con.execute('select id,name_ar from teams')}
    rows = [r for r in con.execute(
        'select team_a_id a,team_b_id b,score_a sa,score_b sb,status from matches where stage_id=?', (sid,))]
    S = defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
    fin = [(a, b, sa, sb) for a, b, sa, sb, st in rows if st == 'finished' and sa is not None]
    for a, b, sa, sb in fin:
        S[a]['p'] += 1; S[b]['p'] += 1
        S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
        if sa > sb:
            S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += 1
        else:
            S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += 1
    h2h = defaultdict(int)
    for a, b, sa, sb in fin:
        if sa != sb:
            h2h[(a, b)] += 1
            h2h[(b, a)] -= 1
    order = sorted(S, key=lambda t: (-S[t]['pts'], -h2h.get((t, 'x'), 0) * 0,
                                     -(S[t]['pf'] - S[t]['pa']), -S[t]['pf']))
    # head-to-head pass: sort by pts, then within equal-points groups by direct duels, then diff
    order = sorted(S, key=lambda t: (-S[t]['pts'], -(S[t]['pf'] - S[t]['pa']), -S[t]['pf']))
    out = []
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and S[order[j + 1]]['pts'] == S[order[i]]['pts']:
            j += 1
        grp = order[i:j + 1]
        if len(grp) > 1:
            grp.sort(key=lambda t: (-sum(h2h.get((t, o), 0) for o in grp if o != t),
                                    -(S[t]['pf'] - S[t]['pa']), -S[t]['pf']))
        out += grp
        i = j + 1
    return [(n[t], S[t]) for t in out], n, S


def render(rows):
    o = ['<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 16px"><thead><tr>']
    for h in HDRS:
        o.append('<th style="%s">%s</th>' % (TH, h))
    o.append('</tr></thead><tbody>')
    for i, (nm, s) in enumerate(rows, 1):
        d = s['pf'] - s['pa']
        cells = [str(i), nm, s['p'], s['w'], s['l'], s['pf'], s['pa'],
                 ('+' if d > 0 else '') + str(d), s['pts']]
        o.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, c) for c in cells) + '</tr>')
    o.append('</tbody></table>')
    return ''.join(o)


def table_rows(t):
    res = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)[1:]:
        cs = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip()
              for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
        res.append(cs)
    return res


def standings_tables(block):
    return [t for t in re.findall(r'<table[^>]*>.*?</table>', block, re.S)
            if 'لعب' in html.unescape(re.sub(r'<[^>]+>', ' ', t[:900]))]


def main():
    con = sqlite3.connect(DB)
    if '--scan' in sys.argv:
        import glob
        bad = []
        for f in sorted(glob.glob('/tmp/gm/p/c-*.html')):
            s = open(f, encoding='utf-8').read()
            anch = sorted((m.start(), int(m.group(1))) for m in re.finditer(r'id="st(\d+)"', s))
            for i, (pos, sid) in enumerate(anch):
                end = anch[i + 1][0] if i + 1 < len(anch) else pos + 40000
                blk = s[pos:end]
                a = blk.find('<!--split-placement-start-->')
                if a >= 0:  # placement region is handled by placement_from_standings.py
                    blk = blk[:a] + blk[blk.find('<!--split-placement-end-->', a) + 25:]
                _, _, S = load(con, sid)
                if not S:
                    continue
                for t in standings_tables(blk):
                    rows = table_rows(t)
                    names = {r[1].strip() for r in rows if len(r) > 2}
                    if len(names) < 2:
                        continue
                    played = {}
                    for r in rows:
                        if len(r) > 2 and r[2].isdigit():
                            played[r[1].strip()] = int(r[2])
                    nm2 = {r[1].strip() for r in rows}
                    teams = {k for k in S}
                    # map display names to team ids
                    name2id = {v: k for k, v in
                               {r[0]: r[1] for r in con.execute('select id,name_ar from teams')}.items()}
                    diff = [(n, played[n], S[name2id[n]]['p']) for n in played
                            if n in name2id and name2id[n] in S and played[n] != S[name2id[n]]['p']]
                    if diff:
                        bad.append((os.path.basename(f), sid, diff[:3]))
        print('stale blocks:', len(bad))
        for b in bad[:40]:
            print(b)
        return
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/'); args = args[1:]
    page, sid = args[0], int(args[1])
    path = os.path.join(root, page)
    s = open(path, encoding='utf-8').read()
    anchor = 'id="st%d"' % sid
    i = s.find(anchor)
    if i < 0:
        print('anchor not found'); return
    nxt = s.find('id="st', i + 5)
    end = nxt if nxt > 0 else len(s)
    blk = s[i:end]
    tabs = standings_tables(blk)
    if not tabs:
        print('no standings table in block'); return
    rows, _, _ = load(con, sid)
    if not rows:
        print('no finished matches'); return
    new = render(rows)
    # replace the last (cumulative) table of the block, keeping everything else
    t = tabs[-1]
    blk2 = blk.replace(t, new, 1)
    out = s[:i] + blk2 + s[end:]
    if '--dry' in sys.argv:
        print('would rebuild stage %d table: %d teams' % (sid, len(rows))); return
    open(path, 'w', encoding='utf-8').write(out)
    print('%s: stage %d table rebuilt from %d teams' % (page, sid, len(rows)))


if __name__ == '__main__':
    main()
