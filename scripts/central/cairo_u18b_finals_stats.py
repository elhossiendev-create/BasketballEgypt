# -*- coding: utf-8 -*-
"""Player statistics pages for the Cairo U18 boys finals (2026/27) — Arabic + English + database.

Data: the four official statistics-committee sheets the owner sent on 28 Dec 2026 (Ahly Totals and
Average per Match, Gezira Totals and Average per Match), transcribed into
data/u18b-finals-stats-2026-27.csv. Every number is copied from the sheets, never recomputed; the
transcription is checked against the sheets' own arithmetic (PTS = 2×FGM + 3PM + FTM, EF from the
committee formula, ORB + DRB = TRB) before anything is written.

Ranking rule (owner, 28 Dec 2026): EF per match (Average per Match), descending, EF / game is the
first column after the name; no exclusions, no badges, no separate table — every player of the team
sits in the one team table.

Teams with no sheet are left out; a missing sheet is simply absent.

Usage: cairo_u18b_finals_stats.py [ROOT]
"""
import csv
import html
import io
import json
import os
import re
import sqlite3
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
CSV = os.path.join(ROOT, 'data/u18b-finals-stats-2026-27.csv')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
AR = 'cairo-u18b-finals-stats.html'
EN = 'en-cairo-u18b-finals-stats.html'
E = html.escape
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR_DIGITS)
SOURCE = ('شيت لجنة الإحصاء الرسمي: نهائيات منطقة القاهرة تحت ١٨ أولاد ٢٦/٢٧ '
          '(نسخة الإجمالي + المتوسط لكل مباراة) — أرسله المستخدم ٢٨ ديسمبر ٢٠٢٦')

ORDER = ['Ahly U18 Boys', 'El Gezira U18 Boys', 'WE U18 Boys', 'Zohour U18 Boys']
TEAM_AR = {'Ahly U18 Boys': ('الأهلي', 't-al-ahly.html', 1),
           'El Gezira U18 Boys': ('الجزيرة', 't-tm-00006.html', 6),
           'WE U18 Boys': ('المصرية للاتصالات', 't-tm-00022.html', 22),
           'Zohour U18 Boys': ('الزهور', 't-tm-00026.html', 26)}
TEAM_EN = {'Ahly U18 Boys': 'Al Ahly', 'El Gezira U18 Boys': 'El Gezira',
           'WE U18 Boys': 'WE (Telecom Egypt)', 'Zohour U18 Boys': 'El Zohour'}
ANCHOR = {'Ahly U18 Boys': 'ahly', 'El Gezira U18 Boys': 'gezira',
          'WE U18 Boys': 'we', 'Zohour U18 Boys': 'zohour'}

INT = ('gp', 'fgm', 'fga', '3pm', '3pa', 'ftm', 'fta', 'orb', 'drb', 'trb', 'ast', 'tov', 'stl', 'blk',
       'pf', 'pts', 'ef')


def load():
    rows = list(csv.DictReader(io.open(CSV, encoding='utf8')))
    for r in rows:
        for k in INT:
            r[k] = int(r[k])
        for k in ('fgp', '3pp', 'ftp'):
            r[k] = float(r[k])
        r['efpg'] = (r['ef'] / r['gp']) if r['gp'] else 0.0
    return rows


def check(rows):
    """The sheets' own arithmetic must hold before a single number is published."""
    bad = []
    for r in rows:
        pts = 2 * r['fgm'] + r['3pm'] + r['ftm']
        ef = (r['pts'] + r['trb'] + r['ast'] + r['stl'] + r['blk']
              - (r['fga'] - r['fgm']) - (r['fta'] - r['ftm']) - r['tov'])
        if pts != r['pts'] or ef != r['ef'] or r['orb'] + r['drb'] != r['trb']:
            bad.append((r['team'], r['name'], pts, r['pts'], ef, r['ef']))
    return bad


def table(rows, lang):
    head = (['#', 'اللاعب', 'رقم', 'EF / مباراة', 'لعب', 'دقايق', 'نقاط', 'ريباوند', 'أسيست', 'ستيل',
             'بلوك', 'FG', '3P', 'FT', 'EF'] if lang == 'ar' else
            ['#', 'Player', 'No.', 'EF / game', 'GP', 'MIN', 'PTS', 'REB', 'AST', 'STL', 'BLK', 'FG', '3P',
             'FT', 'EF'])
    out = ['<div class="scroll"><table><thead><tr>' + ''.join('<th>%s</th>' % E(h) for h in head) +
           '</tr></thead><tbody>']
    for i, r in enumerate(rows, 1):
        cells = ['<td class="rk">%d</td>' % i, '<td class="nm">%s</td>' % E(r['name']),
                 '<td class="jersey">%s</td>' % E(r['no']),
                 '<td class="efpg">%.1f</td>' % r['efpg'],
                 '<td>%d</td>' % r['gp'], '<td class="mins">%s</td>' % E(r['minutes']),
                 '<td class="hi">%d</td>' % r['pts'], '<td>%d</td>' % r['trb'],
                 '<td>%d</td>' % r['ast'], '<td>%d</td>' % r['stl'], '<td>%d</td>' % r['blk'],
                 '<td class="fg">%d/%d</td>' % (r['fgm'], r['fga']),
                 '<td class="fg">%d/%d</td>' % (r['3pm'], r['3pa']),
                 '<td class="fg">%d/%d</td>' % (r['ftm'], r['fta']),
                 '<td class="ef">%d</td>' % r['ef']]
        out.append('<tr>' + ''.join(cells) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


STYLE = ('<style data-stats="1">.wrap{margin:0 0 18px}.scroll{overflow-x:auto}'
         'table{width:100%;border-collapse:collapse;font-size:14px}'
         'th,td{border-bottom:1px solid #eee;padding:6px 8px;text-align:center;white-space:nowrap}'
         'th{background:#1B2A41;color:#fff;font-weight:700}'
         'td.nm{text-align:right;font-weight:700;color:#1B2A41}td.rk{color:#666}'
         'td.hi{font-weight:800;color:#E8590C}td.efpg{font-weight:800;color:#1B2A41}td.jersey{color:#666}'
         'h2.tm{margin:18px 0 8px;font-size:19px;color:#1B2A41}h2.tm span{font-size:14px;color:#666;font-weight:400}'
         '</style>')


def build(lang, rows):
    by = {t: [r for r in rows if r['team'] == t] for t in ORDER}
    for t in by:
        by[t].sort(key=lambda r: (-r['efpg'], -r['ef']))
    n = len(rows)
    if lang == 'ar':
        title = 'إحصائيات نهائيات منطقة القاهرة — ناشئين تحت ١٨ (٢٦/٢٧) | Egy Basketball'
        h1 = 'إحصائيات نهائيات منطقة القاهرة — ناشئين تحت ١٨ (٢٦/٢٧)'
        desc = ('إحصائيات لاعبي نهائيات منطقة القاهرة لكرة السلة ناشئين تحت ١٨ موسم ٢٠٢٦/٢٠٢٧: '
                'الأهلي والجزيرة والمصرية للاتصالات والزهور، %s لاعب، جدول لكل فريق مرتّب بـEF لكل مباراة، بالنقاط والريباوند '
                'والأسيست والستيل والبلوك والتصويب، من كشوف لجنة الإحصاء الرسمية.' % ar(n))
        lead = ('نهائيات منطقة القاهرة · ناشئين تحت ١٨ · %s لاعب · كل فريق في جدوله · الترتيب بـEF '
                'لكل مباراة (Average per Match) تنازليًا، والـEF الإجمالي عمود إضافي. '
                'الأرقام من كشوف لجنة الإحصاء الرسمية.' % ar(n))
    else:
        title = 'Cairo U18 boys finals statistics (26/27) | Egy Basketball'
        h1 = 'Cairo U18 boys finals statistics (26/27)'
        desc = ('Player statistics for the Cairo region U18 boys basketball finals 2026/2027: '
                'Al Ahly, El Gezira, WE and El Zohour, %d players, a table per team ranked by EF per game, with points, '
                'rebounds, assists, steals, blocks and shooting, from the official score sheets.' % n)
        lead = ('Cairo region U18 boys finals · %d players · one table per team · ranked by EF per game, '
                'highest first, with total EF as an extra column. Numbers come from the official '
                'statistics committee sheets.' % n)
    body = ['<div class="hero"><h1>%s</h1><p>%s</p></div>' % (E(h1), E(lead))]
    for t in ORDER:
        if not by[t]:
            continue
        if lang == 'ar':
            nm, href, _ = TEAM_AR[t]
            head = ('<h2 class="tm" id="%s"><a href="%s">%s</a> <span>%s لاعب</span></h2>'
                    % (ANCHOR[t], href, E(nm), ar(len(by[t]))))
        else:
            head = ('<h2 class="tm" id="%s">%s <span>%d players</span></h2>'
                    % (ANCHOR[t], E(TEAM_EN[t]), len(by[t])))
        body.append(head + '<div class="wrap">' + table(by[t], lang) + '</div>')
    canon = '%s/%s/%s' % (SITE, 'p' if lang == 'ar' else 'en/p', AR if lang == 'ar' else EN)
    ld = {"@context": "https://schema.org", "@type": "Dataset",
          "name": h1, "description": desc, "url": canon, "inLanguage": lang,
          "isAccessibleForFree": True,
          "creator": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}}
    shell = io.open(os.path.join(ROOT, 'p/cairo-u18g-finals-stats.html'), encoding='utf8').read()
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
    print('wrote', path, len(page))


def record(rows):
    """Store the sheets in the database: one player row per name per team, one season-stats row."""
    db = sqlite3.connect(DB)
    added = 0
    for r in rows:
        team_id = TEAM_AR[r['team']][2]
        hit = db.execute("select p.id from players p join player_season_stats ps on ps.player_id=p.id "
                         "where lower(p.full_name_en)=lower(?) and ps.team_id=? limit 1",
                         (r['name'], team_id)).fetchone()
        pid = hit[0] if hit else None
        if not pid:
            hit = db.execute("select id from players where lower(full_name_en)=lower(?) limit 1",
                             (r['name'],)).fetchone()
            pid = hit[0] if hit else None
        if not pid:
            pid = db.execute('insert into players(full_name_ar,full_name_en) values(?,?)',
                             (r['name'], r['name'])).lastrowid
            added += 1
        exists = db.execute('select 1 from player_season_stats where player_id=? and team_id=? and tournament_id=?',
                            (pid, team_id, 9)).fetchone()
        vals = (r['gp'], r['minutes'], r['fgm'], r['fga'], r['fgp'], r['3pm'], r['3pa'], r['3pp'],
                r['ftm'], r['fta'], r['ftp'], r['orb'], r['drb'], r['trb'], r['ast'], r['tov'],
                r['stl'], r['blk'], r['pf'], r['pts'], r['ef'], SOURCE, '2026-12-28 16:40:00')
        if exists:
            db.execute('update player_season_stats set gp=?,minutes=?,fgm=?,fga=?,fg_pct=?,p3m=?,p3a=?,p3_pct=?,'
                       'ftm=?,fta=?,ft_pct=?,orb=?,drb=?,trb=?,ast=?,tov=?,st=?,blk=?,pf=?,pts=?,ef=?,'
                       'source=?,fetched_at=? where player_id=? and team_id=? and tournament_id=?',
                       vals + (pid, team_id, 9))
        else:
            db.execute('insert into player_season_stats(player_id,team_id,tournament_id,gp,minutes,fgm,fga,fg_pct,'
                       'p3m,p3a,p3_pct,ftm,fta,ft_pct,orb,drb,trb,ast,tov,st,blk,pf,pts,ef,source,fetched_at) '
                       'values(?,?,9,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (pid, team_id) + vals)
    db.commit()
    print('db rows', len(rows), 'new players', added)


if __name__ == '__main__':
    rows = load()
    bad = check(rows)
    if bad:
        sys.exit('sheet arithmetic does not check out: %s' % bad)
    record(rows)
    build('ar', rows)
    build('en', rows)
