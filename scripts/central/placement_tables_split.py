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

def block_end(s, start):
    """index just past the matching </details> for the <details at start"""
    i, depth = start, 0
    while True:
        o = s.find('<details', i)
        cl = s.find('</details>', i)
        if cl < 0:
            return -1
        if 0 <= o < cl:
            depth += 1
            i = o + 8
        else:
            depth -= 1
            i = cl + 10
            if depth == 0:
                return i


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    # --groups "أ,ب,ج,د;هـ,و,ز,ح": two fixed groups from the official poster; only matches between
    # two teams of the same group count in that group's table (owner rule via Main, 20 Dec 2026).
    groups = None
    for a in sys.argv[1:]:
        if a.startswith('--groups='):
            groups = [g.split(',') for g in a.split('=', 1)[1].split(';')]
    root = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
    if args and args[0].startswith('/'):
        args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    names = {r['id']: (r['name_ar'], r['slug']) for r in con.execute('select id,name_ar,slug from teams')}
    stage_ids = [sid]
    for a in sys.argv[1:]:
        if a.startswith('--stages='):
            stage_ids = [int(x) for x in a.split('=', 1)[1].split(',') if x.strip()]
    rows = []
    for _sid in stage_ids:
        rows += [dict(r) for r in con.execute("select team_a_id a,team_b_id b,score_a sa,score_b sb,status,match_date from matches where stage_id=?", (_sid,))]
    # --from-date YYYY-MM-DD: count only matches from that day on. The owner's posters cover the
    # الدورة المجمعة from 16 Dec; earlier rows sitting in the same stage are not part of the two groups.
    from_date = None
    for a in sys.argv[1:]:
        if a.startswith('--from-date='):
            from_date = a.split('=', 1)[1]
    if from_date:
        rows = [r for r in rows if (r['match_date'] or '') >= from_date]
    if groups:
        gmap = {}
        for gi, g in enumerate(groups):
            for nm in g:
                gmap[nm.strip()] = gi
        rows = [r for r in rows
                if names.get(r['a'], ('',))[0].strip() in gmap and names.get(r['b'], ('',))[0].strip() in gmap
                and gmap[names[r['a']][0].strip()] == gmap[names[r['b']][0].strip()]]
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
    if len(order) < 6 and '--single' not in sys.argv:
        print('placement_tables_split: only %d teams in stage %d, nothing to split' % (len(order), sid))
        return

    # link to the team's page inside this competition when one exists (team_link resolves the
    # per-tournament slug), else the generic team page from the slug column.
    sys.path.insert(0, '/tmp/central')
    try:
        import team_link as TL
    except Exception:
        TL = None
    tid = con.execute('select tournament_id from stages where id=?', (sid,)).fetchone()
    tid = tid[0] if tid else None

    def link(t):
        nm, slug = names.get(t, ('—', None))
        pg = None
        if TL and tid:
            try:
                pg = TL.get(root, tid, t)
            except Exception:
                pg = None
        if pg:
            return '<a class="tl" href="%s">%s</a>' % (pg, nm)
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

    single = '--single' in sys.argv
    replace_heading = None
    for a in sys.argv[1:]:
        if a.startswith('--replace-heading='):
            replace_heading = a.split('=', 1)[1]
    # --after-heading='نص': put the table right after the first table that follows that heading
    # (for pages that show a standings block with no stage <details> block around it).
    after_heading = None
    for a in sys.argv[1:]:
        if a.startswith('--after-heading='):
            after_heading = a.split('=', 1)[1]
    if single and len(order) >= 2:
        title = ''
        for a in sys.argv[1:]:
            if a.startswith('--title='):
                title = a.split('=', 1)[1]
        block = '<!--split-placement-start-->' + ('<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">%s</h3>' % title if title else '') + table(order, 1) + '<!--split-placement-end-->'
        path = os.path.join(root, page)
        s = io.open(path, encoding='utf8').read()
        orig = s
        if not replace_heading:
            s = re.sub(r'<!--split-placement-start-->.*?<!--split-placement-end-->', '', s, flags=re.S)
        in_block = None
        for a in sys.argv[1:]:
            if a.startswith('--in-block='):
                in_block = int(a.split('=', 1)[1])
        if in_block is not None:
            m = re.search(r'<details class="[^"]*\bstg\b[^"]*"[^>]*id="st%d".*?</details>' % in_block, s, re.S)
            if not m:
                print('placement_tables_split: block st%d not found in %s' % (in_block, page))
                return
            blk = m.group(0)
            k0 = blk.find('<table'); k1 = blk.find('</table>', k0)
            if k0 == -1 or k1 == -1:
                print('placement_tables_split: no table inside block st%d in %s' % (in_block, page))
                return
            newblk = blk[:k0] + table(order, 1) + blk[k1 + len('</table>'):]
            s = s[:m.start()] + newblk + s[m.end():]
            if s != orig and not dry:
                io.open(path, 'w', encoding='utf8').write(s)
            print('placement_tables_split: %s stage %d -> table inside block st%d recomputed (%d teams)%s' % (page, sid, in_block, len(order), ' (dry)' if dry else ''))
            return
        if replace_heading:
            h = s.find(replace_heading)
            if h == -1:
                print('placement_tables_split: heading %r not found in %s' % (replace_heading, page))
                return
            k0 = s.find('<table', h)
            k1 = s.find('</table>', k0)
            if k0 == -1 or k1 == -1:
                print('placement_tables_split: no table after the heading in %s' % page)
                return
            s = s[:k0] + table(order, 1) + s[k1 + len('</table>'):]
            if s != orig and not dry:
                io.open(path, 'w', encoding='utf8').write(s)
            print('placement_tables_split: %s stages %s -> replaced the table under %r with %d teams%s' % (page, stage_ids, replace_heading, len(order), ' (dry)' if dry else ''))
            return
        if after_heading:
            h = s.find(after_heading)
            if h == -1:
                print('placement_tables_split: heading %r not found in %s' % (after_heading, page))
                return
            k = s.find('</table>', h)
            if k == -1:
                print('placement_tables_split: no table after the heading in %s' % page)
                return
            at = k + len('</table>')
            s = s[:at] + block + s[at:]
            if s != orig and not dry:
                io.open(path, 'w', encoding='utf8').write(s)
            print('placement_tables_split: %s stage %d -> single table of %d teams after %r%s' % (page, sid, len(order), after_heading, ' (dry)' if dry else ''))
            return
        m = re.search(r'<details class="[^"]*\bstg\b[^"]*"[^>]*id="st%d"' % sid, s) or re.search(r'<details[^>]*id="st%d"[^>]*class="[^"]*\bstg\b[^"]*"' % sid, s)
        if not m:
            print('placement_tables_split: stage block st%d not found in %s' % (sid, page))
            return
        sm = s.find('</summary>', m.end())
        at = sm + len('</summary>') if sm != -1 else s.find('</details>', m.end())
        s = s[:at] + block + s[at:]
        if s != orig and not dry:
            io.open(path, 'w', encoding='utf8').write(s)
        print('placement_tables_split: %s stage %d -> single table of %d teams%s' % (page, sid, len(order), ' (dry)' if dry else ''))
        return
    if groups:
        parts = []
        for gi, (g, start) in enumerate(zip(groups, (1, 5))):
            members = set(n.strip() for n in g)
            sub = sorted([kv for kv in order if names.get(kv[0], ('',))[0].strip() in members],
                         key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
            ar = lambda n: str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
            parts.append('<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">المراكز %s–%s</h3>' % (ar(start), ar(start + 3)))
            parts.append(table(sub, start))
        block = '<!--split-placement-start-->' + ''.join(parts) + '<!--split-placement-end-->'
    else:
        block = ('<!--split-placement-start-->'
                 '<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">المراكز ١–٤</h3>' + table(order[:4], 1) +
                 '<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">المراكز ٥–٨</h3>' + table(order[4:8], 5) +
                 '<!--split-placement-end-->')

    path = os.path.join(root, page)
    s = io.open(path, encoding='utf8').read()
    orig = s
    s = re.sub(r'<!--split-placement-start-->.*?<!--split-placement-end-->', '', s, flags=re.S)
    # the stage block comes in two shapes: the old flat <details class="pv-stg" id="stN"> and the
    # refreshed accordion <details class="grp stg" id="stN" open>; in both the tables go right
    # under the stage summary, above its match list.
    if '--stage-page' in sys.argv:
        # a standalone stage page (p/st-<id>.html): the tables go right under the match list,
        # which is the first <div class="nw"> block on the page (owner rule via Main 20 Dec).
        at = -1
        first = s.find('<div class="nw">')
        if first != -1:
            at = s.find('<div class="nw">', first + 1)
        if at == -1:
            at = s.rfind('</body>')
        s = s[:at] + block + s[at:]
        if s != orig and not dry:
            io.open(path, 'w', encoding='utf8').write(s)
        print('placement_tables_split: %s stage %d -> %d teams split 1-4 / 5-8 (stage page)%s'
              % (page, sid, len(order), ' (dry)' if dry else ''))
        return
    m = None
    for pat in (r'<details class="[^"]*\bstg\b[^"]*"[^>]*id="st%d"' % sid,
                r'<details[^>]*id="st%d"[^>]*class="[^"]*\bstg\b[^"]*"' % sid):
        m = re.search(pat, s)
        if m:
            break
    if not m:
        print('placement_tables_split: stage block st%d not found in %s' % (sid, page))
        return
    sm = s.find('</summary>', m.end())
    if sm != -1:
        at = sm + len('</summary>')
    else:
        at = s.find('</details>', m.end())
    # the split tables replace the block's own combined «الترتيب» table: leaving it in place
    # would show the same stage twice, once stale (a stage that grew after that table was built).
    bend = block_end(s, m.start())
    blk = s[m.start():bend if bend > 0 else len(s)]
    k = blk.find('<summary>الترتيب</summary>')
    if k >= 0:
        ds = blk.rfind('<details', 0, k)
        de = block_end(blk, ds)
        if ds >= 0 and de > 0:
            s = s[:m.start()] + blk[:ds] + blk[de:] + s[m.start() + len(blk):]
            sm = s.find('</summary>', m.start())
            at = sm + len('</summary>') if sm != -1 else s.find('</details>', m.start())
    s = s[:at] + block + s[at:]
    if s != orig and not dry:
        io.open(path, 'w', encoding='utf8').write(s)
    print('placement_tables_split: %s stage %d -> %d teams split 1-4 / 5-8%s'
          % (page, sid, len(order), ' (dry)' if dry else ''))

if __name__ == '__main__':
    main()
