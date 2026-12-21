# -*- coding: utf-8 -*-
"""قسم «صناعة الأبطال» — صفحة السلسلة (عربي + إنجليزي) + لينكات من صفحة الكابتن إسلام الكيلاني
ومن قائمة المجتمع على كل صفحات الموقع.

Usage: champions_series.py ROOT
Idempotent: rewrites the two pages from the site's own shell, inserts the menu link only where it
is missing, and repairs the coach page's canonical / hreflang / share block / post title.

Episode 1 only. Nothing about any other episode is written here.
"""
import io, os, re, sys, html, json, urllib.parse

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')

AR_SLUG = 'p/making-champions.html'
EN_SLUG = 'en/p/en-making-champions.html'
AR_URL = 'https://egybasketball.com/' + AR_SLUG
EN_URL = 'https://egybasketball.com/' + EN_SLUG

COACH_AR = 'p/coach-010978.html'
COACH_EN = 'en/p/en-coach-010978.html'
COACH_AR_URL = 'https://egybasketball.com/' + COACH_AR
COACH_EN_URL = 'https://egybasketball.com/' + COACH_EN

PHOTO = 'img/champions-islam-elkilany.jpg'   # dropped in when a portrait is supplied
PHOTO_OG = 'https://egybasketball.com/' + PHOTO

EP_DATE_AR = '٢١ ديسمبر ٢٠٢٦'
EP_DATE_EN = '21 December 2026'
EP_DATE_ISO = '2026-12-21'
EP_LEN = '٢:٠٨'
EP_LEN_EN = '2:08'

TITLE_AR = 'صناعة الأبطال: حلقات تكريم مدربي ولاعبي كرة السلة المصرية | Egy Basketball'
DESC_AR = 'سلسلة حلقات من Egy Basketball عن مدربين ولاعبين وصنّاع إنجاز في كرة السلة المصرية. الحلقة الأولى: كابتن إسلام الكيلاني، المدير الفني لسيدات الأهلي.'
TITLE_EN = 'Making Champions: Egyptian basketball tribute episodes | Egy Basketball'
DESC_EN = 'A tribute series from Egy Basketball on the coaches, players and achievers of Egyptian basketball. Episode 1: Captain Islam El Kilani, head coach of Al Ahly women.'

CSS = """<style data-mch="1">
.mch{max-width:820px;margin:0 auto;font-family:inherit}
article.post-outer-container h1.post-title{display:block!important;color:#1B2A41!important;font-size:27px!important;font-weight:800;line-height:1.4;margin:4px 0 10px}
.mch .lead{font-size:17px;line-height:1.95;color:#1B2A41;margin:0 0 4px}
.mch h2{color:#1B2A41;font-size:22px;margin:18px 0 10px;background:none}
.mch-grid{display:grid;grid-template-columns:1fr;gap:16px;margin:0 0 10px}
.mch-card{display:flex;gap:16px;border:2px solid #E8590C;border-radius:16px;background:#FFF4E8;padding:14px;margin:0}
.mch-ph{flex:0 0 140px;width:140px;height:170px;border-radius:12px;overflow:hidden;background:#1B2A41;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:30px;letter-spacing:1px}
.mch-ph img{width:100%;height:100%;object-fit:cover;display:block;border:0}
.mch-body{min-width:0;flex:1}
.mch-ep{display:inline-block;background:#E8590C;color:#fff;border-radius:20px;padding:1px 11px;font-size:11px;font-weight:800}
.mch-card h3{background:none!important;color:#1B2A41!important;padding:0!important;border-radius:0!important;margin:8px 0 5px!important;font-size:22px!important;line-height:1.4!important}
.mch-card h3 a{color:#1B2A41!important;text-decoration:none;font-weight:800}
.mch-card p{margin:0 0 9px;font-size:15px;line-height:1.9;color:#1B2A41}
.mch-meta{font-size:13px;color:#8a6d3b;font-weight:700;margin:0 0 10px}
.mch-links{display:flex;gap:8px;flex-wrap:wrap}
.mch-btn{display:inline-block;background:#1B2A41;color:#fff!important;border-radius:10px;padding:7px 14px;font-size:13.5px;font-weight:800;text-decoration:none;white-space:nowrap}
.mch-btn.vid{background:#E8590C}
.mch-note{font-size:13px;color:#6b7280;line-height:1.8;margin:12px 0 0}
.mchbox{border:2px solid #E8590C;border-radius:14px;background:#FFF4E8;padding:12px 14px;margin:14px 0}
.mchbox .k{display:inline-block;background:#E8590C;color:#fff;border-radius:20px;padding:1px 10px;font-size:11px;font-weight:800;margin-bottom:6px}
.mchbox a.big{display:block;color:#1B2A41!important;font-weight:800;font-size:17px;line-height:1.5;text-decoration:none}
.mchbox span.d{display:block;font-size:13px;color:#8a6d3b;margin-top:4px;line-height:1.7}
@media(max-width:560px){.mch-card{flex-direction:column}.mch-ph{width:100%;flex-basis:auto;height:200px}article.post-outer-container h1.post-title{font-size:23px!important}}
</style>"""


def photo_block(alt, initials):
    if os.path.exists(os.path.join(ROOT, PHOTO)):
        return "<img src='/%s' alt='%s' loading='lazy'>" % (PHOTO, alt)
    return '<span aria-hidden="true">%s</span>' % initials


def ar_body():
    return CSS + """
<div class="mch" dir="rtl">
<p class="lead">سلسلة حلقات من Egy Basketball عن الناس اللي بتصنع أبطال كرة السلة في مصر: مدربين ولاعبين وصنّاع إنجاز. كل حلقة فيلم قصير عن مسيرة واحد منهم، مش عن لحظة فوز واحدة، وبتتجمع هنا مع صفحته على الموقع.</p>
<h2>الحلقات</h2>
<div class="mch-grid">
<article class="mch-card">
<div class="mch-ph">%(ph)s</div>
<div class="mch-body">
<span class="mch-ep">الحلقة الأولى</span>
<h3><a href="%(coach)s">كابتن إسلام الكيلاني</a></h3>
<p>قاد سيدات الأهلي للقب إفريقيا للأندية ٢٠٢٦، بعد مسيرة بدأت مع ناشئي الأهلي سنة ٢٠١٨.</p>
<div class="mch-meta">%(date)s · فيلم <bdi dir="ltr">%(len)s</bdi></div>
<div class="mch-links"><a class="mch-btn" href="%(coach)s">صفحته على الموقع</a></div>
</div>
</article>
</div>
<p class="note">الحلقات بتنزل على صفحات الموقع على السوشيال، وبتتجمع هنا.</p>
</div>""" % dict(ph=photo_block('كابتن إسلام الكيلاني', 'إ.ك'), coach='coach-010978.html',
                date=EP_DATE_AR, len=EP_LEN)


def en_body():
    return CSS + """
<div class="mch" dir="ltr">
<p class="lead">A tribute series from Egy Basketball on the people who make Egyptian basketball champions: coaches, players and achievers. Each episode is a short film about one of them, their whole career rather than a single win, collected here with their page on the site.</p>
<h2>Episodes</h2>
<div class="mch-grid">
<article class="mch-card">
<div class="mch-ph">%(ph)s</div>
<div class="mch-body">
<span class="mch-ep">Episode 1</span>
<h3><a href="%(coach)s">Captain Islam El Kilani</a></h3>
<p>Led Al Ahly women to the 2026 Women's Basketball League Africa title, after a career that began with Al Ahly's youth teams in 2018.</p>
<div class="mch-meta">%(date)s · %(len)s film</div>
<div class="mch-links"><a class="mch-btn" href="%(coach)s">His page on the site</a></div>
</div>
</article>
</div>
<p class="note">Episodes are published on the site's social pages and collected here.</p>
</div>""" % dict(ph=photo_block('Captain Islam El Kilani', 'IK'), coach='en-coach-010978.html',
                date=EP_DATE_EN, len=EP_LEN_EN)


def jsonld(lang):
    if lang == 'ar':
        url, name, crumb = AR_URL, 'صناعة الأبطال', 'صناعة الأبطال'
        ep = 'الحلقة الأولى: كابتن إسلام الكيلاني'
        person = {'@type': 'Person', 'name': 'إسلام الكيلاني', 'url': COACH_AR_URL}
        home, homel = 'https://egybasketball.com/', 'الرئيسية'
    else:
        url, name, crumb = EN_URL, 'Making Champions', 'Making Champions'
        ep = 'Episode 1: Captain Islam El Kilani'
        person = {'@type': 'Person', 'name': 'Islam El Kilani', 'url': COACH_EN_URL}
        home, homel = 'https://egybasketball.com/en/index.html', 'Home'
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": homel, "item": home},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]},
        {"@type": "CollectionPage", "name": name, "url": url, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "Egy Basketball", "url": 'https://egybasketball.com/'},
         "hasPart": [{"@type": "CreativeWork", "name": ep, "datePublished": EP_DATE_ISO,
                      "about": person}]}]}
    return "<script type='application/ld+json'>%s</script>" % json.dumps(data, ensure_ascii=False)


def share_block(lang, url, title):
    q = urllib.parse.quote(title + '\n' + url, safe='')
    cp = 'نسخ الرابط' if lang == 'ar' else 'Copy link'
    ok = '✓ تم النسخ' if lang == 'ar' else '✓ Copied'
    wa = '📲 واتساب' if lang == 'ar' else '📲 WhatsApp'
    fb = 'فيسبوك' if lang == 'ar' else 'Facebook'
    xx = 'إكس' if lang == 'ar' else 'X'
    t = html.escape(title, quote=True)
    return ('<!--SHR--><div class="nsh"><a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=%s&amp;url=%s">%s</a>'
            '<button type="button" class="cp" data-u="%s" data-t="%s" data-l="%s" data-ok="%s">🔗 %s</button></div>'
            % (q, wa, url, fb, q, url, xx, url, t, cp, ok, cp))


def drop_featured(s):
    m = '<!--FEATURED-COACHES-->'
    i = s.find(m)
    if i < 0:
        return s
    c = s.find('<!--/FEATURED-COACHES-->', i)
    if c > 0:
        return s[:i] + s[c + len('<!--/FEATURED-COACHES-->'):]
    j = s.find('<section id="featured-profiles"', i)
    k = s.find('</section>', j)
    if j > 0 and k > 0:
        return s[:i] + s[k + len('</section>'):]
    return s


def build_page(shell, out, lang, title, desc, body, url):
    s = io.open(shell, encoding='utf-8').read()
    s = drop_featured(s)

    def sub1(pat, repl):
        nonlocal s
        s2, n = re.subn(pat, lambda m: repl, s, count=1)
        if n == 0:
            raise SystemExit('missing pattern %s in %s' % (pat, shell))
        s = s2

    e = lambda t, q=False: html.escape(t, quote=q)
    sub1(r'<title>[^<]*</title>', '<title>%s</title>' % e(title))
    sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % e(desc, True))
    sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % e(title, True))
    sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % e(desc, True))
    sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url)
    sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url)
    ogimg = PHOTO_OG if os.path.exists(os.path.join(ROOT, PHOTO)) else 'https://egybasketball.com/img/og-cover.jpg'
    s = re.sub(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="%s">' % ogimg, s, count=1)
    s = re.sub(r'<meta name="twitter:image" content="[^"]*">', '<meta name="twitter:image" content="%s">' % ogimg, s, count=1)
    s = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % e(title, True), s, count=1)
    s = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % e(desc, True), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', s)
    hl = ('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
          '<link rel="alternate" hreflang="x-default" href="%s"/>' % (AR_URL, EN_URL, AR_URL))
    s = s.replace('</head>', hl + '</head>', 1)
    s = re.sub(r"<script type='application/ld\+json'>\{\"@context\":\"https://schema\.org\",\"@type\":\"BreadcrumbList\".*?</script>", '', s, count=1, flags=re.S)
    s = s.replace('</head>', jsonld(lang) + '</head>', 1)

    s = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>",
               "<h1 class='post-title entry-title'>%s</h1>" % ('صناعة الأبطال' if lang == 'ar' else 'Making Champions'),
               s, count=1, flags=re.S)

    i = s.find("class='post-body entry-content float-container'")
    j = s.find('<!--SHR-->', i)
    k = s.find("<div class='post-bottom'>", j)
    if min(i, j, k) < 0:
        raise SystemExit('body markers missing in %s' % shell)
    gt = s.find('>', i) + 1
    s = s[:gt] + body + share_block(lang, url, title) + s[k:]
    io.open(out, 'w', encoding='utf-8').write(s)
    print('wrote %s (%d bytes)' % (os.path.relpath(out, ROOT), len(s)))


build_page(ROOT + '/p/coaches.html', ROOT + '/' + AR_SLUG, 'ar', TITLE_AR, DESC_AR, ar_body(), AR_URL)
build_page(ROOT + '/en/p/en-coaches.html', ROOT + '/' + EN_SLUG, 'en', TITLE_EN, DESC_EN, en_body(), EN_URL)

# ---------------------------------------------------------------- coach page: repair + link box
STYLE_BOX = ('<style data-mchbox="1">.mchbox{border:2px solid #E8590C;border-radius:14px;background:#FFF4E8;'
             'padding:12px 14px;margin:14px 0}.mchbox .k{display:inline-block;background:#E8590C;color:#fff;'
             'border-radius:20px;padding:1px 10px;font-size:11px;font-weight:800;margin-bottom:6px}'
             '.mchbox a.big{display:block;color:#1B2A41!important;font-weight:800;font-size:17px;line-height:1.5;'
             'text-decoration:none}.mchbox span.d{display:block;font-size:13px;color:#8a6d3b;margin-top:4px;'
             'line-height:1.7}</style>')
BOX_AR = ("<div class=\"mchbox\" dir=\"rtl\"><span class=\"k\">صناعة الأبطال</span>"
          "<a class=\"big\" href=\"making-champions.html\">الحلقة الأولى عن كابتن إسلام الكيلاني</a>"
          "<span class=\"d\">سلسلة حلقات Egy Basketball التكريمية لمدربي ولاعبي كرة السلة المصرية.</span></div>")
BOX_EN = ("<div class=\"mchbox\" dir=\"ltr\"><span class=\"k\">Making Champions</span>"
          "<a class=\"big\" href=\"en-making-champions.html\">Episode 1 is about Captain Islam El Kilani</a>"
          "<span class=\"d\">Egy Basketball's tribute series for Egyptian basketball coaches and players.</span></div>")


def fix_coach(path, lang, url, title, desc, crumb_name, box, intro_marker):
    p = os.path.join(ROOT, path)
    s = io.open(p, encoding='utf-8').read()
    orig = s
    e = lambda t, q=False: html.escape(t, quote=q)
    # stale SEO cluster copied from the shell page (wrong canonical, description, og/twitter titles)
    i = s.find('<link data-seo="1" rel="canonical"')
    j = s.find('<!--seo-pass-->', i) if i > 0 else -1
    if i > 0 and j > i:
        block = ('<meta name="description" content="%s"><meta property="og:type" content="website">'
                 '<meta property="og:url" content="%s"><meta property="og:locale" content="%s">'
                 '<meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">'
                 % (e(desc, True), url, 'ar_EG' if lang == 'ar' else 'en_US', e(title, True), e(desc, True)))
        s = s[:i] + block + s[j:]
    # exactly one canonical
    s = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '', s)
    s = s.replace('</head>', '<link rel="canonical" href="%s"></head>' % url, 1)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', s)
    hl = ('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
          '<link rel="alternate" hreflang="x-default" href="%s"/>' % (COACH_AR_URL, COACH_EN_URL, COACH_AR_URL))
    s = s.replace('</head>', hl + '</head>', 1)
    s = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>",
               "<h1 class='post-title entry-title'>%s</h1>" % e(title), s, count=1, flags=re.S)
    # breadcrumb entries still named after the coach the page was copied from
    def _fix_crumb(m):
        return ('{"@type":"ListItem","position":%s,"name":"%s","item":"%s"}'
                % (m.group(1), e(crumb_name, True), url))
    s = re.sub(r'\{"@type":"ListItem","position":(\d),"name":"[^"]*(?:Ali Samir|كريم اشرف)[^"]*","item":"[^"]*"\}',
               _fix_crumb, s)
    # Blogger share widget still titled with the other coach's name
    s = re.sub(r"data-title='[^']*'", lambda m: "data-title='%s'" % e(title, True), s)
    i = s.find('<!--SHR-->')
    k = s.find("<div class='post-bottom'>", i)
    if i > 0 and k > i:
        s = s[:i] + share_block(lang, url, title) + s[k:]
    if 'mchbox' not in s:
        m = re.search(intro_marker, s)
        if not m:
            raise SystemExit('intro paragraph not found in %s' % path)
        s = s[:m.end()] + STYLE_BOX + box + s[m.end():]
    if s != orig:
        io.open(p, 'w', encoding='utf-8').write(s)
        print('fixed', path)
    else:
        print('unchanged', path)


fix_coach(COACH_AR, 'ar', COACH_AR_URL, 'كابتن إسلام الكيلاني: مدرب كرة سلة | Egy Basketball',
          'إسلام الكيلاني، المدير الفني لفريق سيدات النادي الأهلي، ومسيرته مع قطاعات الأهلي والمنتخبات المصرية.',
          'كابتن إسلام الكيلاني', BOX_AR, r'<p><b>إسلام محمد عبد الحميد كيلاني</b>.*?</p>')
fix_coach(COACH_EN, 'en', COACH_EN_URL, 'Captain Islam El Kilani: Basketball Coach | Egy Basketball',
          'Islam El Kilani, head coach of Al Ahly women, and his career in Al Ahly age groups and Egypt national teams.',
          'Captain Islam El Kilani', BOX_EN, r'<p><b>Islam Mohamed Abdel Hamid Kilani</b>.*?</p>')

# ---------------------------------------------------------------- menu: المجتمع / Community on every page
LINK = {'ar': 'صناعة الأبطال', 'en': 'Making Champions'}
SUM = {'ar': '<summary>المجتمع</summary>', 'en': '<summary>Community</summary>'}
TARGET = {'ar': AR_SLUG, 'en': EN_SLUG}

changed = 0
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        try:
            s = io.open(p, encoding='utf-8').read()
        except Exception:
            continue
        lang = 'en' if '<summary>Community</summary>' in s else ('ar' if '<summary>المجتمع</summary>' in s else None)
        if not lang:
            continue
        sm = SUM[lang]
        i = s.find(sm)
        j = s.find("<div class='sub'>", i)
        q = "'"
        if j < 0:
            j = s.find('<div class="sub">', i)
            q = '"'
        if i < 0 or j < 0:
            continue
        k = s.find('</div>', j)
        if k < 0:
            continue
        rel = os.path.relpath(os.path.join(ROOT, TARGET[lang]), dp)
        add = ('<a href=%s%s%s>%s</a>' % (q, rel, q, LINK[lang]))
        if add in s:
            continue
        s = s[:k] + add + s[k:]
        io.open(p, 'w', encoding='utf-8').write(s)
        changed += 1
print('menu link added on %d pages' % changed)

# ---------------------------------------------------------------- sitemap
sm = os.path.join(ROOT, 'sitemap-pages.xml')
if os.path.exists(sm):
    s = io.open(sm, encoding='utf-8').read()
    add = ''
    for u in (AR_URL, EN_URL):
        if u + '</loc>' not in s:
            add += '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, EP_DATE_ISO)
    if add:
        s = s.replace('</urlset>', add + '</urlset>')
        io.open(sm, 'w', encoding='utf-8').write(s)
        print('sitemap: added %d urls' % add.count('<url>'))
    else:
        print('sitemap: already present')

# ---------------------------------------------------------------- keep nav4.py in step
n4 = os.path.join(ROOT, 'scripts/central/nav4.py')
if os.path.exists(n4):
    s = io.open(n4, encoding='utf-8').read()
    o = s
    s = s.replace("aa('p/executives.html','التنفيذيين')])",
                  "aa('p/executives.html','التنفيذيين'),aa('p/making-champions.html','صناعة الأبطال')])", 1)
    s = s.replace("co=sec('Community',[a('coach','Coaches'),a('ref','Referees and officials')])",
                  "co=sec('Community',[a('coach','Coaches'),a('ref','Referees and officials'),aa('en/p/en-making-champions.html','Making Champions')])", 1)
    if s != o:
        io.open(n4, 'w', encoding='utf-8').write(s)
        print('nav4.py updated')
