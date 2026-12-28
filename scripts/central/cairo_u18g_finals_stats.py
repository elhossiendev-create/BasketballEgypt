# -*- coding: utf-8 -*-
"""Player statistics page for the Cairo U18 girls finals (2026/27) — Arabic + English.

Data: the owner's computed CSV of all 63 players in the four final teams
(/downloads/u18g_finals_stats_all4-6dd1e2a4.csv) plus the official EBF sheets' shooting splits
for Al Ahly and Gezira (Totals), which the CSV does not carry. Every number is copied, never
recomputed, except the site rating, which is the sheet's own rule: EF × 40 ÷ total minutes.

Players who played fewer than 4 games, or fewer than 10 minutes a match, go to a separate
«خارج الترتيب» table instead of the team table; the owner asked for Sedra Haytham (3 games) to be
marked «3 games only».

Usage: cairo_u18g_finals_stats.py [ROOT]
"""
import csv
import html
import io
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
CSV = os.path.join(ROOT, 'data/u18g-finals-stats-2026-27.csv')
SITE = 'https://egybasketball.com'
AR = 'cairo-u18g-finals-stats.html'
EN = 'en-cairo-u18g-finals-stats.html'
E = html.escape

TEAM_AR = {
    'Al Ahly U18 Girls': ('الأهلي', 't-al-ahly.html'),
    'El Gezira U18 Girls': ('الجزيرة', 't-tm-00006.html'),
    'Heliopolis U18 Girls': ('هليوبوليس', 't-tm-00011.html'),
    'Misr Petroleum U18 Girls': ('مصر للبترول', 't-tm-00017.html'),
}
TEAM_EN = {
    'Al Ahly U18 Girls': 'Al Ahly',
    'El Gezira U18 Girls': 'El Gezira',
    'Heliopolis U18 Girls': 'Heliopolis',
    'Misr Petroleum U18 Girls': 'Misr Petroleum',
}

# Shooting splits from the official Totals sheets (FG, 3P, FT), keyed by (team, player).
SHOOTING = {
    ('Al Ahly U18 Girls', 'Kenda Walid'): ('14/20', '0/0', '0/1'),
    ('Al Ahly U18 Girls', 'Sara Saleh'): ('15/51', '11/36', '17/28'),
    ('Al Ahly U18 Girls', 'Zeina Wael'): ('0/5', '0/5', '0/2'),
    ('Al Ahly U18 Girls', 'Kenzy Mokhtar'): ('6/24', '0/10', '4/6'),
    ('Al Ahly U18 Girls', 'Habiba Mahmoud'): ('15/32', '4/13', '6/8'),
    ('Al Ahly U18 Girls', 'Jouri Nezar'): ('34/61', '2/10', '20/30'),
    ('Al Ahly U18 Girls', 'GANNA OSAMA'): ('2/4', '0/2', '0/0'),
    ('Al Ahly U18 Girls', 'Hana Shokry'): ('4/10', '1/3', '2/4'),
    ('Al Ahly U18 Girls', 'Hala Motaz'): ('8/25', '1/2', '3/5'),
    ('Al Ahly U18 Girls', 'Hanin Hani'): ('0/2', '0/1', '0/0'),
    ('Al Ahly U18 Girls', 'Hanin Hany'): ('2/9', '2/2', '3/4'),
    ('Al Ahly U18 Girls', 'Aliaa Hassan'): ('7/20', '3/7', '4/9'),
    ('Al Ahly U18 Girls', 'Leila Hossam'): ('40/94', '18/56', '17/22'),
    ('Al Ahly U18 Girls', 'Alin Mohamed'): ('5/20', '1/10', '5/8'),
    ('Al Ahly U18 Girls', 'Hana Antar'): ('2/4', '0/0', '0/2'),
    ('Al Ahly U18 Girls', 'Sedra Haytham'): ('17/29', '0/1', '6/12'),
    ('El Gezira U18 Girls', 'Hala Ashraf'): ('7/36', '3/18', '11/19'),
    ('El Gezira U18 Girls', 'Farida Sherif'): ('2/5', '1/3', '1/4'),
    ('El Gezira U18 Girls', 'Hana Ammar'): ('0/0', '0/0', '0/0'),
    ('El Gezira U18 Girls', 'Alma Ahmed'): ('10/50', '6/28', '4/10'),
    ('El Gezira U18 Girls', 'Talia Genedy'): ('2/5', '0/1', '0/2'),
    ('El Gezira U18 Girls', 'Galila Hassan'): ('0/0', '0/0', '0/0'),
    ('El Gezira U18 Girls', 'Dana Genedy'): ('38/95', '8/44', '20/28'),
    ('El Gezira U18 Girls', 'Basma AbdelHamed'): ('7/18', '1/4', '6/8'),
    ('El Gezira U18 Girls', 'Karma Badr'): ('1/3', '0/0', '3/4'),
    ('El Gezira U18 Girls', 'FATEMA HASSAN'): ('3/7', '1/3', '3/4'),
    ('El Gezira U18 Girls', 'Fatima Hatem'): ('6/24', '2/12', '2/12'),
    ('El Gezira U18 Girls', 'Lama Tarek'): ('35/94', '14/36', '26/33'),
    ('El Gezira U18 Girls', 'Rodaina Amr'): ('1/5', '0/0', '0/0'),
    ('El Gezira U18 Girls', 'Nada Haleem'): ('28/60', '1/9', '7/19'),
    ('El Gezira U18 Girls', 'Hana Taher'): ('0/0', '0/0', '0/0'),
    ('Heliopolis U18 Girls', 'Amina Kareem'): ('6/34', '1/13', '7/16'),
    ('Heliopolis U18 Girls', 'Laila Khaled'): ('15/41', '0/0', '20/26'),
    ('Heliopolis U18 Girls', 'Julia Ramy'): ('0/0', '0/0', '0/0'),
    ('Heliopolis U18 Girls', 'Noureen Eslam'): ('1/1', '0/0', '0/2'),
    ('Heliopolis U18 Girls', 'Talia Moanes'): ('6/21', '1/4', '0/2'),
    ('Heliopolis U18 Girls', 'Leia Waleed'): ('5/23', '3/12', '6/10'),
    ('Heliopolis U18 Girls', 'Ola Omar'): ('7/19', '0/0', '6/13'),
    ('Heliopolis U18 Girls', 'Talia Ahmed'): ('11/45', '2/18', '15/28'),
    ('Heliopolis U18 Girls', 'Habiba Basel'): ('34/103', '17/69', '10/14'),
    ('Heliopolis U18 Girls', 'Lena AbdelHady'): ('2/18', '1/6', '4/12'),
    ('Heliopolis U18 Girls', 'Laila Sherif'): ('0/13', '0/3', '10/12'),
    ('Heliopolis U18 Girls', 'Batol Nedal'): ('0/2', '0/1', '0/0'),
    ('Heliopolis U18 Girls', 'Cilina Gourge'): ('0/0', '0/0', '0/0'),
    ('Heliopolis U18 Girls', 'Dana Ahmed'): ('3/12', '2/7', '4/6'),
    ('Heliopolis U18 Girls', 'HANNA AMR'): ('0/1', '0/0', '0/0'),
    ('Heliopolis U18 Girls', 'Salma Omar'): ('0/2', '0/2', '1/2'),
    ('Heliopolis U18 Girls', 'Sherifa Khaled'): ('0/0', '0/0', '0/0'),
    ('Heliopolis U18 Girls', 'Gana Ahmed'): ('9/20', '1/3', '2/4'),
    ('Misr Petroleum U18 Girls', 'MAI IBRAHEM'): ('0/6', '0/5', '0/0'),
    ('Misr Petroleum U18 Girls', 'Shaza Sameh'): ('23/66', '12/44', '15/19'),
    ('Misr Petroleum U18 Girls', 'Retag Mohamed'): ('6/25', '3/9', '4/6'),
    ('Misr Petroleum U18 Girls', 'Mounira Hossam'): ('0/0', '0/0', '0/0'),
    ('Misr Petroleum U18 Girls', 'Sara AboBakr'): ('13/41', '6/22', '7/18'),
    ('Misr Petroleum U18 Girls', 'Lara Amr'): ('0/0', '0/0', '0/0'),
    ('Misr Petroleum U18 Girls', 'Lareen Hamza'): ('0/2', '0/0', '0/0'),
    ('Misr Petroleum U18 Girls', 'Farah Ahmed'): ('0/3', '0/1', '0/0'),
    ('Misr Petroleum U18 Girls', 'Rokaya Gamal'): ('7/52', '3/21', '7/16'),
    ('Misr Petroleum U18 Girls', 'Farida Yasser'): ('2/7', '0/0', '2/4'),
    ('Misr Petroleum U18 Girls', 'Habiba Gamal'): ('42/100', '12/42', '51/69'),
    ('Misr Petroleum U18 Girls', 'Mariam Wael'): ('5/36', '0/11', '13/21'),
    ('Misr Petroleum U18 Girls', 'Mariam Osama'): ('2/18', '1/9', '5/14'),
    ('Misr Petroleum U18 Girls', 'Jana Sameh'): ('10/36', '3/15', '11/18'),
}


ANCHOR = {
    'Al Ahly U18 Girls': 'ahly',
    'El Gezira U18 Girls': 'gezira',
    'Heliopolis U18 Girls': 'heliopolis',
    'Misr Petroleum U18 Girls': 'misr-petroleum',
}
ORDER = ['Al Ahly U18 Girls', 'El Gezira U18 Girls', 'Heliopolis U18 Girls', 'Misr Petroleum U18 Girls']


def load():
    rows = list(csv.DictReader(io.open(CSV, encoding='utf8')))
    for r in rows:
        r['gp'] = int(r['gp'])
        for k in ('pts', 'reb', 'ast', 'stl', 'blk', 'ef'):
            r[k] = int(r[k])
        r['rating'] = float(r['rating_per40'])
        r['mpg'] = float(r['min_per_game'])
        r['efpg'] = (r['ef'] / r['gp']) if r['gp'] else 0.0   # EF / مباراة — أساس الترتيب (قرار المالك ٢٨/١٢)
        r['ok'] = r['qualifies'] == 'True'
    return rows


def reason(r):
    if r['gp'] < 4:
        return '3 games only' if r['gp'] == 3 else '%d games only' % r['gp']
    return 'under 10 min a game'


def table(rows, lang):
    head = (['#', 'اللاعبة', 'EF / مباراة', 'لعب', 'دقايق', 'نقاط', 'ريباوند', 'أسيست', 'ستيل', 'بلوك',
             'FG', '3P', 'FT', 'تقييم/٤٠ دقيقة', 'EF'] if lang == 'ar' else
            ['#', 'Player', 'EF / game', 'GP', 'MIN', 'PTS', 'REB', 'AST', 'STL', 'BLK', 'FG', '3P', 'FT',
             'Rating/40', 'EF'])
    out = ['<div class="scroll"><table><thead><tr>' + ''.join('<th>%s</th>' % E(h) for h in head) +
           '</tr></thead><tbody>']
    for i, r in enumerate(rows, 1):
        shoot = SHOOTING.get((r['team'], r['player']))
        cells = ['<td class="rk">%d</td>' % i, '<td class="nm">%s</td>' % E(r['player']),
                 '<td class="efpg">%.1f</td>' % r['efpg'],
                 '<td>%d</td>' % r['gp'], '<td class="mins">%s</td>' % E(r['minutes']),
                 '<td class="hi">%d</td>' % r['pts'], '<td>%d</td>' % r['reb'], '<td>%d</td>' % r['ast'],
                 '<td>%d</td>' % r['stl'], '<td>%d</td>' % r['blk']]
        cells += ['<td class="fg">%s</td>' % E(x) for x in (shoot or ('0/0', '0/0', '0/0'))]
        cells += ['<td class="efg">%.1f</td>' % r['rating'], '<td class="ef">%d</td>' % r['ef']]
        out.append('<tr>' + ''.join(cells) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def out_table(rows, lang):
    head = (['اللاعبة', 'الفريق', 'لعب', 'دقايق/ماتش', 'نقاط', 'EF', 'ملاحظة'] if lang == 'ar' else
            ['Player', 'Team', 'GP', 'MIN/game', 'PTS', 'EF', 'Note'])
    out = ['<div class="scroll"><table><thead><tr>' + ''.join('<th>%s</th>' % E(h) for h in head) +
           '</tr></thead><tbody>']
    for r in rows:
        note = '3 games only' if r['gp'] == 3 else (
            '%d games' % r['gp'] if r['gp'] < 4 else 'under 10 min a game')
        team = TEAM_AR[r['team']][0] if lang == 'ar' else TEAM_EN[r['team']]
        out.append('<tr><td class="nm">%s</td><td>%s</td><td>%d</td><td>%.1f</td><td>%d</td><td>%d</td>'
                   '<td class="nt">%s</td></tr>'
                   % (E(r['player']), E(team), r['gp'], r['mpg'], r['pts'], r['ef'], E(note)))
    out.append('</tbody></table></div>')
    return ''.join(out)


STYLE = ('<style data-stats="1">.wrap{margin:0 0 18px}.scroll{overflow-x:auto}'
         'table{width:100%;border-collapse:collapse;font-size:14px}'
         'th,td{border-bottom:1px solid #eee;padding:6px 8px;text-align:center;white-space:nowrap}'
         'th{background:#1B2A41;color:#fff;font-weight:700}'
         'td.nm{text-align:right;font-weight:700;color:#1B2A41}td.rk{color:#666}'
         'td.hi{font-weight:800;color:#E8590C}td.efg{font-weight:800}'
         'h2.tm{margin:18px 0 8px;font-size:19px;color:#1B2A41}h2.tm span{font-size:14px;color:#666;font-weight:400}'
         '</style>')


def build(lang, rows):
    by = {t: [r for r in rows if r['team'] == t] for t in ORDER}
    for t in by:
        by[t].sort(key=lambda r: (-r['efpg'], -r['rating'], -r['ef']))
    qual = sum(1 for r in rows if r['ok'])
    if lang == 'ar':
        title = 'إحصائيات نهائيات منطقة القاهرة — ناشئات تحت ١٨ (٢٦/٢٧) | Egy Basketball'
        h1 = 'إحصائيات نهائيات منطقة القاهرة — ناشئات تحت ١٨ (٢٦/٢٧)'
        desc = ('إحصائيات لاعبات نهائيات منطقة القاهرة لكرة السلة ناشئات تحت ١٨ موسم ٢٠٢٦/٢٠٢٧: '
                '٤ فرق و٦٣ لاعبة، جدول لكل فريق مرتّب بـEF لكل مباراة، بالنقاط والريباوند والأسيست '
                'والستيل والبلوك والتصويب، من الكشوف الرسمية.')
        lead = ('٤ فرق · ٦٣ لاعبة · كل فريق في جدوله · الترتيب بـEF لكل مباراة (Average per Match) '
                'تنازليًا، وتقييم الموقع لكل ٤٠ دقيقة (EF × ٤٠ ÷ الدقايق الكلية) عمود إضافي للمعلومة. '
                'الأرقام من كشوف لجنة الإحصاء الرسمية.')
    else:
        title = 'Cairo U18 girls finals statistics (26/27) | Egy Basketball'
        h1 = 'Cairo U18 girls finals statistics (26/27)'
        desc = ('Player statistics for the Cairo region U18 girls basketball finals 2026/2027: four teams, '
                '63 players, a table per team ranked by EF per game, with points, rebounds, assists, steals, '
                'blocks and shooting, from the official score sheets.')
        lead = ('4 teams · 63 players · one table per team · ranked by EF per game (average per match), '
                'highest first; the site rating per 40 minutes (EF × 40 ÷ total minutes) stays as an extra '
                'column. Numbers come from the official statistics committee sheets.')
    body = ['<div class="hero"><h1>%s</h1><p>%s</p></div>' % (E(h1), E(lead))]
    for t in ORDER:
        name = TEAM_AR[t] if lang == 'ar' else (TEAM_EN[t], None)
        if lang == 'ar':
            nm, href = TEAM_AR[t]
            head = ('<h2 class="tm" id="%s"><a href="%s">%s</a> <span>%d لاعبة</span></h2>'
                    % (ANCHOR[t], href, E(nm), len(by[t])))
        else:
            head = ('<h2 class="tm" id="%s">%s <span>%d players</span></h2>'
                    % (ANCHOR[t], E(TEAM_EN[t]), len(by[t])))
        body.append(head + '<div class="wrap">' + table(by[t], lang) + '</div>')
    canon = '%s/%s/%s' % (SITE, 'p' if lang == 'ar' else 'en/p', AR if lang == 'ar' else EN)
    other = '%s/%s/%s' % (SITE, 'en/p' if lang == 'ar' else 'p', EN if lang == 'ar' else AR)
    ld = {"@context": "https://schema.org", "@type": "Dataset",
          "name": h1, "description": desc, "url": canon, "inLanguage": lang,
          "isAccessibleForFree": True,
          "creator": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}}
    shell = io.open(os.path.join(ROOT, 'p/gezira-u14g-finals-stats.html'), encoding='utf8').read()
    head_end = shell.index('</head>')
    head_html = shell[:head_end]
    head_html = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), head_html, flags=re.S)
    head_html = re.sub(r'<meta name="description" content="[^"]*"',
                       '<meta name="description" content="%s"' % E(desc), head_html)
    head_html = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % canon, head_html)
    for prop, val in (('og:title', title), ('og:description', desc), ('og:url', canon)):
        head_html = re.sub(r'<meta property="%s" content="[^"]*"' % prop,
                           '<meta property="%s" content="%s"' % (prop, E(val)), head_html)
    head_html = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', head_html)
    alt = ('<link rel="alternate" hreflang="ar" href="%s/p/%s"/>'
           '<link rel="alternate" hreflang="en" href="%s/en/p/%s"/>'
           '<link rel="alternate" hreflang="x-default" href="%s/p/%s"/>' % (SITE, AR, SITE, EN, SITE, AR))
    head_html += alt + STYLE + '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False)
    tail = shell[head_end:]
    body_start = tail.index('<main>') + len('<main>')
    body_end = tail.index('<div class="nsh"') if '<div class="nsh"' in tail else tail.rindex('<script>')
    page = head_html + '</head>' + tail[:body_start] + ''.join(body) + tail[body_end:]
    path = os.path.join(ROOT, 'p' if lang == 'ar' else 'en/p', AR if lang == 'ar' else EN)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='utf8').write(page)
    print('wrote', path, len(page), 'qualified', qual)


if __name__ == '__main__':
    rows = load()
    build('ar', rows)
    build('en', rows)
