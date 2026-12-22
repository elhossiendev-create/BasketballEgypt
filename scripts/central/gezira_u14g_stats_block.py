# -*- coding: utf-8 -*-
"""Player season stats block for Gezira U14 girls (Cairo region, 2026/27) on the club's team page.

Owner rule (22 Dec 2026): under-14 player NAMES stay private until explicit consent. This block
therefore shows shirt number + statistics only. Set PUBLISH_NAMES = True only after the owner's
explicit approval is recorded; nothing else changes.

Data: player_season_stats (team 6 = الجزيرة, tournament 3 = منطقة القاهرة ناشئات تحت 14 سنة),
imported from the official federation stat sheets by roster_import_gezira_u14g.py.

Usage: gezira_u14g_stats_block.py [ROOT] [--apply]
"""
import html, io, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TEAM_ID = 6
TOURNAMENT_ID = 3
PUBLISH_NAMES = False          # owner consent gate — do not flip without an explicit yes
PAGE = 'p/t-tm-00006.html'
SECTION = 'منطقة القاهرة ناشئات تحت 14 سنة'
START, END = '<!--u14g-stats-->', '<!--/u14g-stats-->'
E = html.escape

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
APPLY = '--apply' in sys.argv


def pct(m, a):
    return '%.1f' % (100.0 * m / a) if a else '0.0'


def build():
    c = sqlite3.connect(DB)
    rows = c.execute("""select r.jersey_raw, r.jersey_number, p.full_name_ar, s.gp, s.minutes,
                               s.fgm, s.fga, s.p3m, s.p3a, s.ftm, s.fta, s.orb, s.drb, s.trb,
                               s.ast, s.tov, s.st, s.blk, s.pf, s.pts, s.ef
                        from rosters r
                        join players p on p.id = r.player_id
                        join player_season_stats s on s.player_id = r.player_id
                             and s.team_id = r.team_id and s.tournament_id = r.tournament_id
                        where r.team_id = ? and r.tournament_id = ?
                        order by coalesce(r.jersey_number, 999), r.id""", (TEAM_ID, TOURNAMENT_ID)).fetchall()
    if not rows:
        return None, 0
    head = ['رقم', 'لعب', 'دقائق', 'تصويب', '%', 'ثلاثيات', '%', 'حرة', '%', 'هجومي', 'دفاعي', 'إجمالي',
            'أسيست', 'فقدان', 'سرقات', 'صد', 'أخطاء', 'نقاط', 'Eff']
    if PUBLISH_NAMES:
        head.insert(1, 'اللاعبة')
    th = ''.join('<th>%s</th>' % E(h) for h in head)
    body = ''
    for (jraw, jnum, name, gp, mins, fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb,
         ast, tov, st, blk, pf, pts, ef) in rows:
        no = jraw if jraw is not None else ('' if jnum is None else str(jnum))
        cells = [no, gp, mins or '', '%d/%d' % (fgm, fga), pct(fgm, fga), '%d/%d' % (p3m, p3a), pct(p3m, p3a),
                 '%d/%d' % (ftm, fta), pct(ftm, fta), orb, drb, trb, ast, tov, st, blk, pf, pts, ef]
        if PUBLISH_NAMES:
            cells.insert(1, name)
        body += '<tr>' + ''.join('<td>%s</td>' % E(str(x)) for x in cells) + '</tr>'
    block = (START +
             '<h3 style="margin:18px 0 8px;font-size:17px">إحصائيات لاعبات الموسم 2026/2027 — نهائيات منطقة القاهرة</h3>'
             '<div style="overflow-x:auto"><table class="stt" style="width:100%;border-collapse:collapse;font-size:13px">'
             '<thead><tr>' + th + '</tr></thead><tbody>' + body + '</tbody></table></div>'
             '<p style="font-size:12px;color:#6b7280;margin:6px 0 0">المصدر: كشف لجنة الإحصاء الرسمي '
             '(GEZIRA U14 Girls 26/27 Final Stats). الأسماء غير منشورة لأقل من ١٤ سنة.</p>' +
             END)
    return block, len(rows)


def main():
    path = os.path.join(ROOT, PAGE)
    s = io.open(path, encoding='utf8').read()
    block, n = build()
    if not block:
        print('no stats rows for team %d / tournament %d — nothing written' % (TEAM_ID, TOURNAMENT_ID))
        return
    s2 = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    if START in s:
        anchor = re.search(r'<h2[^>]*>[^<]*' + re.escape(SECTION), s2)
    else:
        anchor = re.search(r'<h2[^>]*>[^<]*' + re.escape(SECTION), s2)
    if not anchor:
        print('section heading not found in', PAGE)
        return
    h2end = s2.find('</h2>', anchor.start())
    ins = s2[:h2end + 5] + block + s2[h2end + 5:]
    if APPLY and ins != s:
        io.open(path, 'w', encoding='utf8').write(ins)
    print('%s: %d player rows %s' % (PAGE, n, 'written' if APPLY else 'ready (dry)'))


if __name__ == '__main__':
    main()
