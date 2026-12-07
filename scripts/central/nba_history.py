# -*- coding: utf-8 -*-
"""NBA history section. Every table is generated from data/nba-history.json.
usage: nba_history.py ROOT [all|main|champions]"""
import json, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
WHAT = sys.argv[2] if len(sys.argv) > 2 else 'all'
B = 'https://egybasketball.com'
D = json.load(open(ROOT + '/data/nba-history.json', encoding='utf-8'))
E = lambda x: html.escape(str(x), quote=True)
SHELLS = {'ar': ROOT + '/p/c-premier-men.html', 'en': ROOT + '/en/index.html'}
SH = {k: open(v, encoding='utf-8').read() for k, v in SHELLS.items()}
HD = {k: v[:v.find('<main')] for k, v in SH.items()}
TL = {k: v[v.find('</main>') + len('</main>'):] for k, v in SH.items()}


def head_for(lang, subtitle):
    h = HD[lang]
    i = h.find("<div class='hdr'>")
    if i < 0:
        return h
    seg = h[i:i + 1500]
    new = re.sub(r'<p>[^<]*</p>', '<p>%s</p>' % E(subtitle), seg, count=1)
    return h[:i] + new + h[i + 1500:]


def page(out, ar_path, title, desc, h1, blocks, lang='ar', subtitle=''):
    canon = B + '/' + out
    h = head_for(lang, subtitle or h1)
    h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), h, count=1)
    h = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + E(desc) + m.group(2), h, count=1)
    h = re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + canon + '"', h, count=1)
    for code, url in (('ar', B + '/' + ar_path), ('en', canon), ('x-default', B + '/' + ar_path)):
        tag = '<link rel="alternate" hreflang="%s" href="%s">' % (code, url)
        pat = r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % code
        h = re.sub(pat, tag, h, count=1) if re.search(pat, h) else h
    for prop in ('og:title', 'twitter:title'):
        h = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop),
                   lambda m: m.group(1) + E(title) + m.group(2), h)
    for prop in ('og:description', 'twitter:description'):
        h = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop),
                   lambda m: m.group(1) + E(desc) + m.group(2), h)
    h = re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):url["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + canon + m.group(2), h)
    body = ["<main class='centered-bottom' id='main' role='main' tabindex='-1'>",
            "<h1 class='post-title entry-title' style='color:#1B2A41;font-size:26px;line-height:1.4;margin:6px 0 10px'>%s</h1>" % E(h1),
            "<div class='post-body entry-content float-container'><div class='nw'>"]
    body += blocks
    body.append("<p class='src'>%s</p>" % (
        'المصادر: NBA.com وBasketball Reference وWikipedia — كل جدول مبني سنة بسنة، آخر تحديث 7 ديسمبر 2026.'
        if lang == 'ar' else
        'Sources: NBA.com, Basketball Reference and Wikipedia. Every table is built year by year; last updated 7 December 2026.'))
    body.append('</div></div></main>')
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(h + '\n'.join(body) + TL[lang])
    return out


def table(headers, rows):
    s = ["<table class='sup'><thead><tr>"] + ['<th>%s</th>' % E(x) for x in headers] + ["</tr></thead><tbody>"]
    for r in rows:
        s.append('<tr>' + ''.join('<td>%s</td>' % E(x) for x in r) + '</tr>')
    s.append('</tbody></table>')
    return ''.join(s)


CH, MV, SC = D['champions'], D['mvp'], D['scoring_leaders']
TAR = D['meta'].get('team_names_ar', {})
TA = lambda x: TAR.get(x, x)
LRM = '\u200e'
SCORE = lambda x: (LRM + str(x) + LRM) if x and x != '\u2014' else '\u2014'
made = []
if WHAT in ('all', 'champions'):
    made.append(page('p/nba-champions.html', 'p/nba-champions.html',
                     'أبطال الدوري الأمريكي سنة بسنة 1947–2026 | Egy Basketball',
                     'جدول كامل بأبطال الدوري الأمريكي لكرة السلة من 1947 لحد 2026: البطل والوصيف ونتيجة سلسلة النهائي وأفضل لاعب في النهائيات، مبني من بيانات موثقة سنة بسنة.',
                     'أبطال الدوري الأمريكي سنة بسنة',
                     ['<p>الجدول ده بيجمع كل سلاسل النهائي من أول موسم 1947 لحد 2026. البطل هو اللي كسب السلسلة، والنتيجة مكتوبة دايمًا لصالح البطل الأول.</p>',
                      table(['السنة', 'البطل', 'النتيجة', 'الوصيف', 'أفضل لاعب في النهائيات'],
                            [(c['year'], TA(c['winner']), SCORE(c['score']), TA(c['runner_up']), c['finals_mvp'] or '—') for c in CH])]))
    made.append(page('en/p/nba-champions.html', 'p/nba-champions.html',
                     'NBA champions year by year, 1947-2026 | Egy Basketball',
                     'Every NBA Finals series from 1947 to 2026: the champion, the runner-up, the series score and the Finals MVP, built year by year from public records.',
                     'NBA champions, year by year',
                     ['<p>This table lists every Finals series from 1947 through 2026. The champion is the team that won the series, and the score is written with the champion first.</p>',
                      table(['Year', 'Champion', 'Score', 'Runner-up', 'Finals MVP'],
                            [(c['year'], c['winner'], c['score'], c['runner_up'], c['finals_mvp'] or '—') for c in CH])], 'en'))
if WHAT in ('all', 'main'):
    made.append(page('p/nba-history.html', 'p/nba-history.html',
                     'تاريخ الدوري الأمريكي: الأبطال والـMVP | Egy Basketball',
                     'تاريخ الدوري الأمريكي لكرة السلة: أبطال كل موسم من 1947، وأفضل لاعب في الموسم والنهائيات، وأعلى المسجلين في التاريخ بجداول موثقة سنة بسنة.',
                     'تاريخ الدوري الأمريكي لكرة السلة',
                     ['<p>القسم ده بيحكي تاريخ الدوري الأمريكي بالأرقام: مين كسب كل موسم، مين خد جوايز أفضل لاعب، ومين على قمة المسجلين في التاريخ.</p>',
                      '<h2>أبطال كل موسم</h2>',
                      table(['السنة', 'البطل', 'النتيجة', 'الوصيف'],
                            [(c['year'], TA(c['winner']), SCORE(c['score']), TA(c['runner_up'])) for c in CH[-20:]]),
                      '<p><a href="/p/nba-champions.html">جدول الأبطال الكامل من 1947</a></p>',
                      '<h2>أفضل لاعب في الموسم</h2>',
                      table(['الموسم', 'اللاعب', 'الفريق'],
                            [(m['season'], m['player'], TA(m['team'])) for m in MV[-15:]]),
                      '<h2>أعلى المسجلين في التاريخ</h2>',
                      table(['#', 'اللاعب', 'النقاط', 'المباريات', 'المتوسط'],
                            [(s['rank'], s['player'], s['points'], s['games'], s['ppg']) for s in SC[:10]])]))
    made.append(page('en/p/nba-history.html', 'p/nba-history.html',
                     'NBA history: champions, MVPs, records | Egy Basketball',
                     'NBA history: every champion since 1947, the season and Finals MVPs, and the all-time scoring leaders, all built from sourced public records.',
                     'NBA history',
                     ['<p>This section covers NBA history in numbers: who won each season, who took the MVP awards, and who sits at the top of the all-time lists.</p>',
                      '<h2>Champions</h2>',
                      table(['Year', 'Champion', 'Score', 'Runner-up'],
                            [(c['year'], c['winner'], c['score'], c['runner_up']) for c in CH[-20:]]),
                      '<p><a href="/en/p/nba-champions.html">The full champions table from 1947</a></p>',
                      '<h2>Season MVP</h2>',
                      table(['Season', 'Player', 'Team'],
                            [(m['season'], m['player'], m['team']) for m in MV[-15:]]),
                      '<h2>All-time scoring leaders</h2>',
                      table(['#', 'Player', 'Points', 'Games', 'PPG'],
                            [(s['rank'], s['player'], s['points'], s['games'], s['ppg']) for s in SC[:10]])], 'en'))
print('\n'.join(made))
