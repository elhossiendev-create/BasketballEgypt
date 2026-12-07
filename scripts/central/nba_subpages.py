# -*- coding: utf-8 -*-
"""NBA history subpages (eras, MVP, records) + sitewide menu entry.
usage: nba_subpages.py ROOT [pages|nav|all]"""
import json, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
WHAT = sys.argv[2] if len(sys.argv) > 2 else 'all'
B = 'https://egybasketball.com'
D = json.load(open(ROOT + '/data/nba-history.json', encoding='utf-8'))
E = lambda x: html.escape(str(x), quote=True)
CH, MV, SC = D['champions'], D['mvp'], D['scoring_leaders']
TAR = D['meta'].get('team_names_ar', {})
TA = lambda x: TAR.get(x, x)
LRM = '\u200e'
SCORE = lambda x: (LRM + str(x) + LRM) if x and x != '\u2014' else '\u2014'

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
    return h[:i] + re.sub(r'<p>[^<]*</p>', '<p>%s</p>' % E(subtitle), seg, count=1) + h[i + 1500:]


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
            "<h1 style='color:#1B2A41;font-size:26px;line-height:1.4;margin:6px 0 10px'>%s</h1>" % E(h1),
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


def era(y0, y1):
    return [c for c in CH if y0 <= int(c['year']) <= y1]


def mvp_cnt(rows, en=False):
    d = {}
    for c in rows:
        if c.get('finals_mvp'):
            d[c['finals_mvp']] = d.get(c['finals_mvp'], 0) + 1
    if not d:
        return 'no award was handed out in this span' if en else 'مكانش فيه جايزة في الفترة دي'
    top = sorted(d.items(), key=lambda kv: -kv[1])[:3]
    sep = ', ' if en else '، '
    return sep.join('%s (%d)' % (k, v) for k, v in top)


def streak(rows):
    best, cur, who = 0, 0, None
    for c in rows:
        if c['winner'] == who:
            cur += 1
        else:
            who, cur = c['winner'], 1
        best = max(best, cur)
    return who, best


def top_titles(rows, n=3):
    d = {}
    for c in rows:
        d[c['winner']] = d.get(c['winner'], 0) + 1
    return sorted(d.items(), key=lambda kv: -kv[1])[:n]


HUB_AR, HUB_EN = '/p/nba-history.html', '/en/p/nba-history.html'
ERAS = [
    (1946, 1959, 'البدايات 1946–1959', 'The beginnings, 1946–1959', 'nba-eras-1946-1959',
     'أول 13 موسم في الدوري، من 1947 لحد 1959، لما كانت الفرق قليلة واللقب بيتحسم في سلسلة قصيرة.',
     'The first 13 seasons, 1947 to 1959, when the league had few teams and the title was decided in a short series.'),
    (1960, 1969, 'عصر راسل وتشيمبرلين 1960–1969', 'The Russell and Chamberlain era, 1960–1969', 'nba-eras-1960-1969',
     'عشر سنوات سيطرت فيها بوسطن على اللقب، وظهرت فيها أرقام فردية غير مسبوقة.',
     'Ten seasons in which Boston dominated the title and individual numbers reached new heights.'),
    (1970, 1979, 'السبعينات والاندماج 1970–1979', 'The seventies and the merger, 1970–1979', 'nba-eras-1970-1979',
     'عقد اتسعت فيه الخريطة: أندية جديدة، ولقب واحد فقط تكرر فيه فريق.',
     'A decade in which the map widened: new clubs, and only one team won the title twice.'),
    (1980, 1989, 'الثمانينات 1980–1989', 'The eighties, 1980–1989', 'nba-eras-1980-1989',
     'عقد التنافس بين ليكرز وسلتيكس، وثلاثة ألقاب في نفس المدينة.',
     'The decade of the Lakers-Celtics rivalry, with three titles in the same city.'),
    (1990, 1999, 'التسعينيات 1990–1999', 'The nineties, 1990–1999', 'nba-eras-1990-1999',
     'عقد شهد سلسلتين متتاليتين من ثلاثية واحدة، وأول لقب لمدينة خارج الساحل الشرقي والغربي في سنوات.',
     'A decade with two straight three-peats and titles spread across both conferences.'),
    (2010, 2019, 'عقد وارييرز وليبرون في NBA 2010–2019', 'The Warriors and LeBron decade, 2010–2019', 'nba-eras-2010-2019',
     'عقد شهد عودة ليكرز للقب، وأول لقب لكليفلاند، وسيطرة واريورز في آخره.',
     'A decade that brought the Lakers back, gave Cleveland its first title and ended with the Warriors on top.'),
    (2020, 2026, 'NBA في العشرينات: 2020–2026', 'The NBA in the 2020s, 2020–2026', 'nba-eras-2020-2026',
     'أحدث سبع سلاسل نهائي في الدوري، من موسم 2020 لحد 2026.',
     'The seven most recent Finals series, from the 2020 season through 2026.'),
    (2000, 2009, 'الألفية 2000–2009', 'The 2000s', 'nba-eras-2000-2009',
     'عقد بدأ بثلاثية ليكرز، ومر بلقب ديترويت وسان أنطونيو وميامي.',
     'A decade that opened with a Lakers three-peat and passed through Detroit, San Antonio and Miami.'),
]

made = []
if WHAT in ('all', 'pages'):
    for y0, y1, ar_name, en_name, slug, ar_lead, en_lead in ERAS:
        rows = era(y0, y1)
        t = top_titles(rows)
        ar_cnt = '، '.join('%s (%d)' % (TA(k), v) for k, v in t)
        st_who, st_n = streak(rows)
        ar_lbl = 'لقب' if (t and t[0][1] == 1) else 'ألقاب'
        ar_st = 'موسم واحد' if st_n == 1 else '%d مواسم' % st_n
        if t and t[0][1] > 1:
            ar_desc = 'أبطال NBA من %d لـ%d: %d سلسلة نهائي بجدول كامل، وأكثر فريق تويجًا %s (%d %s)، وأطول سلسلة ألقاب متتالية %s.' % (
                y0, y1, len(rows), TA(t[0][0]), t[0][1], ar_lbl, ar_st)
            en_desc = 'Every NBA champion from %d to %d: %d Finals series in a full table, the most successful club (%s, %d titles) and the longest title run.' % (
                y0, y1, len(rows), t[0][0], t[0][1])
        else:
            ar_desc = 'أبطال NBA من %d لـ%d: %d سلسلة نهائي بجدول كامل، ومفيش فريق كسب اللقب أكتر من مرة في الفترة، وأطول سلسلة ألقاب متتالية %s.' % (
                y0, y1, len(rows), ar_st)
            en_desc = 'Every NBA champion from %d to %d: %d Finals series in a full table, no club won it twice in the span, and the longest title run is listed.' % (
                y0, y1, len(rows))
        en_cnt = ', '.join('%s (%d)' % (k, v) for k, v in t)
        made.append(page('p/%s.html' % slug, 'p/%s.html' % slug,
                         '%s | Egy Basketball' % ar_name,
                         ar_desc,
                         ar_name,
                         ['<p>%s</p>' % E(ar_lead),
                          '<p>عدد السلاسل في الفترة: %d. أكثر الفرق تويجًا: %s.</p>' % (len(rows), E(ar_cnt)),
                          '<p>أطول سلسلة ألقاب متتالية في الفترة: %s، %s ورا بعض.</p>' % (E(TA(st_who)), E(ar_st)),
                          '<p>أكثر لاعب فاز بجايزة أفضل لاعب في النهائيات في الفترة: %s.</p>' % E(mvp_cnt(rows)),
                          table(['السنة', 'البطل', 'النتيجة', 'الوصيف'],
                                [(c['year'], TA(c['winner']), SCORE(c['score']), TA(c['runner_up'])) for c in rows]),
                          '<p><a href="%s">قسم تاريخ الـNBA كامل</a> — <a href="/p/nba-champions.html">جدول الأبطال من 1947</a></p>' % HUB_AR]))
        made.append(page('en/p/%s.html' % slug, 'p/%s.html' % slug,
                         '%s | Egy Basketball' % en_name,
                         en_desc,
                         en_name,
                         ['<p>%s</p>' % E(en_lead),
                          '<p>Series in this span: %d. Most titles: %s.</p>' % (len(rows), E(en_cnt)),
                          '<p>Longest title run in this span: %s, %d seasons in a row.</p>' % (E(streak(rows)[0]), streak(rows)[1]),
                          '<p>Most Finals MVP awards in this span: %s.</p>' % E(mvp_cnt(rows, en=True)),
                          table(['Year', 'Champion', 'Score', 'Runner-up'],
                                [(c['year'], c['winner'], SCORE(c['score']), c['runner_up']) for c in rows]),
                          '<p><a href="%s">The full NBA history section</a> - <a href="/en/p/nba-champions.html">champions since 1947</a></p>' % HUB_EN], 'en'))

    # MVP page
    made.append(page('p/nba-mvp.html', 'p/nba-mvp.html',
                     'أفضل لاعب في الموسم في الدوري الأمريكي | Egy Basketball',
                     'جدول كامل بجوايز أفضل لاعب في الموسم في الدوري الأمريكي من موسم 1955-56 لحد 2025-26، مع الفريق وعدد المرات لكل لاعب، وقائمة الأكثر فوزًا بالجايزة.',
                     'أفضل لاعب في الموسم (MVP)',
                     ['<p>الجدول ده بيجمع جوايز أفضل لاعب في الموسم من أول موسم اتمنح فيه اللقب 1955-56 لحد 2025-26.</p>',
                      table(['الموسم', 'اللاعب', 'الفريق'], [(m['season'], m['player'], TA(m['team'])) for m in MV]),
                      '<h2>الأكثر فوزًا</h2>',
                      table(['اللاعب', 'عدد المرات'],
                            [(k, v) for k, v in sorted({p: sum(1 for m in MV if m['player'] == p) for p in {m['player'] for m in MV}}.items(), key=lambda kv: -kv[1])[:10]]),
                      '<p><a href="%s">قسم تاريخ الـNBA كامل</a></p>' % HUB_AR]))
    made.append(page('en/p/nba-mvp.html', 'p/nba-mvp.html',
                     'NBA season MVP award winners | Egy Basketball',
                     'Every NBA season MVP award from 1955-56 through 2025-26: the player, the club and how many times each player won it, plus the all-time list.',
                     'NBA season MVP winners',
                     ['<p>Every season MVP award from the first one handed out in 1955-56 through 2025-26.</p>',
                      table(['Season', 'Player', 'Team'], [(m['season'], m['player'], m['team']) for m in MV]),
                      '<h2>Most wins</h2>',
                      table(['Player', 'Awards'],
                            [(k, v) for k, v in sorted({p: sum(1 for m in MV if m['player'] == p) for p in {m['player'] for m in MV}}.items(), key=lambda kv: -kv[1])[:10]]),
                      '<p><a href="%s">The full NBA history section</a></p>' % HUB_EN], 'en'))

    # Records page
    tt = sorted({c['winner'] for c in CH} and {w: sum(1 for c in CH if c['winner'] == w) for w in {c['winner'] for c in CH}}.items(), key=lambda kv: -kv[1])[:10]
    fm = {}
    for c in CH:
        if c.get('finals_mvp'):
            fm[c['finals_mvp']] = fm.get(c['finals_mvp'], 0) + 1
    fm = sorted(fm.items(), key=lambda kv: -kv[1])[:10]
    mv = sorted({p: sum(1 for m in MV if m['player'] == p) for p in {m['player'] for m in MV}}.items(), key=lambda kv: -kv[1])[:10]
    made.append(page('p/nba-records.html', 'p/nba-records.html',
                     'أرقام الدوري الأمريكي القياسية | Egy Basketball',
                     'أرقام الدوري الأمريكي القياسية: الأكثر تويجًا باللقب، والأكثر فوزًا بجوايز أفضل لاعب في الموسم والنهائيات، وأعلى المسجلين في تاريخ الدوري، بجداول كاملة.',
                     'أرقام الدوري الأمريكي القياسية',
                     ['<h2>الأكثر تويجًا باللقب</h2>',
                      table(['الفريق', 'عدد الألقاب'], [(TA(k), v) for k, v in tt]),
                      '<h2>الأكثر فوزًا بأفضل لاعب في النهائيات</h2>',
                      table(['اللاعب', 'عدد المرات'], fm),
                      '<h2>الأكثر فوزًا بأفضل لاعب في الموسم</h2>',
                      table(['اللاعب', 'عدد المرات'], mv),
                      '<h2>أعلى المسجلين في التاريخ</h2>',
                      table(['#', 'اللاعب', 'النقاط', 'المباريات', 'المتوسط'],
                            [(s['rank'], s['player'], s['points'], s['games'], s['ppg']) for s in SC]),
                      '<p><a href="%s">قسم تاريخ الـNBA كامل</a></p>' % HUB_AR]))
    made.append(page('en/p/nba-records.html', 'p/nba-records.html',
                     'NBA all-time records and leaders | Egy Basketball',
                     'NBA all-time records: the most decorated clubs, the players with the most season and Finals MVP awards, and the all-time scoring leaders, in full tables.',
                     'NBA all-time records',
                     ['<h2>Most championships</h2>',
                      table(['Club', 'Titles'], tt),
                      '<h2>Most Finals MVP awards</h2>',
                      table(['Player', 'Awards'], fm),
                      '<h2>Most season MVP awards</h2>',
                      table(['Player', 'Awards'], mv),
                      '<h2>All-time scoring leaders</h2>',
                      table(['#', 'Player', 'Points', 'Games', 'PPG'],
                            [(s['rank'], s['player'], s['points'], s['games'], s['ppg']) for s in SC]),
                      '<p><a href="%s">The full NBA history section</a></p>' % HUB_EN], 'en'))

if WHAT in ('all', 'nav'):
    AR_LINK = "<div class='u1'><a href='/p/nba-history.html'>تاريخ الـNBA</a></div>"
    EN_LINK = "<div class='u1'><a href='/en/p/nba-history.html'>NBA history</a></div>"
    n = 0
    for base, link, lang in ((ROOT, AR_LINK, 'ar'), (ROOT + '/p', AR_LINK, 'ar'),
                             (ROOT + '/en', EN_LINK, 'en'), (ROOT + '/en/p', EN_LINK, 'en')):
        for f in os.listdir(base):
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding='utf-8', errors='ignore').read()
            if link in s or "<div class='nav'" not in s:
                continue
            m = re.search(r"<div class='u1'><a class='lgx'", s)
            if not m:
                continue
            s2 = s[:m.start()] + link + s[m.start():]
            open(p, 'w', encoding='utf-8').write(s2)
            n += 1
    print('nav pages updated:', n)

print('\n'.join(made))
