# -*- coding: utf-8 -*-
"""English page for one stage of a Cairo competition (en/p/en-st-<id>.html), built from the DB.

The AR stage pages (p/st-<id>.html) have no English twin, so the AR/EN pair is incomplete. This
builds the twin from the English shell the site already uses (en/p/en-st-259.html), keeps team and
venue names exactly as stored, and adds the hreflang pair on both pages plus a sitemap entry.
Nothing is invented: a table row or a game appears only if the DB has it.

Usage: en_stage_page.py ROOT STAGE_ID [STAGE_ID...]
"""
import html
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SHELL = None
E = html.escape
STAGE_EN = {
    'الدورة المجمعة الأولى': 'first round robin',
    'الدورة المجمعة الثانية': 'second round robin',
    'الدور النهائي': 'final stage',
    'الدور قبل النهائي': 'semifinal stage',
    'الدور التمهيدي الأول': 'first preliminary round',
    'الدور التمهيدي الثاني': 'second preliminary round',
}
STAGE_EN.update({'الدور الأول من النهائيات': 'Finals First Round',
 'الدور الأول من النهائيات - الجولة الأولى': 'Finals First Round - Leg 1',
 'الدور الأول من النهائيات - الجولة الثانية': 'Finals First Round - Leg 2',
 'الدور الأول من النهائيات الجولة الثاني': 'Finals First Round - Leg 2',
 'الدورة المجمعة الأولى': 'First Round Robin', 'الدورة المجمعة الثانية': 'Second Round Robin'})
TOUR_EN = {13: 'Cairo Region U20 Boys', 15: 'Cairo Region U20 Girls', 11: 'Cairo U18 Girls', 2: 'Alexandria U14 Boys', 5: 'Cairo U16 Boys', 4: 'Cairo U14 Girls'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def date_en(d):
    y, m, day = int(d[:4]), int(d[5:7]), int(d[8:10])
    return '%d %s %d' % (day, MONTHS[m - 1], y)


def time_en(t):
    if not t:
        return ''
    hh, mm = t.split(':')[:2]
    h = int(hh)
    return '%d:%s %s' % (h % 12 or 12, mm, 'AM' if h < 12 else 'PM')


def main():
    root = sys.argv[1].rstrip('/')
    shell = open('%s/en/p/en-st-259.html' % root, encoding='utf-8').read()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    built = []
    for sid in [int(x) for x in sys.argv[2:] if x.isdigit()]:
        st = c.execute("select s.id, s.name_ar, s.tournament_id, t.name_ar tn from stages s join tournaments t on t.id=s.tournament_id where s.id=?", (sid,)).fetchone()
        if not st:
            print('stage %d not found' % sid)
            continue
        tour_en = TOUR_EN.get(st['tournament_id'], st['tn'])
        stage_en = STAGE_EN.get(st['name_ar'], st['name_ar'])
        slug = 'en-st-%d.html' % sid
        url = '%s/en/p/%s' % (SITE, slug)
        ar_url = '%s/p/st-%d.html' % (SITE, sid)
        title = '%s: %s | %s 2026/2027' % (tour_en, stage_en, tour_en)
        h1 = '%s: %s' % (tour_en, stage_en)
        groups = list(c.execute("select id, name_ar from groups where stage_id=? order by ordinal", (sid,)))
        rows = list(c.execute("""select m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status,
                                        ta.name_ar a, tb.name_ar b, v.name_ar venue
                                 from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                                 left join venues v on v.id=m.venue_id
                                 where m.stage_id=? order by m.match_date, m.match_time, m.id""", (sid,)))
        parts = ['<nav class="crumbs" style="font-size:13px;color:#667;margin:0 0 12px"><a href="/en/">Home</a> &larr; '
                 '<a href="/en/p/en-c-%s.html">%s</a> &larr; <span>%s</span></nav>'
                 % ('u18-girls' if st['tournament_id'] == 11 else 'x', E(tour_en), E(stage_en))]
        parts.append('<p>%s, 2026/2027 competition — %s. Team and venue names are kept as the Egyptian federation '
                     'prints them.</p>' % (E(tour_en), E(st['name_ar'])))
        for g in groups:
            tbl = list(c.execute("""select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts
                                    from standings s join teams t on t.id=s.team_id
                                    where s.group_id=? order by s.rank""", (g['id'],)))
            if not tbl:
                continue
            parts.append('<h2>%s</h2>' % E(g['name_ar']))
            head = ''.join('<th>%s</th>' % x for x in ('#', 'Team', 'P', 'W', 'L', 'PF', 'PA', 'Diff', 'Pts'))
            body = ''.join('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'
                           % (r[0], E(r[1]), r[2], r[3], r[4], r[5], r[6], r[7], r[8]) for r in tbl)
            parts.append('<div style="overflow-x:auto"><table class="stt" style="width:100%%"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, body))
        if rows:
            body = []
            for r in rows:
                done = r['status'] == 'finished' and r['score_a'] is not None
                score = ('%d - %d' % (r['score_a'], r['score_b'])) if done else ('Postponed' if r['status'] == 'postponed' else '')
                body.append('<tr><td>%s</td><td>%s</td><td>%s vs %s</td><td>%s</td><td>%s</td></tr>'
                            % (date_en(r['match_date']), time_en(r['match_time']), E(r['a']), E(r['b']), score, E(r['venue'] or '')))
            parts.append('<h2>Games</h2><div style="overflow-x:auto"><table class="stt" style="width:100%%"><thead><tr>'
                         '<th>Date</th><th>Time</th><th>Game</th><th>Score</th><th>Venue</th></tr></thead><tbody>%s</tbody></table></div>' % ''.join(body))
        parts.append('<p>See also: <a href="/en/p/en-c-%s.html">competition page</a> · <a href="/p/st-%d.html" hreflang="ar">الصفحة العربية</a></p>'
                     % ('u18-girls' if st['tournament_id'] == 11 else 'x', sid))
        content = ''.join(parts)
        page = shell
        page = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), page, count=1)
        page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\g<1>%s\g<2>' % url, page, count=1)
        page = re.sub(r'(<link rel="alternate" hreflang="ar" href=")[^"]*(")', r'\g<1>%s\g<2>' % ar_url, page, count=1)
        page = re.sub(r'(<link rel="alternate" hreflang="en" href=")[^"]*(")', r'\g<1>%s\g<2>' % url, page, count=1)
        page = re.sub(r"(<h1 class='post-title entry-title'>)[^<]*(</h1>)", lambda m: m.group(1) + E(h1) + m.group(2), page, count=1)
        page = re.sub(r'<meta content="[^"]*" property="og:title"/>|<meta property="og:title" content="[^"]*"/>',
                      '<meta property="og:title" content="%s"/>' % E(title), page, count=1)
        i = page.find("<div class='post-body entry-content float-container'")
        j = page.find('<!--SHR-->', i)
        k = page.find('>', i) + 1
        page = page[:k] + content + page[j:]
        page = page.replace('en-st-259.html', slug)
        open('%s/en/p/%s' % (root, slug), 'w', encoding='utf-8').write(page)
        # hreflang pair on the AR page
        ar_path = '%s/p/st-%d.html' % (root, sid)
        ar = open(ar_path, encoding='utf-8').read()
        if 'hreflang="en" href="%s"' % url not in ar:
            ar = ar.replace('</head>', '<link rel="alternate" hreflang="en" href="%s"/>\n<link rel="alternate" hreflang="ar" href="%s"/>\n</head>' % (url, ar_url), 1)
            open(ar_path, 'w', encoding='utf-8').write(ar)
        # sitemap entry
        sm = '%s/sitemap-pages.xml' % root
        try:
            s = open(sm, encoding='utf-8').read()
            if url not in s:
                s = s.replace('</urlset>', '<url><loc>%s</loc></url>\n</urlset>' % url, 1)
                open(sm, 'w', encoding='utf-8').write(s)
        except FileNotFoundError:
            pass
        built.append(url)
    print('en_stage_page: %s' % ', '.join(built))
    return 0


if __name__ == '__main__':
    sys.exit(main())
