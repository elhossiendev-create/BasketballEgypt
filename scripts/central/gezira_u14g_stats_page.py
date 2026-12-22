# -*- coding: utf-8 -*-
"""Standalone, shareable stats page for the Gezira U14 girls Cairo finals (2026/27).

Owner request (22 Dec 2026): a dedicated link for the girls' statistics — not the club page —
one table of all 14 players sorted by EF, exactly as the federation stat sheet, source line and
date, clean mobile-first layout that forwards well on WhatsApp/Facebook.

Output: p/gezira-u14g-finals-stats.html   (stable URL: /p/gezira-u14g-finals-stats.html)

Usage: gezira_u14g_stats_page.py [ROOT] [--apply]
"""
import html, io, os, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
_argv = sys.argv[1:]


def opt(name, default=None):
    return _argv[_argv.index(name) + 1] if name in _argv else default


TEAM_ID, TOURNAMENT_ID = 6, int(opt('--tournament', 3))   # default: Gezira U14 girls finals
PAGE = opt('--page', 'p/gezira-u14g-finals-stats.html')
URL = 'https://egybasketball.com/' + PAGE
TITLE = opt('--title', 'إحصائيات نهائيات منطقة القاهرة — ناشئات تحت ١٤ (٢٦/٢٧)')
DESC = opt('--desc', ('إحصائيات لاعبات نهائيات منطقة القاهرة تحت ١٤ ٢٠٢٦/٢٠٢٧ — كل فريق في جدوله: '
                      'نقاط، ريباوند، أسيست، كفاءة (EF) وترتيب اللاعبات داخل الفريق — من كشوف لجنة الإحصاء الرسمية.'))
SOURCE_NOTE = opt('--source', 'كشف لجنة الإحصاء بالاتحاد المصري لكرة السلة — نهائيات منطقة القاهرة تحت ١٤ ٢٦/٢٧. الأرقام كما وردت في الكشف الرسمي.')
COMP_LINK = opt('--comp-link', 'c-u14-girls.html')
LANG = opt('--lang', 'ar')
S = {
 'ar': dict(dir='rtl', h=('<th>#</th><th>اللاعبة</th><th>قميص</th><th>لعب</th><th>دقايق</th><th>نقاط</th>'
                          '<th>ريباوند</th><th>أسيست</th><th>ستيل</th><th>بلوك</th><th>تسجيل</th>'
                          '<th>تصويب ٪</th><th>EF</th><th>الترتيب</th>'),
            players='لاعبة', teams='فريق', each='كل فريق في جدوله · ', byteam=' داخل فريقها',
            src='المصدر: ', comp='صفحة البطولة', upd='آخر تحديث: ٢٢ ديسمبر ٢٠٢٦'),
 'en': dict(dir='ltr', h=('<th>#</th><th>Player</th><th>Shirt</th><th>GP</th><th>Min</th><th>Pts</th>'
                          '<th>Reb</th><th>Ast</th><th>Stl</th><th>Blk</th><th>FG</th>'
                          '<th>FG%</th><th>EF</th><th>Rank</th>'),
            players='players', teams='teams', each='each team in its own table · ', byteam=' inside the team',
            src='Source: ', comp='competition page', upd='Last updated: 22 December 2026'),
}[LANG]
E = html.escape

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
APPLY = '--apply' in sys.argv

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#FFF7EC;color:#1B2A41;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;line-height:1.5}
main{max-width:840px;margin:0 auto;padding:14px 12px 28px}
.hero{background:linear-gradient(135deg,#16233a,#2b4266);color:#FFF4E8;border-radius:16px;padding:16px 14px}
.hero h1{font-size:19px;margin:0 0 6px;line-height:1.45}
.hero p{margin:0;font-size:13px;opacity:.92}
.wrap{margin-top:12px;background:#fff;border:1px solid #e5d5c2;border-radius:14px;overflow:hidden}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:700px}
th,td{padding:8px 6px;text-align:center;white-space:nowrap;border-bottom:1px solid #f0e6d8}
thead th{background:#16233a;color:#FFF4E8;font-weight:600;font-size:11.5px}
tbody tr:nth-child(even){background:#FDF8F1}
td.nm{text-align:right;font-weight:600}
td.rk{color:#8a7a66;font-size:11px}
td.hi{font-weight:700;color:#B23A2E}
td.ef{font-weight:800;color:#1f6b3a}
td.mins,td.fg{color:#5b6b7f}
.tm{font-size:16px;margin:18px 0 6px;padding:8px 12px;background:#16233a;color:#FFF4E8;border-radius:10px}
.tm span{font-size:12px;font-weight:400;opacity:.85}
.src{margin-top:12px;font-size:12px;color:#6b7280;line-height:1.8}
.src a{color:#B23A2E}
@media(max-width:420px){.hero h1{font-size:17px}table{font-size:12px}th,td{padding:7px 5px}}
"""


def pct(m, a):
    return ('%.1f' % (100.0 * m / a)) if a else '0.0'


def team_rows(c, tid):
    return c.execute("""select p.id, r.jersey_raw, p.full_name_ar, s.gp, s.minutes, s.fgm, s.fga,
                               s.trb, s.ast, s.st, s.blk, s.pts, s.ef
                        from rosters r join players p on p.id=r.player_id
                        join player_season_stats s on s.player_id=r.player_id
                             and s.team_id=r.team_id and s.tournament_id=r.tournament_id
                        where r.team_id=? and r.tournament_id=?
                        order by s.ef desc, s.pts desc""", (tid, TOURNAMENT_ID)).fetchall()


def teams():
    """The tournament's teams, each with its own players.

    Owner request via Main (22 Dec 2026): «احصائيات اللاعيبة مكتوبة في فرقها، كل لاعب مكتوب في
    الفريق بتاعه» — one section per team instead of one mixed table.

    A team is only rendered when EVERY one of its players carries a consent record for this
    tournament: these are under-14 girls, and minor_names_guard.py fails the build if a name
    without consent reaches a public file. A team without consent is left out completely (no
    masked rows, no placeholder text on the page).
    """
    c = sqlite3.connect(DB)
    consented = set(r[0] for r in c.execute(
        "select player_id from player_name_consent where tournament_id=?", (TOURNAMENT_ID,)))
    out = []
    for tid, tname, tslug in c.execute("""select t.id, CASE WHEN ?='en' THEN coalesce(nullif(t.name_en,''), t.name_ar) ELSE t.name_ar END, t.slug from teams t
                                          where t.id in (select distinct team_id from player_season_stats
                                                         where tournament_id=?)""", (LANG, TOURNAMENT_ID)).fetchall():
        rs = team_rows(c, tid)
        if not rs:
            continue
        if any(r[0] not in consented for r in rs):
            print('skip team %s: player names not consented for this tournament' % (tname,))
            continue
        out.append((tname, tslug, rs))
    # best team first: the section order follows the best EF in each team
    out.sort(key=lambda t: -max(int(r[-1] or 0) for r in t[2]))
    return out


def table(rs):
    out = []
    for i, (pid, jraw, name, gp, mins, fgm, fga, trb, ast, st, blk, pts, ef) in enumerate(rs, 1):
        g = lambda v: int(v or 0)
        out.append('<tr><td class="rk">%d</td><td class="nm">%s</td><td>%s</td><td>%s</td>'
                   '<td class="mins">%s</td><td class="hi">%d</td><td>%d</td><td>%d</td>'
                   '<td>%d</td><td>%d</td><td class="fg">%d/%d</td><td>%s</td>'
                   '<td class="ef">%d</td><td class="rk">%d</td></tr>' % (
                       i, E(name), E(str(jraw or '')), E(str(g(gp))), E(mins or ''),
                       g(pts), g(trb), g(ast), g(st), g(blk), g(fgm), g(fga),
                       pct(g(fgm), g(fga)), g(ef), i))   # last column: rank by EF inside the team
    head = S['h']
    return ('<div class="wrap"><div class="scroll"><table><thead><tr>' + head +
            '</tr></thead><tbody>' + ''.join(out) + '</tbody></table></div></div>')


def build(ts):
    nplayers = sum(len(t[2]) for t in ts)
    sections = []
    for tname, tslug, rs in ts:
        page = 't-%s.html' % (tslug or '')
        link = ('<a href="%s">%s</a>' % (E(page), E(tname))
                if tslug and os.path.exists(os.path.join(ROOT, 'p', page)) else E(tname))
        sections.append('<h2 class="tm">%s <span>%d %s</span></h2>' % (link, len(rs), S['players']))
        sections.append(table(rs))
    return ''.join([
        '<!DOCTYPE html><html dir="', S['dir'], '" lang="', LANG, '"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>', E(TITLE), ' | Egy Basketball</title>',
        '<meta name="description" content="', E(DESC), '">',
        '<link rel="canonical" href="', URL, '">',
        '<meta property="og:type" content="article">',
        '<meta property="og:title" content="', E(TITLE), '">',
        '<meta property="og:description" content="', E(DESC), '">',
        '<meta property="og:url" content="', URL, '">',
        '<meta property="og:locale" content="ar_EG">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="', E(TITLE), '">',
        '<meta name="twitter:description" content="', E(DESC), '">',
        '<style>', CSS, '</style></head><body><main>',
        '<div class="hero"><h1>', E(TITLE), '</h1>',
        '<p>', (E(str(len(ts))) + ' ' + S['teams'] + ' · ') if len(ts) > 1 else '',
        E(str(nplayers)), ' ', S['players'], ' · ',
        (S['each'] if len(ts) > 1 else ''),
        'ranked by efficiency (EF)' if LANG == 'en' else 'مرتّبة بالكفاءة (EF)', S['byteam'], '</p></div>',
        ''.join(sections),
        '<p class="src">', S['src'], E(SOURCE_NOTE),
        '<br>', S['upd'], ' · <a href="', E(COMP_LINK), '">', S['comp'], '</a></p>',
        '</main></body></html>'])


def main():
    ts = teams()
    if not ts:
        print('no teams')
        return
    page = build(ts)
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(page)
    print('%s: %d teams, %d players %s' % (PAGE, len(ts), sum(len(t[2]) for t in ts),
                                           'written' if APPLY else 'ready (dry)'))


if __name__ == '__main__':
    main()
