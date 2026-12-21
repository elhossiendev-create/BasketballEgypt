# -*- coding: utf-8 -*-
"""Placement tables on a tournament page, built ONLY from the DB `standings` table.

Owner rule (via Main, 21 Dec 2026):
  1) the placement block draws its tables from the current `standings` rows, one table per
     group, «المراكز ١–٤» and «المراكز ٥–٨» — never one merged table;
  2) no block may show a table computed from a single day's matches; the official standings
     source in the DB is the only source.
Split is by GROUP MEMBERSHIP (which group a team plays in), never by overall rank.

Usage: placement_from_standings.py [ROOT] PAGE STAGE_ID [--dry]
Writes the region between <!--split-placement-start--> and <!--split-placement-end-->,
adding those markers if the page has none yet.
"""
import os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TD = 'padding:7px 6px;border-bottom:1px solid #eee;text-align:center'
TH = 'padding:7px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;background:#FFF4E8'
ORD = {'الأول': 1, 'الاول': 1, 'الثاني': 2, 'الثالث': 3, 'الرابع': 4,
       'الخامس': 5, 'السادس': 6, 'السابع': 7, 'الثامن': 8}


def ar_label(start, end):
    digits = '٠١٢٣٤٥٦٧٨٩'
    return 'المراكز ' + digits[start] + '–' + digits[end]


def group_order(name, gid):
    """placement order from the group's own name («من الأول إلى الرابع» → 1), else group id."""
    for w, n in ORD.items():
        if w in (name or ''):
            return n
    return 1000 + gid


def table(rows, teams):
    out = ['<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 16px"><thead><tr>']
    for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'):
        out.append('<th style="%s">%s</th>' % (TH, h))
    out.append('</tr></thead><tbody>')
    for i, r in enumerate(rows, 1):
        d = r['diff'] if r['diff'] is not None else 0
        diff = ('+' if d > 0 else '') + str(d)
        cells = [str(i), teams.get(r['team_id'], ''), r['played'], r['wins'], r['losses'],
                 r['pf'], r['pa'], diff, r['pts']]
        out.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, c if c is not None else '')
                                    for c in cells) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/')
        args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    teams = {r['id']: r['name_ar'] for r in con.execute('select id,name_ar from teams')}
    gs = [dict(r) for r in con.execute(
        'select id,name_ar from groups where stage_id=? order by id', (sid,))]
    if len(gs) < 2:
        print('stage %d has %d group(s) — nothing to split' % (sid, len(gs)))
        return
    gs.sort(key=lambda g: group_order(g['name_ar'], g['id']))
    html, used = [], []
    for gi, g in enumerate(gs):
        rows = [dict(r) for r in con.execute(
            'select * from standings where group_id=? and coalesce(withdrawn,0)=0 order by rank', (g['id'],))]
        if not rows:
            continue
        used.append(g['id'])
        html.append('<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">%s</h3>'
                    % ar_label(gi * 4 + 1, gi * 4 + 4))
        html.append(table(rows, teams))
    if not html:
        print('no standings rows for stage %d groups — page left alone' % sid)
        return
    # a group that has a declared win without a recorded score: say the difference is partial
    try:
        dec = con.execute("""select count(*) from match_declared_win d join matches m on m.id=d.match_id
                               where m.stage_id=?""", (sid,)).fetchone()[0]
    except Exception:
        dec = 0
    try:
        prov = con.execute("select count(*) from matches where stage_id=? and notes like '%مبدئية%'", (sid,)).fetchone()[0]
    except Exception:
        prov = 0
    if prov:
        html.append('<p style="font-size:13px;color:#8a3b00;margin:2px 0 12px">النتيجة مبدئية في انتظار التأكيد.</p>')
    if dec:
        html.append('<p style="font-size:13px;color:#1B2A41;margin:2px 0 14px">'
                    'الفارق محسوب من المباريات المسجلة بس — فيه مباراة واحدة فوزها محسوب من غير نتيجة.</p>')
    block = '<!--split-placement-start-->' + ''.join(html) + '<!--split-placement-end-->'
    path = os.path.join(root, page)
    s = open(path, encoding='utf-8').read()
    a = s.find('<!--split-placement-start-->')
    if a >= 0:
        b = s.find('<!--split-placement-end-->', a)
        if b < 0:
            print('start marker without end marker — aborting'); return
        new = s[:a] + block + s[b + len('<!--split-placement-end-->'):]
    else:
        anchor = 'id="st%d"' % sid
        i = s.find(anchor)
        if i < 0:
            print('anchor %s not found' % anchor); return
        j = s.find('</summary>', i)
        if j < 0:
            print('no summary end after anchor'); return
        j += len('</summary>')
        new = s[:j] + block + s[j:]
    if new == s:
        print('unchanged')
        return
    open(path, 'w', encoding='utf-8').write(new)
    print('%s: stage %d → %d tables from standings (groups %s)'
          % (page, sid, len(used), ','.join(map(str, used))))


if __name__ == '__main__':
    main()
