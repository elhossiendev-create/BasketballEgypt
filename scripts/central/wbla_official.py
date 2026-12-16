# -*- coding: utf-8 -*-
"""Official WBLA 2026 results and player lines: apply them to the database and to the match pages.

Why this exists: the site's database is a working copy, and a rebuild that starts from a database
state without a manually recorded result wipes that result off every page (it happened to Al Ahly
93-64 CNSS on the night of 11 December). The official record therefore lives in the repo, in
wbla_official.json, and this script re-applies it before the WBLA generators run. Any build from
any database state then reproduces the same results and the same player tables.

What it does, idempotently:
  1. upserts each match in the file: score, status, sheet_verified, and a note naming the source;
  2. replaces that match's box_scores rows with the official player lines;
  3. rewrites the "line-ups" and "match statistics" blocks on the match page (Arabic and English)
     from the same rows, so the page never says the sheet is missing once it is in the file.

Usage: wbla_official.py ROOT [--db PATH] [--db-only]
"""
import html
import json
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
if '--db' in sys.argv:
    DB = sys.argv[sys.argv.index('--db') + 1]
DB_ONLY = '--db-only' in sys.argv
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wbla_official.json')
db = None  # set in main(); the page helpers read the same connection

E = html.escape

COLS = [('jersey', '#'), ('name', 'اللاعبة'), ('minutes', 'د'), ('pts', 'نقاط'),
        ('fg', 'FG'), ('p3', '3PT'), ('ft', 'FT'), ('trb', 'مت'),
        ('ast', 'ح'), ('st', 'س'), ('blk', 'ص'), ('eff', 'EFF')]
COLS_EN = [('jersey', '#'), ('name', 'Player'), ('minutes', 'MIN'), ('pts', 'PTS'),
           ('fg', 'FG'), ('p3', '3PT'), ('ft', 'FT'), ('trb', 'REB'),
           ('ast', 'AST'), ('st', 'STL'), ('blk', 'BLK'), ('eff', 'EFF')]


def _shoot(made, att):
    if made is None and att is None:
        return None
    return '%s/%s' % ('-' if made is None else made, '-' if att is None else att)


def team_name(db, tid, lang):
    r = db.execute('select name_ar, name_en from teams where id=?', (tid,)).fetchone()
    if not r:
        return str(tid)
    return (r[1] or r[0]) if lang == 'en' else (r[0] or r[1])


BX_CSS = ('<style>@media(max-width:600px){'
          '.wm-bx{display:block!important;width:100%!important;max-width:100%!important;'
          'table-layout:auto!important;border-collapse:separate!important;border-spacing:0!important}'
          '.wm-bx thead{display:none!important}'
          '.wm-bx tbody{display:block!important;width:100%!important}'
          '.wm-bx tr{display:flex!important;flex-wrap:wrap!important;align-items:baseline;'
          'column-gap:10px;width:auto!important;border:0!important;border-radius:0;'
          'border-bottom:1px solid #f2d9bf!important;margin:0!important;padding:7px 4px!important;'
          'background:#fff!important}'
          '.wm-bx tr:last-child{border-bottom:0!important}'
          '.wm-bx td,.wm-bx tbody td{display:block!important;flex:0 0 calc(50% - 5px)!important;'
          'width:auto!important;border:0!important;background:transparent!important;'
          'padding:0!important;margin:1px 0!important;line-height:1.3;font-size:13px;'
          'text-align:start;white-space:normal!important;word-break:normal!important;'
          'overflow-wrap:normal!important}'
          '.wm-bx td:before{content:attr(data-l) ": ";color:#8a6d3b;font-weight:700}'
          '.wm-bx td[data-l="#"]{flex:0 0 auto!important;font-weight:800;color:#E8590C;'
          'font-size:13.5px;margin:0!important}'
          '.wm-bx td[data-l="#"]:before{content:""}'
          '.wm-bx td.nm{flex:1 1 55%!important;font-weight:800;color:#1B2A41;font-size:15px;'
          'margin:0 0 2px!important;padding:0!important}'
          '.wm-bx td.nm:before{content:""}'
          '.wm-bx td:last-child{font-weight:700;color:#1B2A41}'
          '.wm-two{display:block!important}'
          '.wm-tmb{flex:1 1 auto!important;min-width:0!important;max-width:100%!important;'
          'width:auto!important;box-sizing:border-box;margin:0 0 10px}'
          '.tw{max-width:100%!important;overflow-x:auto!important}'
          '}</style>')


def table(rows, cols, title, sub, lang='ar'):
    rows = [dict(r, fg=_shoot(r.get('fgm'), r.get('fga')), p3=_shoot(r.get('p3m'), r.get('p3a')),
                 ft=_shoot(r.get('ftm'), r.get('fta'))) for r in rows]
    h = ['<div class="wm-tmb"><h4>%s<small>%s</small></h4>' % (E(title), E(sub)), BX_CSS]
    h.append('<div class="tw"><table class="wm-t wm-bx"><thead><tr>'
             + ''.join('<th>%s</th>' % E(c[1]) for c in cols) + '</tr></thead><tbody>')
    for r in rows:
        if r.get('is_dnp'):
            cells = ['<td data-l="%s">%s</td><td class="nm" data-l="%s">%s</td>'
                     '<td data-l="%s">%s</td>'
                     % (E(cols[0][1]), E(str(r.get('jersey') or '')), E(cols[1][1]),
                        E(r.get('name') or ''), E(cols[2][1]),
                        ('Did not play' if lang == 'en' else 'لم تلعب'))]
            h.append('<tr>' + ''.join(cells) + '</tr>')
            continue
        cells = []
        for key, label in cols:
            v = r.get(key)
            if key == 'name':
                cells.append('<td class="nm" data-l="%s">%s</td>' % (E(label), E(v or '')))
            elif key == 'minutes':
                cells.append('<td data-l="%s">%s</td>' % (E(label), E(v or '-')))
            elif v is None:
                cells.append('<td data-l="%s">-</td>' % E(label))
            else:
                cells.append('<td data-l="%s">%s</td>' % (E(label), E(str(v))))
        h.append('<tr>' + ''.join(cells) + '</tr>')
    h.append('</tbody></table></div></div>')
    return ''.join(h)


def statblock(rows_by_team, db, lang):
    cols = COLS_EN if lang == 'en' else COLS
    out = ['<div class="wm-two">']
    for tid, rows in rows_by_team:
        out.append(table(rows, cols, team_name(db, tid, lang),
                         'الشيت الرسمي' if lang != 'en' else 'Official scoresheet', lang))
    out.append('</div>')
    src = ('<p style="font-size:13px;color:#555">الأرقام من الشيت الرسمي للمباراة على صفحة '
           'المباراة في بطولة إفريقيا للأندية سيدات 2026.</p>')
    if lang == 'en':
        src = ('<p style="font-size:13px;color:#555">Figures from the official scoresheet on the '
               'tournament game page.</p>')
    out.append(src)
    return '<!--WBLA-BOX-->' + ''.join(out) + '<!--/WBLA-BOX-->'


def lineupblock(rows_by_team, db, lang):
    out = ['<div class="wm-two">']
    for tid, rows in rows_by_team:
        st = [r for r in rows if r.get('is_starter')]
        if not st:
            continue
        items = ''.join('<li>%s%s</li>' % (
            E(r.get('name') or ''),
            (' — %s د' % E(r['minutes'])) if r.get('minutes') else '')
            for r in st)
        out.append('<div class="wm-tmb"><h4>%s</h4><ul>%s</ul></div>'
                   % (E(team_name(db, tid, lang)), items))
    out.append('</div>')
    return ''.join(out)



def videoblock(lang):
    """The match video, playable, with a caption that says where the numbers come from."""
    if lang == 'en':
        cap = ("The figures in the video come from the official scoresheet. The rating shown is this "
               "site's own (official efficiency per 40 minutes), not an official award.")
        title = 'Video: the numbers from this game'
        fallback = 'Your browser cannot play this video.'
        link = 'Download it here'
        again = 'If the video does not play, open it here'
    else:
        cap = ("الأرقام في الفيديو من الشيت الرسمي للمباراة، والتقييم اللي ظاهر هو تقييم الموقع "
               "(كفاءة رسمية لكل ٤٠ دقيقة)، مش جائزة رسمية.")
        title = 'فيديو: أرقام المباراة'
        fallback = 'متصفحك مش قادر يشغل الفيديو.'
        link = 'حمّل الفيديو'
        again = 'لو الفيديو مش شغال، افتحه من هنا'
    src = '/video/wbla-2026-ahly-cnss-2026-12-11.mp4'
    return ('<div class="wv" style="margin:14px 0"><h3 style="font-size:17px;color:#1B2A41;'
            'margin:0 0 8px">%s</h3>'
            '<video controls preload="metadata" playsinline poster="/video/wbla-2026-ahly-cnss-2026-12-11-poster.jpg" width="100%%" style="max-width:420px;'
            'border-radius:12px;background:#1B2A41;display:block">'
            '<source src="%s" type="video/mp4">%s <a href="%s">%s</a>.</video>'
            '<p style="font-size:13px;color:#555;margin:6px 0 0">%s '
            '<a href="%s">%s</a>.</p></div>' % (title, src, fallback, src, link, cap, src, again))




def group_table(mid, lang):
    """The match's group table, computed from the finished games, so the page never says
    'no standings published' while the standings page shows one."""
    row = db.execute('select group_id from matches where id=?', (mid,)).fetchone()
    if not row or not row[0]:
        return None
    gid = row[0]
    letter = db.execute('select name_ar from groups where id=?', (gid,)).fetchone()
    teams = [r[0] for r in db.execute(
        'select team_id from group_teams where group_id=? order by rowid', (gid,))]
    if not teams:
        return None
    st = {t: dict(p=0, w=0, l=0, pf=0, pa=0) for t in teams}
    walk_loss = set()
    # FIBA voids a withdrawn team's games: they count for neither side, so the mini table
    # on a match page matches the official standings.
    wd = {r[0] for r in db.execute("select team_id from standings where group_id=? and coalesce(withdrawn,0)=1", (gid,))}
    for m in db.execute("select team_a_id a, team_b_id b, score_a, score_b, is_walkover wo from matches"
                        " where group_id=? and status='finished' and score_a is not null", (gid,)):
        if m['a'] not in st or m['b'] not in st:
            continue
        if m['a'] in wd or m['b'] in wd:
            continue
        st[m['a']]['p'] += 1
        st[m['b']]['p'] += 1
        st[m['a']]['pf'] += m['score_a']
        st[m['a']]['pa'] += m['score_b']
        st[m['b']]['pf'] += m['score_b']
        st[m['b']]['pa'] += m['score_a']
        if m['score_a'] > m['score_b']:
            st[m['a']]['w'] += 1
            st[m['b']]['l'] += 1
            if m['wo']: walk_loss.add(m['b'])
        else:
            st[m['b']]['w'] += 1
            st[m['a']]['l'] += 1
            if m['wo']: walk_loss.add(m['a'])
    order = sorted(teams, key=lambda t: (-(2 * st[t]['w'] + st[t]['l'] - (1 if t in walk_loss else 0)),
                                         -(st[t]['pf'] - st[t]['pa']), -st[t]['pf']))
    head = (('Team', 'P', 'W', 'L', 'PF', 'PA', '+/-', 'Pts') if lang == 'en' else
            ('الفريق', 'لعب', 'فاز', 'خسر', 'له', 'عليه', 'الفارق', 'النقاط'))
    out = ['<div class="tw"><table class="wb-t"><thead><tr><th>#</th>'
           + ''.join('<th>%s</th>' % h for h in head) + '</tr></thead><tbody>']
    for i, t in enumerate(order, 1):
        d = st[t]
        pts = 2 * d['w'] + d['l'] - (1 if t in walk_loss else 0)  # a forfeit loss scores 0, as FIBA has it
        out.append('<tr><td>%d</td><td class="l"><a class="wb-a" href="wbla-team-%d.html">%s</a></td>'
                   '<td class="n">%d</td><td class="n">%d</td><td class="n">%d</td>'
                   '<td class="n">%d</td><td class="n">%d</td>'
                   '<td class="n"><span dir="ltr">%d</span></td><td class="n"><b>%d</b></td></tr>'
                   % (i, t, E(team_name(db, t, lang)), d['p'], d['w'], d['l'], d['pf'], d['pa'],
                      d['pf'] - d['pa'], pts))
    out.append('</tbody></table></div>')
    if lang == 'en':
        out.append('<p style="font-size:13px;color:#555">Win 2 points, loss 1. '
                   '<a href="en-wbla-2026-standings.html">All three groups</a>.</p>')
    else:
        out.append('<p style="font-size:13px;color:#555">الفوز بنقطتين والخسارة بنقطة. '
                   '<a href="wbla-2026-standings.html">ترتيب المجموعات الثلاث</a>.</p>')
    return ''.join(out)


def replace_group_block(page, mid, lang):
    tb = group_table(mid, lang)
    if not tb:
        return page, False
    pat = re.compile(r'(<h3>[^<]*(?:ترتيب المجموعة|standings)[^<]*</h3>)\s*<div class="wm-note">.*?</div>',
                     re.S)
    if not pat.search(page):
        return page, False
    return pat.sub(lambda m: m.group(1) + tb, page, count=1), True


def insert_video(page, lang):
    """Put the video block before the sources line, replacing any earlier copy."""
    page = re.sub(r'<!--WBLA-VIDEO-->.*?<!--/WBLA-VIDEO-->', '', page, flags=re.S)
    block = '<!--WBLA-VIDEO-->' + videoblock(lang) + '<!--/WBLA-VIDEO-->'
    for marker in ('<p style="font-size:13px;color:#555">المصدر', '<p>المصدر', 'Sources:',
                   'Source:', '</article>'):
        i = page.find(marker)
        if i > 0:
            return page[:i] + block + page[i:]
    return page


def replace_note(page, heading, new_html):
    """Replace the wm-note div that follows <h3>heading</h3>."""
    pat = re.compile(r'(<h3>%s</h3>)\s*<div class="wm-note">.*?</div>' % re.escape(heading), re.S)
    if not pat.search(page):
        return page, False
    return pat.sub(lambda m: m.group(1) + new_html, page, count=1), True


def main():
    data = json.load(open(SRC, encoding='utf-8'))
    global db
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    for m in data['matches']:
        mid = m['match_id']
        db.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1,"
                   " result_missing=0, notes=? where id=?",
                   (m['score_a'], m['score_b'],
                    'FIBA WBLA 2026 group phase, Cairo time; official scoresheet applied from '
                    'wbla_official.json', mid))
        db.execute('delete from box_scores where match_id=?', (mid,))
        order = 0
        for tid_s, rows in m.get('box', {}).items():
            tid = int(tid_s)
            for r in rows:
                order += 1
                db.execute(
                    'insert into box_scores(match_id, team_id, row_type, sort_order, jersey,'
                    ' name_ar, name_en, is_starter, is_dnp, minutes, fgm, fga, fg_pct, p2m, p2a,'
                    ' p2_pct, p3m, p3a, p3_pct, ftm, fta, ft_pct, orb, drb, trb, ast, tov, st, blk,'
                    ' pf, plus_minus, eff, pts)'
                    ' values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (mid, tid, 'player', order, r.get('jersey'), r.get('name'), r.get('name'),
                     int(bool(r.get('is_starter'))), int(bool(r.get('is_dnp'))), r.get('minutes'),
                     r.get('fgm'), r.get('fga'), r.get('fg_pct'), r.get('p2m'), r.get('p2a'),
                     r.get('p2_pct'), r.get('p3m'), r.get('p3a'), r.get('p3_pct'), r.get('ftm'),
                     r.get('fta'), r.get('ft_pct'), r.get('orb'), r.get('drb'), r.get('trb'),
                     r.get('ast'), r.get('tov'), r.get('st'), r.get('blk'), r.get('pf'),
                     r.get('plus_minus'), r.get('eff'), r.get('pts')))
        print('match %d: %d-%d, %d player rows' %
              (mid, m['score_a'], m['score_b'], sum(len(v) for v in m.get('box', {}).values())))
    db.commit()
    if DB_ONLY:
        return
    for m in data['matches']:
        mid = m['match_id']
        rows_by_team = [(int(k), v) for k, v in m.get('box', {}).items()]
        for path, lang, heads in (
                (os.path.join(ROOT, 'p', 'wbla-match-%d.html' % mid), 'ar',
                 ('إحصائيات المباراة', 'التشكيل')),
                (os.path.join(ROOT, 'en', 'p', 'wbla-match-%d.html' % mid), 'en',
                 ('Match statistics', 'Line-ups'))):
            if not os.path.exists(path):
                continue
            s = open(path, encoding='utf-8').read()
            s = re.sub(r'<!--WBLA-BOX-->.*?<!--/WBLA-BOX-->', '', s, flags=re.S)
            s, a = replace_note(s, heads[0], statblock(rows_by_team, db, lang))
            if not a:
                # already replaced once: put the block back where the box marker used to be
                i = s.find('<h3>%s</h3>' % heads[0])
                if i > 0:
                    j = s.find('</h3>', i) + 5
                    s = s[:j] + statblock(rows_by_team, db, lang) + s[j:]
                    a = True
            s = insert_video(s, lang)
            s, _g = replace_group_block(s, mid, lang)
            s, b = replace_note(s, heads[1], lineupblock(rows_by_team, db, lang))
            open(path, 'w', encoding='utf-8').write(s)
            print('  %s stats=%s lineups=%s' % (path, a, b))


if __name__ == '__main__':
    main()
