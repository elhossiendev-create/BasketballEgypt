#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة إحصائيات فريق بكامل أعمدة كشف لجنة الإحصاء (عربي/إنجليزي) — أرقام من الداتابيز، أسماء مربوطة بصفحات اللاعبين.

Owner via Main (23 Dec 2026): «صفحة إحصائيات عربي وإنجليزي لكل فريق بجداول اللاعبين
(GP, Min, FG, 3P, FT, OR, DR, TOT, AS, TO, ST, BS, PF, PTS, EF) + عمود الترتيب، وربط أسماء
اللاعبين بصفحاتهم». Same page family as gezira-u14g-finals-stats.html but with the full sheet columns.

Usage: stats_full_page.py ROOT --team ID --tournament ID --page p/<slug>.html --lang ar|en [--apply]
"""
import html, io, os, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
E = html.escape
args = sys.argv[1:]
def opt(n, d=None):
    return args[args.index(n) + 1] if n in args else d

ROOT = next((a for a in args if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in args
TEAM = int(opt('--team', 26))
TOUR = int(opt('--tournament', 3))
PAGE = opt('--page', 'p/zohour-u14g-finals-stats.html')
LANG = opt('--lang', 'ar')
TITLE = opt('--title', 'إحصائيات نهائيات منطقة القاهرة — الزهور ناشئات تحت ١٤ (٢٦/٢٧)')
DESC = opt('--desc', 'إحصائيات لاعبات الزهور في نهائيات منطقة القاهرة تحت ١٤ ٢٠٢٦/٢٠٢٧ — كل الأعمدة الرسمية: تسجيل، ثلاثيات، رميات حرة، ريباوند، أسيست، ستيل، بلوك، أخطاء، نقاط وكفاءة (EF) وترتيب اللاعبات.')
SOURCE = opt('--source', 'كشف لجنة الإحصاء بالاتحاد المصري لكرة السلة — نهائيات منطقة القاهرة تحت ١٤ بنات ٢٦/٢٧ (كشف الإجمالي). الأرقام كما وردت في الكشف الرسمي.')
COMP = opt('--comp', 'c-u14-girls.html')
MIN_GP = int(opt('--min-gp', 0))   # owner 23 Dec 2026 (latest): no games minimum — every player ranks by average EF per game, GP shown
URL = 'https://egybasketball.com/' + PAGE

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def players():
    rows = list(c.execute("""select r.jersey_raw, p.id pid, p.full_name_ar, p.full_name_en,
            s.gp, s.minutes, s.fgm, s.fga, s.p3m, s.p3a, s.ftm, s.fta, s.orb, s.drb, s.trb,
            s.ast, s.tov, s.st, s.blk, s.pf, s.pts, s.ef
        from rosters r join players p on p.id=r.player_id
        join player_season_stats s on s.player_id=r.player_id and s.team_id=r.team_id and s.tournament_id=r.tournament_id
        where r.team_id=? and r.tournament_id=?
        order by (cast(s.ef as real)/max(1,s.gp)) desc, s.ef desc, s.pts desc, p.id""", (TEAM, TOUR)))
    # player page link: the page family written by u14_finals_player_pages.py
    key = opt('--key', 'zohour')
    gen = 'g' if LANG == 'ar' else 'g'
    used = set()
    out = []
    for r in rows:
        base = ('en-player-%s-u14%s-%s' % (key, gen, (r['jersey_raw'] or '0').replace('/', '-'))) if LANG == 'en' \
            else ('player-%s-u14%s-%s' % (key, gen, (r['jersey_raw'] or '0').replace('/', '-')))
        ar_dir = 'en/p/' if LANG == 'en' else 'p/'
        cand = [base + '-%d.html' % r['pid'], base + '.html']
        link = None
        for cn in cand:
            if cn in used:
                continue
            if os.path.exists(os.path.join(ROOT, ar_dir, cn)):
                link = cn
                used.add(cn)
                break
        out.append((r, link))
    return out


HEADS = {
 'ar': ['#', 'اللاعبة', 'قميص', 'لعب', 'دقايق', 'FG', 'FG٪', '3P', '3P٪', 'FT', 'FT٪', 'OR', 'DR', 'TOT', 'AS', 'TO', 'ST', 'BS', 'PF', 'PTS', 'EF', 'EF/ماتش', 'الترتيب'],
 'en': ['#', 'Player', 'Shirt', 'GP', 'Min', 'FG', 'FG%', '3P', '3P%', 'FT', 'FT%', 'OR', 'DR', 'TOT', 'Ast', 'TO', 'Stl', 'Blk', 'PF', 'Pts', 'EF', 'EF/G', 'Rank'],
}


def pct(m, a):
    return ('%.1f' % (100.0 * (m or 0) / a)) if a else '0.0'


def table(rows):
    out = []
    for i, (r, link) in enumerate(rows, 1):
        g = lambda v: int(v or 0)
        name = r['full_name_en'] if (LANG == 'en' and r['full_name_en']) else r['full_name_ar']
        nm = ('<a href="%s">%s</a>' % (E(link), E(name)) if link else E(name))
        cells = [i, nm, E(str(r['jersey_raw'] or '')), g(r['gp']), E(r['minutes'] or ''),
                 '%d/%d' % (g(r['fgm']), g(r['fga'])), pct(r['fgm'], r['fga']),
                 '%d/%d' % (g(r['p3m']), g(r['p3a'])), pct(r['p3m'], r['p3a']),
                 '%d/%d' % (g(r['ftm']), g(r['fta'])), pct(r['ftm'], r['fta']),
                 g(r['orb']), g(r['drb']), g(r['trb']), g(r['ast']), g(r['tov']), g(r['st']),
                 g(r['blk']), g(r['pf']), g(r['pts']), g(r['ef']),
                 ('%.1f' % ((r['ef'] or 0) / max(1, g(r['gp'])))), i]
        cls = ['rk', 'nm', '', '', 'mins', 'fg', 'fg', 'fg', 'fg', 'fg', 'fg', '', '', '', '', '', '', '', '', 'hi', 'ef', 'ef', 'rk']
        out.append('<tr>' + ''.join('<td class="%s">%s</td>' % (cl, v) for cl, v in zip(cls, cells)) + '</tr>')
    return ('<div class="wrap"><div class="scroll"><table><thead><tr>' +
            ''.join('<th>%s</th>' % h for h in HEADS[LANG]) +
            '</tr></thead><tbody>' + ''.join(out) + '</tbody></table></div></div>')




TEAM_KEYS = {33: 'sporting', 38: 'gaish', 39: 'smouha', 44: 'ittihad'}


def tournament_top5(lang):
    """أفضل ٥ لاعبات في الدور النهائي كله (EF لكل مباراة) — الطلب (Main, 23 Dec 2026)."""
    rows = list(c.execute("""select p.id pid, p.full_name_ar ar, p.full_name_en en, s.team_id tid, s.gp, s.ef, s.pts, r.jersey_raw jraw
        from player_season_stats s join players p on p.id=s.player_id
        join rosters r on r.player_id=p.id and r.team_id=s.team_id and r.tournament_id=s.tournament_id
        where s.tournament_id=4 and s.gp>=? order by (cast(s.ef as real)/max(1,s.gp)) desc, s.ef desc, s.pts desc limit 5""", (MIN_GP,)))
    items = []
    for i, r in enumerate(rows, 1):
        key = TEAM_KEYS.get(r['tid'], 'team')
        base = '%s-u14g-%s' % (key, (r['jraw'] or '0').replace('/', '-'))
        fn = 'player-%s-%d.html' % (base, r['pid'])
        if not os.path.exists(os.path.join(ROOT, 'p', fn)):
            fn = 'player-%s.html' % base
        if lang == 'en':
            fn = 'en-' + fn
            if not os.path.exists(os.path.join(ROOT, 'en/p', fn)):
                fn = fn[3:]
        name = r['en'] if (lang == 'en' and r['en']) else r['ar']
        efpg = (r['ef'] or 0) / max(1, int(r['gp'] or 1))
        gp = int(r['gp'] or 0)
        gtxt = ('%d game%s' % (gp, '' if gp == 1 else 's')) if lang == 'en' else ('مباراة واحدة' if gp == 1 else ('مباراتين' if gp == 2 else '%d مباريات' % gp))
        link = ('<a href="%s">%s</a>' % (E(fn), E(name))) if os.path.exists(os.path.join(ROOT, 'p', fn if not lang == 'en' else 'en/p/' + fn)) else E(name)
        items.append('<li><b>%d. %s</b> — EF %d · %s %.1f <span style="color:#6b7280;font-size:12px">(%s)</span></li>'
                     % (i, link, int(r['ef'] or 0), ('EF/G' if lang == 'en' else 'EF/ماتش'), efpg, gtxt))
    head = 'Top 5 players in the final round (average EF per game)' if lang == 'en' else 'أفضل ٥ لاعبات في الدور النهائي (بمتوسط الكفاءة لكل مباراة)'
    note = (('Ranked by average EF per game (total EF ÷ games played); every player is included.'
             if MIN_GP <= 0 else 'Ranked by average EF per game; at least %d games to qualify.' % MIN_GP)
            if lang == 'en' else
            ('الترتيب بمتوسط الكفاءة لكل مباراة (مجموع EF ÷ عدد مبارياتها) لكل اللاعبات بدون حد أدنى للمباريات.'
             if MIN_GP <= 0 else 'الترتيب بمتوسط الكفاءة لكل مباراة، وأي لاعبة لعبت أقل من %d مباريات مش داخلة.' % MIN_GP))
    return ('<div class="t5"><h2>%s</h2><ol>%s</ol><p class="n5">%s</p></div>' % (head, ''.join(items), note))

def top5_block(rows, lang='ar'):
    """أفضل ٥ لاعبات بالـEF لكل مباراة — الطلب (Main, 23 Dec 2026): الترتيب بالمعدل مش بالإجمالي."""
    top = [r for r in rows if int(r[0]['gp'] or 0) >= MIN_GP][:5]
    items = []
    for i, (r, link) in enumerate(top, 1):
        efpg = (r['ef'] or 0) / max(1, int(r['gp'] or 1))
        name = r['full_name_en'] if (lang == 'en' and r['full_name_en']) else r['full_name_ar']
        nm = ('<a href="%s">%s</a>' % (E(link), E(name)) if link else E(name))
        gp = int(r['gp'] or 0)
        if lang == 'en':
            gtxt = '%d game%s' % (gp, '' if gp == 1 else 's')
        else:
            gtxt = 'مباراة واحدة' if gp == 1 else ('مباراتين' if gp == 2 else '%d مباريات' % gp)
        items.append('<li><b>%d. %s</b> — EF %d · %s %.1f <span style="color:#6b7280;font-size:12px">(%s)</span></li>'
                     % (i, nm, int(r['ef'] or 0), ('EF/G' if lang == 'en' else 'EF/ماتش'), efpg, gtxt))
    note = (('Ranked by average EF per game (total EF ÷ games played); every player is included.'
             if MIN_GP <= 0 else 'Ranked by average EF per game; a player needs at least %d games to qualify.' % MIN_GP)
            if lang == 'en' else
            ('الترتيب بمتوسط الكفاءة لكل مباراة (مجموع EF ÷ عدد مبارياتها) لكل اللاعبات بدون حد أدنى للمباريات.'
             if MIN_GP <= 0 else 'الترتيب بمتوسط الكفاءة لكل مباراة (مجموع EF ÷ عدد مبارياتها)، وأي لاعبة لعبت أقل من %d مباريات مش داخلة في الترتيب.' % MIN_GP))
    head = 'Top 5 by average efficiency per game (EF/G)' if lang == 'en' else 'أفضل ٥ لاعبات بمتوسط الكفاءة لكل مباراة (EF/ماتش)'
    return ('<div class="t5"><h2>%s</h2><ol>%s</ol><p class="n5">%s</p></div>'
            % (head, ''.join(items), note))

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#FFF7EC;color:#1B2A41;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;line-height:1.5}
main{max-width:980px;margin:0 auto;padding:14px 12px 28px}
.hero{background:linear-gradient(135deg,#16233a,#2b4266);color:#FFF4E8;border-radius:16px;padding:16px 14px}
.hero h1{font-size:19px;margin:0 0 6px;line-height:1.45}
.hero p{margin:0;font-size:13px;opacity:.92}
.wrap{margin-top:12px;background:#fff;border:1px solid #e5d5c2;border-radius:14px;overflow:hidden}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:1000px}
th,td{padding:8px 6px;text-align:center;white-space:nowrap;border-bottom:1px solid #f0e6d8}
thead th{background:#16233a;color:#FFF4E8;font-weight:600;font-size:11.5px}
tbody tr:nth-child(even){background:#FDF8F1}
td.nm{text-align:right;font-weight:600}
td.nm a{color:#1B2A41;text-decoration:none}
td.rk{color:#8a7a66;font-size:11px}
td.hi{font-weight:700;color:#B23A2E}
td.ef{font-weight:800;color:#1f6b3a}
td.mins,td.fg{color:#5b6b7f}
.src{margin-top:12px;font-size:12px;color:#6b7280;line-height:1.8}
.src a{color:#B23A2E}
.tm{font-size:16px;margin:16px 0 6px;padding:8px 12px;background:#16233a;color:#FFF4E8;border-radius:10px}
.tm span{font-size:12px;font-weight:400;opacity:.85}
.t5{margin-top:12px;background:#fff;border:2px solid #E8590C;border-radius:14px;padding:12px 14px}
.t5 h2{font-size:16px;margin:0 0 8px;color:#1B2A41}
.t5 ol{margin:0;padding-inline-start:22px}
.t5 li{margin:4px 0;font-size:14px}
.t5 .n5{margin:8px 0 0;font-size:12px;color:#6b7280}
@media(max-width:420px){.hero h1{font-size:17px}table{font-size:12px}th,td{padding:7px 5px}}
"""


def main():
    rows = players()
    tname = c.execute("select case when ?='en' then coalesce(nullif(name_en,''),name_ar) else name_ar end from teams where id=?", (LANG, TEAM)).fetchone()[0]
    team_page = 't-tm-%05d.html' % TEAM
    link = '<a href="%s">%s</a>' % (E(team_page), E(tname)) if os.path.exists(os.path.join(ROOT, 'p', team_page)) else E(tname)
    head = ('<div class="hero"><h1>%s</h1><p>%s · %d %s · %s</p></div>' % (
        E(TITLE), link, len(rows), ('players' if LANG == 'en' else 'لاعبة'),
        ('ranked by average efficiency per game (EF/G)' if LANG == 'en' else 'مرتّبة بمتوسط الكفاءة لكل مباراة (EF/ماتش)')))
    src = ('<p class="src">%s%s<br>%s · <a href="%s">%s</a></p>' % (
        ('Source: ' if LANG == 'en' else 'المصدر: '), E(SOURCE),
        ('Last updated: 23 December 2026' if LANG == 'en' else 'آخر تحديث: ٢٣ ديسمبر ٢٠٢٦'),
        E(COMP), ('competition page' if LANG == 'en' else 'صفحة البطولة')))
    page = ''.join([
        '<!DOCTYPE html><html dir="', ('ltr' if LANG == 'en' else 'rtl'), '" lang="', LANG, '"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>', E(TITLE), ' | Egy Basketball</title>',
        '<meta name="description" content="', E(DESC), '">',
        '<link rel="canonical" href="', URL, '">',
        '<meta property="og:type" content="article"><meta property="og:title" content="', E(TITLE), '">',
        '<meta property="og:description" content="', E(DESC), '"><meta property="og:url" content="', URL, '">',
        '<meta property="og:locale" content="', ('en_US' if LANG == 'en' else 'ar_EG'), '">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<style>', CSS, '</style></head><body><main>', head, (tournament_top5(LANG) if '--top5-tournament' in args else top5_block(rows, LANG)), table(rows), src, '</main></body></html>'])
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(page)
    print('%s: %d players, %d linked %s' % (PAGE, len(rows), sum(1 for _, l in rows if l), 'written' if APPLY else 'dry'))


if __name__ == '__main__':
    main()
