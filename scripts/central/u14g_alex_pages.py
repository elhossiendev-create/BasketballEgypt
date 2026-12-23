#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحات لاعبات ناشئات ١٤ إسكندرية (عربي/إنجليزي) + ربطها بصفحات إحصائيات الفرق.

Owner via Main (23 Dec 2026): «اربطهم بصفحات اللاعبات (اعمل صفحة لأي لاعبة جديدة)».
Numbers come from player_season_stats (aggregated from the official FIBA box scores by
agg_box_to_season.py); nothing is invented.

Usage: u14g_alex_pages.py ROOT [--apply]
"""
import html, os, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('/') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TOUR = 4
KEYS = {33: ('sporting', 'سبورتنج أ', 'Sporting A', 'sporting-a'),
        38: ('gaish', 'الجيش أ', 'El Gaish A', 'gaish-a'),
        39: ('smouha', 'سموحة أ', 'Smouha A', 'smouha-a'),
        44: ('ittihad', 'الاتحاد السكندري أ', 'Ittihad Alexandria A', 'ittihad-a')}
E = html.escape
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

CSS = ("body{margin:0;background:#FFF7EC;color:#1B2A41;font-family:system-ui,-apple-system,Tahoma,sans-serif;line-height:1.6}"
       "main{max-width:640px;margin:0 auto;padding:16px 14px 30px}.hero{background:linear-gradient(135deg,#16233a,#2b4266);"
       "color:#FFF4E8;border-radius:16px;padding:18px 16px}.hero h1{margin:0 0 6px;font-size:20px}.hero p{margin:0;font-size:13px;opacity:.9}"
       ".card{margin-top:14px;background:#fff;border:1px solid #e5d5c2;border-radius:14px;padding:14px}"
       "table{width:100%;border-collapse:collapse;font-size:14px}td{padding:7px 4px;border-bottom:1px solid #f0e6d8}"
       "td:first-child{color:#6b7280}td:last-child{font-weight:700;text-align:left}"
       ".src{margin-top:12px;font-size:12px;color:#6b7280}.src a{color:#B23A2E}")


def page(pid, jraw, name_ar, name_en, team_ar, team_en, key, stats, lang, tid=0, fname=None):
    name = name_en if lang == 'en' else name_ar
    team = team_en if lang == 'en' else team_ar
    fn = fname or (('en-player-%s-u14g-%s.html' if lang == 'en' else 'player-%s-u14g-%s.html') % (key, (jraw or '0')))
    stats_page = ('en-%s-u14g-finals-stats.html' if lang == 'en' else '%s-u14g-finals-stats.html') % key
    team_page = 'en-t-tm-%05d.html' if lang == 'en' else 't-tm-%05d.html'
    rows = [('GP' if lang == 'en' else 'مباريات', stats['gp']),
            ('PTS' if lang == 'en' else 'نقاط', stats['pts']),
            ('REB' if lang == 'en' else 'ريباوند', stats['trb']),
            ('AST' if lang == 'en' else 'أسيست', stats['ast']),
            ('STL' if lang == 'en' else 'ستيل', stats['st']),
            ('BLK' if lang == 'en' else 'بلوك', stats['blk']),
            ('EF', stats['ef']),
            ('EF/G' if lang == 'en' else 'EF/ماتش', '%.1f' % (stats['ef'] / max(1, stats['gp'])))]
    title = ('%s — %s U14 Girls 2026/27 stats | Egy Basketball' % (name, team)) if lang == 'en' \
        else ('%s — %s ناشئات تحت ١٤ ٢٠٢٦/٢٠٢٧ | إحصائيات | Egy Basketball' % (name, team))
    desc = ('%s (%s, U14 girls, Alexandria Zone 2026/27): games, points, rebounds, assists, steals, blocks and efficiency from the official FIBA box scores.' % (name, team)) if lang == 'en' \
        else ('%s — %s ناشئات تحت ١٤، منطقة الإسكندرية ٢٠٢٦/٢٠٢٧: مباريات ونقاط وريباوند وأسيست وستيل وبلوك وكفاءة من كشوف FIBA الرسمية.' % (name, team))
    body = ''.join([
        '<!DOCTYPE html><html dir="%s" lang="%s"><head><meta charset="utf-8">' % ('ltr' if lang == 'en' else 'rtl', lang),
        '<meta name="viewport" content="width=device-width, initial-scale=1"><title>', E(title), '</title>',
        '<meta name="description" content="', E(desc), '">',
        '<meta property="og:title" content="', E(name), '"><meta property="og:type" content="article">',
        '<style>', CSS, '</style></head><body><main>',
        '<div class="hero"><h1>', E(name), '</h1><p>', E(team), ' · ',
        ('U14 Girls · Alexandria Zone 2026/27' if lang == 'en' else 'ناشئات تحت ١٤ · منطقة الإسكندرية ٢٠٢٦/٢٠٢٧'), '</p></div>',
        '<div class="card"><table><tbody>',
        ''.join('<tr><td>%s</td><td>%s</td></tr>' % (E(str(k)), E(str(v))) for k, v in rows),
        '</tbody></table></div>',
        '<p class="src"><a href="', E(stats_page), '">',
        ('Team statistics page' if lang == 'en' else 'صفحة إحصائيات الفريق'), '</a> · <a href="',
        E(team_page % tid), '">', E(team), '</a></p>',
        '</main></body></html>'])
    return fn, body


def main():
    n = 0
    for tid, (key, tar, ten, tslug) in KEYS.items():
        rows = list(c.execute("""select r.jersey_raw jraw, p.id pid, p.full_name_ar ar, p.full_name_en en,
                s.gp, s.pts, s.trb, s.ast, s.st, s.blk, s.ef
            from rosters r join players p on p.id=r.player_id
            join player_season_stats s on s.player_id=r.player_id and s.team_id=r.team_id and s.tournament_id=r.tournament_id
            where r.team_id=? and r.tournament_id=? order by s.ef desc, s.pts desc, p.id""", (tid, TOUR)))
        used = set()
        for r in rows:
            base = (r['jraw'] or '0').replace('/', '-')
            stem = '%s-u14g-%s' % (key, base)
            fn_ar = 'player-%s.html' % stem
            if fn_ar in used:
                fn_ar = 'player-%s-%d.html' % (stem, r['pid'])
            used.add(fn_ar)
            for lang in ('ar', 'en'):
                fname = fn_ar if lang == 'ar' else 'en-' + fn_ar
                fn2, body = page(r['pid'], base, r['ar'], r['en'], tar, ten, key, dict(r), lang, tid, fname)
                path = os.path.join(ROOT, ('en/p/' if lang == 'en' else 'p/'), fn2)
                if APPLY:
                    open(path, 'w', encoding='utf8').write(body)
                n += 1
        print(key, len(rows), 'players')
    print('pages written:', n if APPLY else 0, '(dry)' if not APPLY else '')


if __name__ == '__main__':
    main()
