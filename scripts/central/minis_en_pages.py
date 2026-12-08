# -*- coding: utf-8 -*-
"""English twin pages for the seven Cairo minis category fixtures pages (U11/U12/U13 boys+girls, U8-U9).
Reuses matches_en.py's own builder restricted to one tournament, then fixes head/h1/hreflang and adds the
category chips bar. Usage: minis_en_pages.py ROOT"""
import sys, os, re, html, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SITE = 'https://egybasketball.com'

PAGES = [
    (17,  'c-u11-girls', 'U11 Girls', 'Cairo U11 Girls Fixtures (Minis)',
     'Cairo under-11 girls basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', True),
    (116, 'c-u11-boys',  'U11 Boys',  'Cairo U11 Boys Fixtures (Minis)',
     'Cairo under-11 boys basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', False),
    (18,  'c-u12-boys',  'U12 Boys',  'Cairo U12 Boys Fixtures (Minis)',
     'Cairo under-12 boys basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', False),
    (19,  'c-u12-girls', 'U12 Girls', 'Cairo U12 Girls Fixtures (Minis)',
     'Cairo under-12 girls basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', True),
    (20,  'c-u13-boys',  'U13 Boys',  'Cairo U13 Boys Fixtures (Minis)',
     'Cairo under-13 boys basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', False),
    (21,  'c-u13-girls', 'U13 Girls', 'Cairo U13 Girls Fixtures (Minis)',
     'Cairo under-13 girls basketball fixtures (minis): every match day by day with the time, the venue and a map link. Foundation age group, so no scores or standings are recorded.', True),
    (117, 'c-u8-u9',     'U8 &amp; U9', 'Cairo U8 and U9 Festival Fixtures (Minis)',
     'Cairo under-8 and under-9 festival fixtures (minis): every match day by day with the time, the venue and a map link. Festival age group, so no scores or standings are recorded.', False),
]

E = lambda x: html.escape(x, quote=True)
base = open('/tmp/central/matches_en.py', encoding='utf-8').read()

CHIP = ('display:inline-block;padding:5px 11px;margin:3px;border-radius:16px;font-size:13px;text-decoration:none;'
        'background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf')
CHIPON = ('display:inline-block;padding:5px 11px;margin:3px;border-radius:16px;font-size:13px;text-decoration:none;'
          'background:#E8590C;color:#fff;font-weight:700')

made = []
for tid, ar_slug, chip, title, desc, girls in PAGES:
    en_slug = 'en-' + ar_slug
    src = base
    anchor = "where m.match_date between ? and ? and (m.status in"
    assert anchor in src, 'query anchor moved'
    src = src.replace(anchor, "where m.tournament_id=%d and m.match_date between ? and ? and (m.status in" % tid, 1)
    src = src.replace("TT='All basketball matches in Egypt: search and filter'", "TT=%r" % title, 1)
    src = src.replace("en-match-center.html", en_slug + '.html')
    src = src.replace('strip=[];panes=[]',
                      'strip=[];panes=[];ON0=next((kk for kk in range(0,DAYS) if (TODAY+datetime.timedelta(days=kk)).isoformat() in M),0)', 1)
    src = src.replace("' on' if k==0", "' on' if k==ON0")
    g = {'__name__': '__main__'}
    exec(compile(src, 'matches_en_' + ar_slug, 'exec'), g)

    p = ROOT + '/en/p/' + en_slug + '.html'
    s = open(p, encoding='utf-8').read()
    en_url = '%s/en/p/%s.html' % (SITE, en_slug)
    ar_url = '%s/p/%s.html' % (SITE, ar_slug)

    s = re.sub(r'<meta[^>]*(?:property=.og:|name=.twitter:|name=.description)[^>]*>\s*', '', s)
    s = re.sub(r"<link[^>]*rel=.(?:canonical|alternate).[^>]*>\s*", '', s)
    meta = ('<meta name="description" content="%s">'
            '<meta property="og:type" content="website"><meta property="og:locale" content="en_US">'
            '<meta property="og:site_name" content="Egy Basketball">'
            '<meta property="og:title" content="%s | Egy Basketball"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s"><meta property="og:image" content="https://egybasketball.com/img/og-default-en.jpg">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s">'
            '<meta name="twitter:description" content="%s"><meta name="twitter:image" content="https://egybasketball.com/img/og-default-en.jpg">'
            '<link rel="canonical" href="%s">'
            '<link rel="alternate" hreflang="ar-EG" href="%s">'
            '<link rel="alternate" hreflang="en" href="%s">'
            '<link rel="alternate" hreflang="x-default" href="%s">'
            '<style>.post-title{display:block!important;font-size:1.4em;margin:1em 0}</style>') % (
        E(desc), E(title), E(desc), en_url, E(title), E(desc), en_url, ar_url, en_url, ar_url)
    s = s.replace('</head>', meta + '</head>', 1)
    s = re.sub(r'<title>[^<]*</title>', '<title>%s | Egy Basketball</title>' % title, s, count=1)
    s = re.sub(r"(<h1 class='post-title entry-title'>)[^<]*", lambda m: m.group(1) + title, s, count=1)

    # category chips bar + Arabic twin link + age-group note (inserted outside the rebuilt <!--MS--> region)
    bar = ['<nav class="ubar" aria-label="Cairo minis categories" style="margin:8px 0 12px">'
           '<b style="display:block;margin-bottom:4px;color:#1B2A41">Cairo minis (U8 to U13) - '
           '<a href="en-minis-cairo.html">all Cairo minis matches</a> - '
           '<a href="../../p/%s.html">العربية</a></b>' % ar_slug]
    for _tid, _ars, _chip, _t, _d, _gl in PAGES:
        on = (_ars == ar_slug)
        bar.append('<a href="%s.html" style="%s"%s>%s</a>' % ('en-' + _ars, CHIPON if on else CHIP,
                                                              ' aria-current="page"' if on else '', _chip))
    bar.append('</nav>')
    note = ('<p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-left:4px solid #E8590C;font-size:14px">'
            '<b>Note: foundation age group - no score is recorded for these matches.</b></p>')
    if girls:
        note += ('<p style="margin:6px 0 10px;padding:8px 12px;background:#FFF4E8;border-left:4px solid #E8590C;font-size:14px">'
                 'Safe sport and protecting female players: <a href="en-safety.html">youth safety and safe sport</a> - '
                 'binding rules and complaint channels for women and girls in sports facilities.</p>')
    # open on the first day that actually has matches (like the English hub)
    import datetime as _dt
    _td = g['TODAY']
    _first = next(((_td + _dt.timedelta(days=kk)).isoformat() for kk in range(0, 60)
                   if (_td + _dt.timedelta(days=kk)).isoformat() in g['M']), None)
    s = re.sub(r'<script data-mgo="1">.*?</script>', '', s, flags=re.S)
    if _first:
        s = s.replace('</body>', '<script data-mgo="1">window.addEventListener("load",function(){setTimeout(function(){'
                                 'var b=document.querySelector(\'.ms .dy[data-d="%s"]\');if(b)b.click()},50)})</script></body>' % _first, 1)
    blk = ''.join(bar) + note
    if '<!--MS-->' in s:
        i = s.find('<!--MS-->')
        s = s[:i] + blk + s[i:]
    else:
        raise SystemExit('MS marker missing in ' + p)

    open(p, 'w', encoding='utf-8').write(s)
    made.append((en_slug, title, sum(len(v) for v in g['M'].values()), len(g['M'])))

# ---- reciprocal side: Arabic twins get hreflang + a visible English link ----
for tid, ar_slug, chip, title, desc, girls in PAGES:
    ap = ROOT + '/p/' + ar_slug + '.html'
    if not os.path.exists(ap):
        print('AR missing', ap); continue
    a = open(ap, encoding='utf-8').read()
    en_url = '%s/en/p/en-%s.html' % (SITE, ar_slug)
    ar_url = '%s/p/%s.html' % (SITE, ar_slug)
    a = re.sub(r'<link[^>]*hreflang[^>]*>\s*', '', a)
    links = ('<link rel="alternate" hreflang="ar-EG" href="%s"><link rel="alternate" hreflang="en" href="%s">'
             '<link rel="alternate" hreflang="x-default" href="%s">') % (ar_url, en_url, ar_url)
    m = re.search(r'<link[^>]*rel="canonical"[^>]*>', a)
    if m:
        a = a[:m.end()] + links + a[m.end():]
    else:
        a = a.replace('</head>', links + '</head>', 1)
    vlink = ('<p class="enlink" style="margin:6px 0 10px;font-size:14px"><a href="en-%s.html" '
             'style="color:#E8590C;font-weight:700;text-decoration:none">English version: %s</a></p>') % (
        ar_slug, title.replace('&amp;', '&'))
    a = re.sub(r'<p class="enlink".*?</p>\s*', '', a, flags=re.S)
    if '<!--MS-->' in a:
        i = a.find('<!--MS-->')
        a = a[:i] + vlink + a[i:]
    open(ap, 'w', encoding='utf-8').write(a)
    print('AR twin linked', ar_slug)

# ---- English hub: chips bar to the seven twins ----
hp = ROOT + '/en/p/en-minis-cairo.html'
h = open(hp, encoding='utf-8').read()
h = re.sub(r'<nav class="ubar" aria-label="Cairo minis categories".*?</nav>\s*', '', h, flags=re.S)
bar = ['<nav class="ubar" aria-label="Cairo minis categories" style="margin:8px 0 12px">'
       '<b style="display:block;margin-bottom:4px;color:#1B2A41">Cairo minis by category - '
       '<a href="../../p/minis-cairo.html">العربية</a></b>']
for _tid, _ars, _chip, _t, _d, _gl in PAGES:
    bar.append('<a href="%s.html" style="%s">%s</a>' % ('en-' + _ars, CHIP, _chip))
bar.append('</nav>')
if '<!--MS-->' in h:
    i = h.find('<!--MS-->')
    h = h[:i] + ''.join(bar) + h[i:]
    open(hp, 'w', encoding='utf-8').write(h)
    print('hub chips added')
else:
    print('HUB MS marker missing')

for x in made:
    print('EN page', x)
