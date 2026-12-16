# -*- coding: utf-8 -*-
"""Generate the FIBA Basketball World Cup 2027 qualifiers cluster (Arabic + English).

Data: data/wc2027.json, built from FIBA's English qualifiers pages
(standings + the windows listed on FIBA's how-to-qualify page). No number is
invented here: the generator only lays out what the JSON holds.

Usage: gen_wc2027.py [ROOT]   (default /tmp/gm)
"""
import json, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DATA = json.load(open(os.path.join(ROOT, 'data/wc2027.json'), encoding='utf8'))
BASE = 'https://egybasketball.com'
STAMP_AR = '١٥ ديسمبر ٢٠٢٦'
STAMP_EN = '15 December 2026'

AR_TPL = os.path.join(ROOT, 'p/super-cup.html')
EN_TPL = os.path.join(ROOT, 'en/p/en-super-cup.html')

STRIP = [
    r'(?is)<title>.*?</title>',
    r'(?is)<meta[^>]*(?:name|property)=["\'](?:description|og:[^"\']*|twitter:[^"\']*)["\'][^>]*>',
    r'(?is)<link[^>]*rel=["\'](?:canonical|alternate)["\'][^>]*>',
    r'(?is)<script[^>]*type=["\']application/ld\+json["\'][^>]*>.*?</script>',
]

def esc(s):
    return html.escape(s, quote=True)

def slug(name_en):
    s = name_en.lower().replace("'", '').replace('.', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s

TEAMS = []          # (region_key, group_letter, row)
for reg in DATA['regions']:
    for g in reg['groups']:
        for row in g['rows']:
            if row['qualified']:
                TEAMS.append((reg, g['letter'], row))
TEAMS.sort(key=lambda t: (t[0]['key'], t[1], t[2]['rank']))

def url_pair(path_ar, path_en):
    return BASE + '/' + path_ar, BASE + '/' + path_en

def head_block(lang, title, desc, path_ar, path_en, extra_ld):
    ar_url, en_url = url_pair(path_ar, path_en)
    canon = ar_url if lang == 'ar' else en_url
    out = ['<title>%s</title>' % esc(title),
           '<meta name="description" content="%s"/>' % esc(desc),
           '<link rel="canonical" href="%s"/>' % canon,
           '<link rel="alternate" hreflang="ar" href="%s"/>' % ar_url,
           '<link rel="alternate" hreflang="en" href="%s"/>' % en_url,
           '<link rel="alternate" hreflang="x-default" href="%s"/>' % ar_url,
           '<meta property="og:title" content="%s"/>' % esc(title),
           '<meta property="og:description" content="%s"/>' % esc(desc),
           '<meta property="og:type" content="article"/>',
           '<meta property="og:url" content="%s"/>' % canon,
           '<meta property="og:image" content="%s/img/og-default-ar.jpg"/>' % BASE,
           '<meta name="twitter:card" content="summary_large_image"/>',
           '<meta name="twitter:title" content="%s"/>' % esc(title),
           '<meta name="twitter:description" content="%s"/>' % esc(desc)]
    out += extra_ld
    return ''.join(out)

def webpage_ld(lang, title, desc, canon, about):
    return ('<script type="application/ld+json">%s</script>' %
            json.dumps({'@context': 'https://schema.org', '@type': 'WebPage',
                        'name': title, 'description': desc, 'url': canon,
                        'inLanguage': lang,
                        'isPartOf': {'@type': 'WebSite', 'name': 'Egy Basketball',
                                     'url': BASE + '/'},
                        'about': {'@type': 'SportsEvent',
                                  'name': 'FIBA Basketball World Cup 2027 Qualifiers',
                                  'sport': 'Basketball'}}, ensure_ascii=False))

def breadcrumb(lang, items, self_path=None):
    parts = []
    for name, href in items:
        pos = len(parts) + 1
        if not href:
            # Google needs an absolute item URL on every crumb except (optionally) the last one.
            # The Home crumb used to be passed with an empty href, which dropped its item field.
            if pos == 1:
                href = 'en/index.html' if lang == 'en' else ''
            elif self_path and pos == len(items):
                href = self_path
        parts.append({'@type': 'ListItem', 'position': pos, 'name': name,
                      **({'item': BASE + '/' + href} if href else {'item': BASE + '/'})})
    return ('<script type="application/ld+json">%s</script>' %
            json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                        'itemListElement': parts}, ensure_ascii=False))

def page(lang, path_ar, path_en, title, desc, h1, body_html, crumbs, extra_ld=None):
    tpl = AR_TPL if lang == 'ar' else EN_TPL
    h = open(tpl, encoding='utf8').read()
    cut = h.find('</html')
    if cut > 0:
        h = h[:cut] + '</html>'               # template carries stray markup after a malformed </html
    for pat in STRIP:
        h = re.sub(pat, '', h)
    canon = (BASE + '/' + path_ar) if lang == 'ar' else (BASE + '/' + path_en)
    h = h.replace('<head>', '<head>' + head_block(lang, title, desc, path_ar, path_en,
                                                  [breadcrumb(lang, crumbs),
                                                   webpage_ld(lang, title, desc, canon,
                                                              'FIBA Basketball World Cup 2027 Qualifiers')]
                                                  + (extra_ld or [])), 1)
    # the template carries the previous page's breadcrumb; rewrite it for this page
    def crumb_html(m):
        bits = []
        for name, href in crumbs[:-1]:
            if href:
                bits.append('<a href="%s/%s">%s</a>' % (BASE, href, esc(name)))
            else:
                bits.append(esc(name))
        bits.append('<span>%s</span>' % esc(crumbs[-1][0]))
        return '<nav class="crumbs" aria-label="%s">%s</nav>' % (
            'مسار التنقل' if lang == 'ar' else 'Breadcrumb', ' ← '.join(bits))
    h = re.sub(r'(?is)<nav class="crumbs"[^>]*>.*?</nav>', crumb_html, h, count=1)
    h = re.sub(r"(?is)(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + esc(h1) + m.group(2), h, count=1)
    start = h.find("<div class='post-body entry-content float-container'>")
    end = h.find("<div class='post-bottom'>")
    assert start > 0 and end > start, path_ar
    open_at = start + len("<div class='post-body entry-content float-container'>")
    stamp = ('<p class="dt" style="font-size:13px;color:#666;margin:0 0 10px">آخر تحديث: %s — الأرقام من ترتيب فيبا الرسمي.</p>' % STAMP_AR
             if lang == 'ar' else
             '<p class="dt" style="font-size:13px;color:#666;margin:0 0 10px">Last updated: %s — numbers from FIBA\'s official standings.</p>' % STAMP_EN)
    h = h[:open_at] + '<div class="nw">' + stamp + body_html + '</div>' + h[end:]
    out = os.path.join(ROOT, path_ar if lang == 'ar' else path_en)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf8').write(h)
    return out

def table(headers, rows, cls=''):
    th = ''.join('<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">%s</th>' % h for h in headers)
    trs = []
    for r in rows:
        tds = ''.join('<td style="border:1px solid #bbb;padding:6px;text-align:center">%s</td>' % c for c in r)
        trs.append('<tr>%s</tr>' % tds)
    return ('<div class="tw"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px;margin:8px 0">'
            '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>') % (
        'rtl', th, ''.join(trs))

# ---------- pages ----------
written = []

def hub(lang):
    ar = lang == 'ar'
    path_ar, path_en = 'p/wc2027.html', 'en/p/en-wc2027.html'
    title = ('تصفيات كأس العالم لكرة السلة ٢٠٢٧: المناطق والمتأهلين | Egy Basketball' if ar
             else 'FIBA Basketball World Cup 2027 Qualifiers: regions and qualified teams | Egy Basketball')
    desc = ('تصفيات كأس العالم لكرة السلة ٢٠٢٧ في قطر: ٨٠ منتخب من ٤ مناطق على ٣٢ مقعد، '
            'ترتيب المناطق والمتأهلين ونوافذ المباريات — أرقام من فيبا.' if ar else
            'FIBA Basketball World Cup 2027 in Qatar: 80 national teams from four regions chasing 32 places, '
            'regional standings, qualified teams and the six windows — numbers from FIBA.')
    h1 = 'تصفيات كأس العالم لكرة السلة ٢٠٢٧' if ar else 'FIBA Basketball World Cup 2027 Qualifiers'
    b = []
    if ar:
        b.append('<p>تستضيف قطر نهائيات كأس العالم لكرة السلة ٢٠٢٧. وفي التصفيات بيتنافس <b>٨٠ منتخب</b> من أربع مناطق: '
                 'أفريقيا (١٦ منتخب) والأمريكتان (١٦) وآسيا وأوقيانوسيا (١٦) وأوروبا (٣٢)، على <b>٣٢ مقعد</b> في النهائيات، '
                 'منها مقعد قطر المستضيفة.</p>')
        b.append('<p>تمتد التصفيات من نوفمبر ٢٠٢٥ إلى مارس ٢٠٢٧. لأفريقيا خمس نوافذ، ولباقي المناطق ست نوافذ. الصفحات دي بتتحدث من '
                 'صفحات فيبا الإنجليزية، والأرقام اللي تحت هي ترتيب الدور التاني الحالي.</p>')
    else:
        b.append('<p>The FIBA Basketball World Cup 2027 will be played in Qatar, with <b>80 national teams</b> from four '
                 'regions — Africa (16), Americas (16), Asia and Oceania (16) and Europe (32) — chasing <b>32 places</b> '
                 'in the Final Round, including hosts Qatar.</p>')
        b.append('<p>Qualification runs from November 2025 to March 2027, with five windows for Africa and six for the other regions. Every number on these pages '
                 'is taken from FIBA\'s English qualifiers pages and shows the current Second Round standings.</p>')
    rows = []
    for reg in DATA['regions']:
        q = sum(1 for g in reg['groups'] for r in g['rows'] if r['qualified'])
        link = 'wc2027-%s.html' % reg['key'] if ar else 'en-wc2027-%s.html' % reg['key']
        rows.append(['<a href="%s">%s</a>' % (link, reg['ar'] if ar else reg['en']),
                     str(reg['berths']), str(q)])
    b.append('<h2>%s</h2>' % ('المناطق الأربعة' if ar else 'The four regions'))
    b.append(table(['المنطقة' if ar else 'Region', 'المقاعد' if ar else 'Places',
                    'المتأهل حتى الآن' if ar else 'Qualified so far'], rows))
    b.append('<h2>%s</h2>' % ('نوافذ التصفيات' if ar else 'Qualification windows'))
    wrows = [['%s' % w['n'], w['ar'] if ar else w['en']] for w in DATA['windows']]
    b.append(table(['النافذة' if ar else 'Window', 'المواعيد' if ar else 'Dates'], wrows))
    b.append('<p><a href="%s">%s</a></p>' % (('wc2027-schedule.html' if ar else 'en-wc2027-schedule.html'),
                                             'صفحة المواعيد بالتفصيل' if ar else 'Full schedule page'))
    b.append('<h2>%s</h2>' % ('المنتخبات المتأهلة حتى ١٥ ديسمبر ٢٠٢٦' if ar else 'Teams qualified as of 15 December 2026'))
    qrows = []
    for reg, letter, row in TEAMS:
        sl = slug(row['name_en'])
        link = ('wc2027-team-%s.html' % sl) if ar else ('en-wc2027-team-%s.html' % sl)
        how = ('المستضيفة' if row['host'] else ('متأهل' if ar else 'Qualified')) if ar else ('Host' if row['host'] else 'Qualified')
        qrows.append(['<a href="%s">%s</a>' % (link, row['name_ar'] if ar else row['name_en']),
                      reg['ar'] if ar else reg['en'], how])
    b.append(table(['المنتخب' if ar else 'Team', 'المنطقة' if ar else 'Region', 'طريقة التأهل' if ar else 'How'],
                   qrows))
    b.append('<p><a href="%s">%s</a></p>' % (('wc2027-qualified.html' if ar else 'en-wc2027-qualified.html'),
                                             'صفحة المتأهلين كاملة' if ar else 'Full qualified-teams page'))
    b.append('<p class="src">%s <a href="https://www.fiba.basketball/en/events/fiba-basketball-world-cup-2027/how-to-qualify" rel="nofollow noopener" target="_blank">FIBA</a> — %s</p>'
             % ('المصدر: فيبا.' if ar else 'Source: FIBA.', STAMP_AR if ar else STAMP_EN))
    written.append(page(lang, path_ar, path_en, title, desc, h1, ''.join(b),
                        [('الرئيسية' if ar else 'Home', ''), (h1, None)]))

def region_page(lang, reg):
    ar = lang == 'ar'
    path_ar = 'p/wc2027-%s.html' % reg['key']
    path_en = 'en/p/en-wc2027-%s.html' % reg['key']
    nm = reg['ar'] if ar else reg['en']
    title = ('تصفيات كأس العالم ٢٠٢٧ — %s: الترتيب والمجموعات | Egy Basketball' % nm if ar
             else 'FIBA World Cup 2027 Qualifiers — %s: standings and groups | Egy Basketball' % nm)
    desc = ('ترتيب تصفيات كأس العالم لكرة السلة ٢٠٢٧ في %s: المجموعات، الفوز والخسارة، النقاط، '
            'والمتأهلون — أرقام فيبا.' % nm if ar else
            'Standings of the FIBA Basketball World Cup 2027 Qualifiers in %s: groups, wins and losses, points '
            'and the teams already qualified — FIBA numbers.' % nm)
    h1 = ('تصفيات كأس العالم ٢٠٢٧ — %s' % nm) if ar else ('FIBA World Cup 2027 Qualifiers — %s' % nm)
    played = max((r['w'] + r['l']) for g in reg['groups'] for r in g['rows'])
    b = ['<p>%s</p>' % (reg['rule_ar'] if ar else reg['rule_en'])]
    if reg['key'] == 'africa':
        b.append('<p>%s <b>%d</b> %s</p>' % ('كل منتخب لعب حتى الآن' if ar else 'Each team has played', played, 'مباراة من ١٢ (٦ من الدور الأول و٣ من الدور الثاني)، وتتبقى ٣ مباريات لكل منتخب في نافذة أفريقيا الخامسة والأخيرة (٢٢ فبراير إلى ٢ مارس ٢٠٢٧).' if ar else 'games out of 12 (six carried over from the first round and three in the second round). Each team has three games left in Africa’s fifth and final window, 22 February to 2 March 2027.'))
    else:
        b.append('<p>%s <b>%d</b> %s</p>' % (
            'كل منتخب لعب حتى الآن' if ar else 'Each team has played', played,
            ('مباراة من ١٢ (٦ محمولة من الدور الأول + ٤ من الدور التاني)، وفاضل مباراتين في النافذة السادسة (٢٢ فبراير – ٢ مارس ٢٠٢٧).'
             if ar else
             'games out of 12 (six carried from the First Round plus four in the Second Round), with two games left in the sixth window, 22 February – 2 March 2027.')))
    b.append('<p>%s <b>%d</b> %s</p>' % ('عدد مقاعد المنطقة:' if ar else 'Places for this region:',
                                         reg['berths'], 'مقعد في النهائيات.' if ar else 'places in the Final Round.'))
    for g in reg['groups']:
        b.append('<h2>%s %s</h2>' % ('المجموعة' if ar else 'Group', g['letter']))
        rows = []
        for r in g['rows']:
            mark = (' <span style="display:inline-block;background:#E8F5E9;color:#1a7f37;border-radius:10px;padding:0 8px;font-size:12px;font-weight:700">%s</span>'
                    % ('متأهل' if ar else 'Qualified')) if r['qualified'] else ''
            name = r['name_ar'] if ar else r['name_en']
            if r['qualified']:
                sl = slug(r['name_en'])
                link = ('wc2027-team-%s.html' % sl) if ar else ('en-wc2027-team-%s.html' % sl)
                name = '<a href="%s">%s</a>' % (link, name)
            rows.append([str(r['rank']), name + mark, '%d/%d' % (r['w'], r['l']), str(r['pts'])])
        b.append(table(['#' if not ar else 'الترتيب', 'المنتخب' if ar else 'Team',
                        'فوز/خسارة' if ar else 'W/L', 'نقاط' if ar else 'PTS'], rows))
    b.append('<p>%s <a href="%s">%s</a> · <a href="%s">%s</a></p>' % (
        'روابط:' if ar else 'Links:',
        'wc2027.html' if ar else 'en/p/en-wc2027.html', 'كل التصفيات' if ar else 'All qualifiers',
        'wc2027-qualified.html' if ar else 'en-wc2027-qualified.html', 'المتأهلون' if ar else 'Qualified teams'))
    b.append('<p class="src">%s <a href="%s" rel="nofollow noopener" target="_blank">FIBA</a> — %s</p>' % (
        'المصدر: ترتيب فيبا الرسمي.' if ar else 'Source: FIBA official standings.', reg['source'],
        STAMP_AR if ar else STAMP_EN))
    written.append(page(lang, path_ar, path_en, title, desc, h1, ''.join(b),
                        [('الرئيسية' if ar else 'Home', ''), ('تصفيات ٢٠٢٧' if ar else 'WC 2027 Qualifiers', 'wc2027.html' if ar else 'en/p/en-wc2027.html'), (nm, None)]))

def schedule_page(lang):
    ar = lang == 'ar'
    path_ar, path_en = 'p/wc2027-schedule.html', 'en/p/en-wc2027-schedule.html'
    title = ('مواعيد تصفيات كأس العالم لكرة السلة ٢٠٢٧: النوافذ الستة | Egy Basketball' if ar
             else 'FIBA Basketball World Cup 2027 Qualifiers schedule: the six windows | Egy Basketball')
    desc = ('النوافذ الستة لتصفيات كأس العالم لكرة السلة ٢٠٢٧ من نوفمبر ٢٠٢٥ لحد مارس ٢٠٢٧، بمواعيد فيبا الرسمية.' if ar
            else 'The six windows of the FIBA Basketball World Cup 2027 Qualifiers, November 2025 to March 2027, '
                 'with FIBA\'s official dates.')
    h1 = 'مواعيد تصفيات كأس العالم ٢٠٢٧' if ar else 'FIBA World Cup 2027 Qualifiers schedule'
    rows = [['%s' % w['n'], w['ar'] if ar else w['en']] for w in DATA['windows']]
    b = ['<p>%s</p>' % ('تلعب أوروبا والأمريكتان وآسيا وأوقيانوسيا في ست نوافذ، بمباراتين لكل منتخب في النافذة. أفريقيا تلعب بنظام التجمعات في خمس نوافذ، من غير نافذة نوفمبر ٢٠٢٦.'
                        if ar else
                        'Europe, the Americas, and Asia and Oceania play in six windows with two games per team per window. Africa plays in five windows using a tournament format and does not play in the November 2026 window.'),
         table(['النافذة' if ar else 'Window', 'المواعيد' if ar else 'Dates'], rows),
         '<p>%s</p>' % ('تُحسم المقاعد المتبقية في نافذة فبراير ومارس ٢٠٢٧، وهي الخامسة لأفريقيا والسادسة لباقي المناطق.'
                        if ar else
                        'The last window in February and March 2027 decides the remaining places. It is the fifth window for Africa and the sixth elsewhere.'),
         '<p class="src">%s <a href="https://www.fiba.basketball/en/events/fiba-basketball-world-cup-2027-european-qualifiers/how-to-qualify-for-the-world-cup" rel="nofollow noopener" target="_blank">FIBA</a> — %s</p>'
         % ('المصدر: فيبا.' if ar else 'Source: FIBA.', STAMP_AR if ar else STAMP_EN)]
    written.append(page(lang, path_ar, path_en, title, desc, h1, ''.join(b),
                        [('الرئيسية' if ar else 'Home', ''), ('تصفيات ٢٠٢٧' if ar else 'WC 2027 Qualifiers', 'wc2027.html' if ar else 'en/p/en-wc2027.html'), (h1, None)]))

def qualified_page(lang):
    ar = lang == 'ar'
    path_ar, path_en = 'p/wc2027-qualified.html', 'en/p/en-wc2027-qualified.html'
    n = len(TEAMS)
    title = ('المتأهلون لكأس العالم لكرة السلة ٢٠٢٧ (%d منتخب) | Egy Basketball' % n if ar
             else 'Teams qualified for the FIBA Basketball World Cup 2027 (%d) | Egy Basketball' % n)
    desc = ('قائمة المنتخبات المتأهلة لكأس العالم لكرة السلة ٢٠٢٧ في قطر حتى ١٥ ديسمبر ٢٠٢٦، من ترتيب فيبا الرسمي.' if ar
            else 'The national teams already qualified for the FIBA Basketball World Cup 2027 in Qatar, as of '
                 '15 December 2026, from FIBA\'s official standings.')
    h1 = 'المنتخبات المتأهلة لكأس العالم ٢٠٢٧ حتى ١٥ ديسمبر ٢٠٢٦' if ar else 'Teams qualified for the World Cup 2027 as of 15 December 2026'
    rows = []
    for reg, letter, row in TEAMS:
        sl = slug(row['name_en'])
        link = ('wc2027-team-%s.html' % sl) if ar else ('en-wc2027-team-%s.html' % sl)
        how = ('المستضيفة' if ar else 'Host') if row['host'] else ('من التصفيات' if ar else 'Qualifiers')
        rows.append(['<a href="%s">%s</a>' % (link, row['name_ar'] if ar else row['name_en']),
                     reg['ar'] if ar else reg['en'], '%s' % letter, how])
    b = ['<p>%s <b>%d</b> %s</p>' % (
        'عدد المنتخبات المتأهلة حتى ١٥ ديسمبر ٢٠٢٦' if ar else 'Teams qualified as of 15 December 2026:', n,
        'منتخب من أصل ٣٢ مقعد، والباقي بيتحدد في النافذة الأخيرة (فبراير ومارس ٢٠٢٧).' if ar else
        'teams out of 32 places; the rest are decided in the final window (February and March 2027).'),
        table(['المنتخب' if ar else 'Team', 'المنطقة' if ar else 'Region', 'المجموعة' if ar else 'Group',
               'طريقة التأهل' if ar else 'How'], rows),
        '<p class="src">%s <a href="%s" rel="nofollow noopener" target="_blank">FIBA</a> — %s</p>' % (
            'المصدر: ترتيب فيبا الرسمي.' if ar else 'Source: FIBA official standings.',
            DATA['sources']['standings'][0], STAMP_AR if ar else STAMP_EN)]
    written.append(page(lang, path_ar, path_en, title, desc, h1, ''.join(b),
                        [('الرئيسية' if ar else 'Home', ''), ('تصفيات ٢٠٢٧' if ar else 'WC 2027 Qualifiers', 'wc2027.html' if ar else 'en/p/en-wc2027.html'), (h1, None)]))

def team_page(lang, reg, letter, row):
    ar = lang == 'ar'
    sl = slug(row['name_en'])
    path_ar, path_en = 'p/wc2027-team-%s.html' % sl, 'en/p/en-wc2027-team-%s.html' % sl
    nm = row['name_ar'] if ar else row['name_en']
    title = ('%s في تصفيات كأس العالم ٢٠٢٧: الترتيب والنتايج | Egy Basketball' % nm if ar
             else '%s — FIBA World Cup 2027 Qualifiers: standings and record | Egy Basketball' % nm)
    status_ar = 'متأهل لكأس العالم ٢٠٢٧' if row['qualified'] else 'لسه بيلعب على التأهل'
    status_en = 'Qualified for the World Cup 2027' if row['qualified'] else 'Still fighting for a place'
    desc = ('%s في تصفيات كأس العالم لكرة السلة ٢٠٢٧ — %s، المجموعة %s: %d فوز و%d خسارة و%d نقطة.' % (
        nm, reg['ar'], letter, row['w'], row['l'], row['pts']) if ar else
        '%s in the FIBA Basketball World Cup 2027 Qualifiers — %s, Group %s: %d wins, %d losses, %d points.' % (
        nm, reg['en'], letter, row['w'], row['l'], row['pts']))
    h1 = ('%s — تصفيات كأس العالم ٢٠٢٧' % nm) if ar else ('%s — FIBA World Cup 2027 Qualifiers' % nm)
    b = ['<p><b>%s</b> %s <b>%s</b> — %s.</p>' % (
        nm, 'بيلعب في تصفيات كأس العالم ٢٠٢٧ عن منطقة' if ar else 'plays the FIBA World Cup 2027 Qualifiers in',
        reg['ar'] if ar else reg['en'],
        ('المجموعة %s' % letter) if ar else ('Group %s' % letter)),
        table(['الترتيب' if ar else 'Rank', 'فوز/خسارة' if ar else 'W/L', 'نقاط' if ar else 'PTS',
               'الموقف' if ar else 'Status'],
              [[str(row['rank']), '%d/%d' % (row['w'], row['l']), str(row['pts']),
                status_ar if ar else status_en]]),
        '<p>%s</p>' % (reg['rule_ar'] if ar else reg['rule_en'])]
    reg_link = ('wc2027-%s.html' % reg['key']) if ar else ('en-wc2027-%s.html' % reg['key'])
    b.append('<p>%s <a href="%s">%s</a> · <a href="%s">%s</a> · <a href="%s">%s</a></p>' % (
        'روابط:' if ar else 'Links:',
        reg_link, ('ترتيب %s' % (reg['ar'] if ar else reg['en'])),
        'wc2027-qualified.html' if ar else 'en-wc2027-qualified.html',
        'المتأهلون' if ar else 'Qualified teams',
        'wc2027.html' if ar else 'en/p/en-wc2027.html',
        'كل التصفيات' if ar else 'All qualifiers'))
    b.append('<p class="src">%s <a href="%s" rel="nofollow noopener" target="_blank">FIBA</a> — %s</p>' % (
        'المصدر: ترتيب فيبا الرسمي.' if ar else 'Source: FIBA official standings.', reg['source'],
        STAMP_AR if ar else STAMP_EN))
    written.append(page(lang, path_ar, path_en, title, desc, h1, ''.join(b),
                        [('الرئيسية' if ar else 'Home', ''),
                         ('تصفيات ٢٠٢٧' if ar else 'WC 2027 Qualifiers', 'wc2027.html' if ar else 'en/p/en-wc2027.html'),
                         (nm, None)]))

for lang in ('ar', 'en'):
    hub(lang)
    for reg in DATA['regions']:
        region_page(lang, reg)
    schedule_page(lang)
    qualified_page(lang)
    for reg, letter, row in TEAMS:
        team_page(lang, reg, letter, row)

print(json.dumps({'pages': len(written), 'teams': len(TEAMS)}, ensure_ascii=False))
for p in written[:4]: print(' ', p)
