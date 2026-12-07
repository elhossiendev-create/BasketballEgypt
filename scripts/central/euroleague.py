# -*- coding: utf-8 -*-
"""EuroLeague history section: pages generated from data/euroleague-history.json.
usage: euroleague.py ROOT [all|pages|nav]"""
import json, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
WHAT = sys.argv[2] if len(sys.argv) > 2 else 'all'
B = 'https://egybasketball.com'
D = json.load(open(ROOT + '/data/euroleague-history.json', encoding='utf-8'))
E = lambda x: html.escape(str(x), quote=True)
CH, MV, FF = D['champions'], D['mvp'], D['final_four_mvp']
LRM = '\u200e'
SCORE = lambda x: (LRM + str(x) + LRM) if x else '\u2014'

CANON = {
    'Real Madrid': 'Real Madrid', 'Real Madrid Teka': 'Real Madrid',
    'CSKA Moscow': 'CSKA Moscow', 'Panathinaikos': 'Panathinaikos',
    'Maccabi Elite Tel Aviv': 'Maccabi Tel Aviv', 'Maccabi Electra Tel Aviv': 'Maccabi Tel Aviv',
    'Olympiacos': 'Olympiacos', 'FC Barcelona': 'FC Barcelona', 'FC Barcelona Banca Catalana': 'FC Barcelona',
    'Regal FC Barcelona': 'FC Barcelona', 'Ignis Varese': 'Varese', 'Emerson Varese': 'Varese',
    'Mobilgirgi Varese': 'Varese', 'Simmenthal Milano': 'Milano', 'Billy Milano': 'Milano',
    'Tracer Milano': 'Milano', 'Ford Cantù': 'Cantù', 'Squibb Cantù': 'Cantù',
    'Kinder Bologna': 'Bologna', 'Sinudyne Bologna': 'Bologna', 'Skipper Bologna': 'Bologna',
    'Jugoplastika': 'Split', 'POP 84': 'Split', 'Cibona': 'Cibona', 'Bosna': 'Bosna',
    'Partizan': 'Partizan', 'AEK': 'AEK Athens', 'Žalgiris': 'Žalgiris', 'Rīgas ASK': 'Rīgas ASK',
    'Dinamo Tbilisi': 'Dinamo Tbilisi', 'Academic': 'Academic Sofia', 'Slavia VŠ Praha': 'Slavia Prague',
    'Spartak ZJŠ Brno': 'Spartak Brno', 'Banco di Roma': 'Banco di Roma', 'Limoges CSP': 'Limoges',
    '7up Joventut': 'Joventut Badalona', 'Montigalà Joventut': 'Joventut Badalona',
    'Benetton Treviso': 'Benetton Treviso', 'Tau Cerámica': 'Baskonia', 'Anadolu Efes': 'Anadolu Efes',
    'Fenerbahçe': 'Fenerbahçe', 'Fenerbahçe Beko': 'Fenerbahçe', 'Fenerbahçe Ülker': 'Fenerbahçe',
    'AS Monaco': 'AS Monaco', 'Monaco': 'AS Monaco',
}
AR = {
    'Real Madrid': 'ريال مدريد', 'CSKA Moscow': 'تسسكا موسكو', 'Panathinaikos': 'باناثينايكوس',
    'Maccabi Tel Aviv': 'مكابي تل أبيب', 'Olympiacos': 'أولمبياكوس', 'FC Barcelona': 'برشلونة',
    'Varese': 'فاريزي', 'Milano': 'ميلانو', 'Cantù': 'كانتو', 'Bologna': 'بولونيا', 'Split': 'سبليت',
    'Cibona': 'تسيبونا', 'Bosna': 'بوسنا', 'Partizan': 'بارتيزان', 'AEK Athens': 'إيك أثينا',
    'Žalgiris': 'جالغيريس', 'Rīgas ASK': 'ريغاس أسك', 'Dinamo Tbilisi': 'دينامو تبليسي',
    'Academic Sofia': 'أكاديميك صوفيا', 'Slavia Prague': 'سلافيا براغ', 'Spartak Brno': 'سبارتاك برنو',
    'Banco di Roma': 'بانكو دي روما', 'Limoges': 'ليموج', 'Joventut Badalona': 'جوفينتوت بادالونا',
    'Benetton Treviso': 'بينيتون تريفيزو', 'Baskonia': 'باسكونيا', 'Anadolu Efes': 'أناضولو إفيس',
    'Fenerbahçe': 'فنربخشة', 'AS Monaco': 'موناكو',
}
CA = lambda x: CANON.get(x, x)
TA = lambda x: AR.get(CA(x), CA(x))

# drop the cancelled 2019-20 season from the tables but keep a note
CANCELLED = [c for c in CH if 'Cancelled' in c['champion']]
GAMES = [c for c in CH if 'Cancelled' not in c['champion']]

SHELLS = {'ar': ROOT + '/p/c-premier-men.html', 'en': ROOT + '/en/index.html'}
SH = {k: open(v, encoding='utf-8').read() for k, v in SHELLS.items()}
HD = {k: v[:v.find('<main')] for k, v in SH.items()}
TL = {k: v[v.find('</main>') + len('</main>'):] for k, v in SH.items()}


def head_for(lang, subtitle):
    h = HD[lang]
    i = h.find("<div class='hdr'>")
    if i < 0:
        return h
    return h[:i] + re.sub(r'<p>[^<]*</p>', '<p>%s</p>' % E(subtitle), h[i:i + 1500], count=1) + h[i + 1500:]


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
        'المصادر: EuroLeague.net وWikipedia — كل جدول مبني موسم بموسم، آخر تحديث 7 ديسمبر 2026.'
        if lang == 'ar' else
        'Sources: EuroLeague.net and Wikipedia. Every table is built season by season; last updated 7 December 2026.'))
    body.append('</div></div></main>')
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(h + '\n'.join(body) + TL[lang])
    return out


def table(headers, rows):
    s = ["<table class='sup'><thead><tr>"] + ['<th>%s</th>' % E(x) for x in headers] + ["</tr></thead><tbody>"]
    for r in rows:
        s.append('<tr>' + ''.join('<td>%s</td>' % E(x) for x in r) + '</tr>')
    s.append('</tbody></table>')
    return ''.join(s)


def _yr(c):
    m = re.search(r'(\d{4})', c['season'])
    return int(m.group(1)) if m else 0


def count(seq, key, canon=False):
    d = {}
    for x in seq:
        k = x.get(key) or ''
        if canon:
            k = CA(k)
        if k:
            d[k] = d.get(k, 0) + 1
    return sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))


HUB_AR, HUB_EN = '/p/euroleague-history.html', '/en/p/euroleague-history.html'
made = []
if WHAT in ('all', 'pages'):
    # 1. hub
    made.append(page('p/euroleague-history.html', 'p/euroleague-history.html',
                     'تاريخ اليوروباليج: الأبطال والأرقام | Egy Basketball',
                     'تاريخ اليوروباليج: أبطال بطولة أوروبا للأندية من 1958 لحد 2026، والألقاب حسب الأندية، وجوايز أفضل لاعب في الموسم والفاينال فور، وأرقام قياسية بجداول موثقة.',
                     'تاريخ اليوروباليج',
                     ['<p>القسم ده بيحكي تاريخ بطولة أوروبا للأندية من أول نسخة سنة 1958 تحت اسم European Champions Cup لحد الصيغة الحالية بـFinal Four.</p>',
                      '<h2>آخر ١٠ أبطال</h2>',
                      table(['الموسم', 'البطل', 'النتيجة', 'الوصيف'],
                            [(c['season'], TA(c['champion']), SCORE(c['score']), TA(c['runner_up'])) for c in GAMES[-10:]]),
                      '<h2>الأكثر تويجًا</h2>',
                      table(['النادي', 'عدد الألقاب'], [(TA(k), v) for k, v in count(GAMES, 'champion', True)[:8]]),
                      '<h2>صفحات القسم</h2>',
                      '<ul><li><a href="/p/euroleague-champions.html">الأبطال موسم بموسم</a></li>'
                      '<li><a href="/p/euroleague-titles.html">الألقاب حسب الأندية</a></li>'
                      '<li><a href="/p/euroleague-mvp.html">أفضل لاعب وأفضل لاعب في الفاينال فور</a></li>'
                      '<li><a href="/p/euroleague-records.html">الأرقام القياسية</a></li>'
                      '<li><a href="/p/euroleague-eras-1958-1969.html">البدايات 1958-1969</a></li>'
                      '<li><a href="/p/euroleague-eras-1970-1987.html">عصر الكأس الأوروبية 1970-1987</a></li>'
                      '<li><a href="/p/euroleague-eras-1988-2000.html">الفاينال فور 1988-2000</a></li>'
                      '<li><a href="/p/euroleague-eras-2001-2026.html">الصيغة الحديثة 2001-2026</a></li></ul>']))
    made.append(page('en/p/euroleague-history.html', 'p/euroleague-history.html',
                     'EuroLeague history: champions and records | Egy Basketball',
                     'The history of the EuroLeague: every champion of the European clubs competition from 1958 to 2026, titles by club, the MVP awards and the all-time records, in sourced tables.',
                     'EuroLeague history',
                     ['<p>This section follows the European champions\' competition from its first edition in 1958 as the European Champions Cup to today\'s Final Four format.</p>',
                      '<h2>The last ten champions</h2>',
                      table(['Season', 'Champion', 'Score', 'Runner-up'],
                            [(c['season'], CA(c['champion']), SCORE(c['score']), CA(c['runner_up'])) for c in GAMES[-10:]]),
                      '<h2>Most titles</h2>',
                      table(['Club', 'Titles'], [(CA(k), v) for k, v in count(GAMES, 'champion', True)[:8]]),
                      '<h2>Section pages</h2>',
                      '<ul><li><a href="/en/p/euroleague-champions.html">Champions, season by season</a></li>'
                      '<li><a href="/en/p/euroleague-titles.html">Titles by club</a></li>'
                      '<li><a href="/en/p/euroleague-mvp.html">Season MVP and Final Four MVP</a></li>'
                      '<li><a href="/en/p/euroleague-records.html">All-time records</a></li>'
                      '<li><a href="/en/p/euroleague-eras-1958-1969.html">The beginnings, 1958-1969</a></li>'
                      '<li><a href="/en/p/euroleague-eras-1970-1987.html">The Champions Cup years, 1970-1987</a></li>'
                      '<li><a href="/en/p/euroleague-eras-1988-2000.html">The Final Four, 1988-2000</a></li>'
                      '<li><a href="/en/p/euroleague-eras-2001-2026.html">The modern format, 2001-2026</a></li></ul>'], 'en'))

    # 2. champions
    made.append(page('p/euroleague-champions.html', 'p/euroleague-champions.html',
                     'أبطال اليوروباليج موسم بموسم 1958-2026 | Egy Basketball',
                     'جدول كامل بأبطال بطولة أوروبا للأندية في كرة السلة من 1958 لحد 2026: البطل والنتيجة والوصيف لكل نهائي، مبني موسم بموسم من مصدر موثّق.',
                     'أبطال اليوروباليج موسم بموسم',
                     ['<p>الجدول ده بيجمع كل نهائيات بطولة أوروبا للأندية من 1958 لحد 2026. النتيجة مكتوبة لصالح البطل الأول، ولو النهائي كان على أكتر من مباراة النتايج كلها مكتوبة.</p>',
                      '<p>موسم 2019-20 اتلغى بسبب جائحة كورونا، فمش مدرج في الجدول.</p>',
                      table(['الموسم', 'البطل', 'النتيجة', 'الوصيف'],
                            [(c['season'], TA(c['champion']), SCORE(c['score']), TA(c['runner_up'])) for c in GAMES])]))
    made.append(page('en/p/euroleague-champions.html', 'p/euroleague-champions.html',
                     'EuroLeague champions, season by season, 1958-2026 | Egy Basketball',
                     'Every European champions\' final in basketball from 1958 to 2026: the champion, the score and the runner-up, built season by season from sourced records.',
                     'EuroLeague champions, season by season',
                     ['<p>This table lists every final of the European clubs\' competition from 1958 through 2026. The score is written with the champion first; finals played over more than one game show every result.</p>',
                      '<p>The 2019-20 season was cancelled because of the COVID-19 pandemic and is not listed.</p>',
                      table(['Season', 'Champion', 'Score', 'Runner-up'],
                            [(c['season'], CA(c['champion']), SCORE(c['score']), CA(c['runner_up'])) for c in GAMES])], 'en'))

    # 3. titles by club
    tt = count(GAMES, 'champion', True)
    rn = count(GAMES, 'runner_up', True)
    made.append(page('p/euroleague-titles.html', 'p/euroleague-titles.html',
                     'الألقاب حسب الأندية في اليوروباليج | Egy Basketball',
                     'عدد ألقاب كل نادي في بطولة أوروبا للأندية في كرة السلة، وعدد مرات وصوله للنهائي، محسوبة من جدول النهائيات نفسه من 1958 لحد 2026، مرتبة بالأكثر تويجًا.',
                     'الألقاب حسب الأندية',
                     ['<p>الجدول محسوب من جدول النهائيات نفسه: كل نادي وعدد ألقابه وعدد مرات وصوله للنهائي.</p>',
                      table(['النادي', 'ألقاب', 'وصيف'], [(TA(k), v, dict(rn).get(CA(k), 0)) for k, v in tt])]))
    made.append(page('en/p/euroleague-titles.html', 'p/euroleague-titles.html',
                     'EuroLeague titles by club | Egy Basketball',
                     'How many European titles each club has won and how many finals it has reached, counted from the finals table itself from 1958 to 2026 and ordered by titles.',
                     'Titles by club',
                     ['<p>The table is counted from the finals table itself: each club, its titles and how many finals it has reached.</p>',
                      table(['Club', 'Titles', 'Runner-up'], [(CA(k), v, dict(rn).get(CA(k), 0)) for k, v in tt])], 'en'))

    # 4. MVP + Final Four MVP
    made.append(page('p/euroleague-mvp.html', 'p/euroleague-mvp.html',
                     'أفضل لاعب في اليوروباليج والفاينال فور | Egy Basketball',
                     'جدول بجوايز أفضل لاعب في الموسم في اليوروباليج وأفضل لاعب في الفاينال فور، بالموسم واللاعب والنادي، من المصادر الرسمية للبطولة، موسم بموسم.',
                     'أفضل لاعب في الموسم والفاينال فور',
                     ['<h2>أفضل لاعب في الموسم</h2>',
                      table(['الموسم', 'اللاعب', 'النادي'], [(m['season'], m['player'], TA(m['club'])) for m in MV]),
                      '<h2>أفضل لاعب في الفاينال فور</h2>',
                      table(['الموسم', 'اللاعب', 'النادي'], [(m['season'], m['player'], TA(m['club'])) for m in FF])]))
    made.append(page('en/p/euroleague-mvp.html', 'p/euroleague-mvp.html',
                     'EuroLeague MVP and Final Four MVP winners | Egy Basketball',
                     'The EuroLeague season MVP and Final Four MVP awards, season by season, with the player and the club, taken from the official records of the competition.',
                     'EuroLeague MVP and Final Four MVP',
                     ['<h2>Season MVP</h2>',
                      table(['Season', 'Player', 'Club'], [(m['season'], m['player'], CA(m['club'])) for m in MV]),
                      '<h2>Final Four MVP</h2>',
                      table(['Season', 'Player', 'Club'], [(m['season'], m['player'], CA(m['club'])) for m in FF])], 'en'))

    # 5. records
    mvc = count(MV, 'player')
    ffc = count(FF, 'player')
    made.append(page('p/euroleague-records.html', 'p/euroleague-records.html',
                     'أرقام اليوروباليج القياسية | Egy Basketball',
                     'الأكثر تويجًا بلقب اليوروباليج، والأكثر وصولًا للنهائي، والأكثر فوزًا بجوايز أفضل لاعب في الموسم والفاينال فور، في جداول محسوبة من بيانات البطولة.',
                     'أرقام اليوروباليج القياسية',
                     ['<h2>الأكثر تويجًا</h2>', table(['النادي', 'ألقاب'], [(TA(k), v) for k, v in tt[:10]]),
                      '<h2>الأكثر وصولًا للنهائي</h2>', table(['النادي', 'مرات النهائي'], [(TA(k), v) for k, v in rn[:10]]),
                      '<h2>الأكثر فوزًا بأفضل لاعب في الموسم</h2>', table(['اللاعب', 'مرات'], mvc[:10]),
                      '<h2>الأكثر فوزًا بأفضل لاعب في الفاينال فور</h2>', table(['اللاعب', 'مرات'], ffc[:10])]))
    made.append(page('en/p/euroleague-records.html', 'p/euroleague-records.html',
                     'EuroLeague all-time records | Egy Basketball',
                     'The clubs with the most EuroLeague titles and finals, and the players with the most season MVP and Final Four MVP awards, in tables counted from the league data.',
                     'EuroLeague all-time records',
                     ['<h2>Most titles</h2>', table(['Club', 'Titles'], [(CA(k), v) for k, v in tt[:10]]),
                      '<h2>Most finals reached</h2>', table(['Club', 'Finals'], [(CA(k), v) for k, v in rn[:10]]),
                      '<h2>Most season MVP awards</h2>', table(['Player', 'Awards'], mvc[:10]),
                      '<h2>Most Final Four MVP awards</h2>', table(['Player', 'Awards'], ffc[:10])], 'en'))

    # 6. eras
    ERAS = [(1958, 1969, 'البدايات 1958-1969', 'The beginnings, 1958-1969', 'euroleague-eras-1958-1969',
             'أول اثنتي عشر نسخة من البطولة، لما كانت الفرق من الاتحاد السوفيتي وإيطاليا وإسبانيا هي الأقوى.',
             'The first twelve editions, when clubs from the Soviet Union, Italy and Spain set the pace.'),
            (1970, 1987, 'عصر الكأس الأوروبية 1970-1987', 'The Champions Cup years, 1970-1987', 'euroleague-eras-1970-1987',
             'سنين طويلة من الهيمنة الإيطالية واليوغسلافية على اللقب قبل ما تبدأ صيغة الفاينال فور.',
             'Long years of Italian and Yugoslav dominance before the Final Four format began.'),
            (1988, 2000, 'الفاينال فور 1988-2000', 'The Final Four, 1988-2000', 'euroleague-eras-1988-2000',
             'من أول فاينال فور سنة 1988 لحد آخر موسم في القرن، وفيه ظهرت أسماء أندية جديدة على اللقب.',
             'From the first Final Four in 1988 to the last season of the century, with new clubs reaching the title.'),
            (2001, 2026, 'الصيغة الحديثة 2001-2026', 'The modern format, 2001-2026', 'euroleague-eras-2001-2026',
             'سنين اليوروباليج بصيغته الحالية: أندية ثابتة برخص طويلة، وفاينال فور في مدينة مختلفة كل سنة.',
             'The EuroLeague in its current shape: licensed clubs and a Final Four in a different city each year.')]
    for y0, y1, ar_name, en_name, slug, ar_lead, en_lead in ERAS:
        rows = [c for c in GAMES if y0 <= _yr(c) <= y1]
        t = count(rows, 'champion', True)[:3]
        made.append(page('p/%s.html' % slug, 'p/%s.html' % slug,
                         '%s | Egy Basketball' % ar_name,
                         'أبطال بطولة أوروبا للأندية في كرة السلة من %d لـ%d: %d نهائي في جدول كامل بالبطل والنتيجة والوصيف، وأكثر نادي تويجًا في الفترة.' % (y0, y1, len(rows)),
                         ar_name,
                         ['<p>%s</p>' % E(ar_lead),
                          '<p>عدد النهائيات في الفترة: %d. أكثر الأندية تويجًا: %s.</p>' % (
                              len(rows), E('، '.join('%s (%d)' % (TA(k), v) for k, v in t))),
                          table(['الموسم', 'البطل', 'النتيجة', 'الوصيف'],
                                [(c['season'], TA(c['champion']), SCORE(c['score']), TA(c['runner_up'])) for c in rows]),
                          '<p><a href="%s">قسم تاريخ اليوروباليج كامل</a> — <a href="/p/euroleague-champions.html">جدول الأبطال من 1958</a></p>' % HUB_AR]))
        made.append(page('en/p/%s.html' % slug, 'p/%s.html' % slug,
                         '%s | Egy Basketball' % en_name,
                         'European champions in basketball from %d to %d: %d finals in a full table with the score and the runner-up, plus the club with the most titles.' % (y0, y1, len(rows)),
                         en_name,
                         ['<p>%s</p>' % E(en_lead),
                          '<p>Finals in this span: %d. Most titles: %s.</p>' % (
                              len(rows), E(', '.join('%s (%d)' % (CA(k), v) for k, v in t))),
                          table(['Season', 'Champion', 'Score', 'Runner-up'],
                                [(c['season'], CA(c['champion']), SCORE(c['score']), CA(c['runner_up'])) for c in rows]),
                          '<p><a href="%s">The full EuroLeague history section</a> - <a href="/en/p/euroleague-champions.html">champions since 1958</a></p>' % HUB_EN], 'en'))

if WHAT in ('all', 'nav'):
    AR_LINK = "<div class='u1'><a href='/p/euroleague-history.html'>تاريخ اليوروباليج</a></div>"
    EN_LINK = "<div class='u1'><a href='/en/p/euroleague-history.html'>EuroLeague history</a></div>"
    n = 0
    for base, link in ((ROOT, AR_LINK), (ROOT + '/p', AR_LINK), (ROOT + '/en', EN_LINK), (ROOT + '/en/p', EN_LINK)):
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
            open(p, 'w', encoding='utf-8').write(s[:m.start()] + link + s[m.start():])
            n += 1
    print('nav pages updated:', n)

print('\n'.join(made))
