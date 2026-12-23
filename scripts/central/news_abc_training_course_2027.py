# -*- coding: utf-8 -*-
"""News article: the EBF Players' Committee executive board (22 Dec 2026), Arabic + English.

The Arabic body is the owner's own text, published verbatim. The English page is a full translation of
the same text. Pages are cloned from an existing news shell so the site chrome, share row and analytics
stay identical. Owner's images: img/abc-training-course-2027-portrait.jpg (in the article) and
-img-share.jpg (1200x630, og:image).

Usage: news_ebf_players_committee_2026_12_23.py [ROOT]
"""
import io, os, re, sys, json

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'news-abc-training-course-2027'
IMG = 'abc-training-course-2027'
SITE = 'https://egybasketball.com'

CFG = {
 'ar': dict(shell='p/news-gezira-ahly-111-108-2026-12-19.html', out='p/%s.html' % SLUG, body='/tmp/news-abc/ar.html',
   title='الاتحاد العربي لكرة السلة ينظم دورة التدريب الرياضي مجاناً أونلاين 15-17 يناير 2027',
   desc='دورة التدريب الرياضي من الاتحاد العربي لكرة السلة من 15 إلى 17 يناير 2027: التخطيط التكتيكي والدفاعي، الإعداد الذهني والنفسي، والوقاية من الإصابات الرياضية — مجاناً عبر فيسبوك ويوتيوب، والتسجيل مفتوح.',
   alt='دورة التدريب الرياضي — الاتحاد العربي لكرة السلة 15-17 يناير 2027',
   canon=SITE + '/p/%s.html' % SLUG, lang='ar'),
 'en': dict(shell='en/p/en-news-gezira-ahly-111-108-2026-12-19.html', out='en/p/en-%s.html' % SLUG, body='/tmp/news-abc/en.html',
   title='Arab Basketball Federation holds a free online Sports Training Course, 15-17 January 2027',
   desc='The Arab Basketball Federation Sports Training Course runs 15-17 January 2027: tactical and defensive planning, mental and psychological preparation, and sports injury prevention — free on Facebook and YouTube, registration open.',
   alt='Sports Training Course - Arab Basketball Federation, 15-17 January 2027',
   canon=SITE + '/en/p/en-%s.html' % SLUG, lang='en'),
}
CANON = {l: c['canon'] for l, c in CFG.items()}
HERO = '%s/img/%s-share.jpg' % (SITE, IMG)
HERO_EN = '%s/img/%s-share-en.jpg' % (SITE, IMG)
SUF = {'ar': '', 'en': '-en'}
OLD_IMG = ('https://egybasketball.com/img/gezira-ahly-111-108-2026-12-19-hero.png',
           'https://egybasketball.com/img/gezira-ahly-111-108-2026-12-19.png')
OLD_PAGE = (SITE + '/p/news-gezira-ahly-111-108-2026-12-19.html',
            SITE + '/en/p/en-news-gezira-ahly-111-108-2026-12-19.html')



def finalize(s, cfg):
    lang = cfg['lang']
    hero = HERO if lang == 'ar' else HERO_EN
    for u in OLD_IMG:
        s = s.replace(u, hero)
    s = s.replace(OLD_PAGE[0], CANON['ar']).replace(OLD_PAGE[1], CANON['en'])
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (k, v) for k, v in
                  (('ar', CANON['ar']), ('en', CANON['en']), ('x-default', CANON['ar'])))
    s = re.sub(r'(?:<link rel="alternate" hreflang="[a-z-]+" href="[^"]*">\s*)+', alt, s)
    def fix_ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if d.get('@type') == 'BreadcrumbList':
            for it in d.get('itemListElement', []):
                if it.get('item') in (CANON['ar'], CANON['en']):
                    it['name'] = cfg['title']; it['item'] = cfg['canon']
        elif d.get('@type') == 'NewsArticle':
            d['mainEntityOfPage'] = {'@type': 'WebPage', '@id': cfg['canon']}
            d['headline'] = cfg['title']; d['description'] = cfg['desc']; d['inLanguage'] = lang
            d['image'] = [HERO if lang == 'ar' else HERO_EN]
        return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, flags=re.S)
    s = re.sub(r"data-title='[^']*'", "data-title='%s'" % cfg['title'].replace("'", '&#39;'), s)
    s = re.sub(r"data-desc='[^']*'", "data-desc='%s'" % cfg['desc'].replace("'", '&#39;'), s)
    return s


for lang, cfg in CFG.items():
    src = io.open(os.path.join(ROOT, cfg['shell']), encoding='utf8').read()
    body = io.open(cfg['body'], encoding='utf8').read()
    up = '../../' if lang != 'ar' else '../'
    sfx = SUF[lang]
    img = ('<img src="%simg/%s-share%s.jpg" width="1200" height="630" alt="%s" '
           'style="width:100%%;border-radius:12px;margin:0 0 14px">'
           '<img src="%simg/%s-portrait%s.jpg" width="1080" height="1350" alt="%s" '
           'style="max-height:520px;width:100%%;object-fit:cover;object-position:top">'
           % (up, IMG, sfx, cfg['alt'], up, IMG, sfx, cfg['alt']))
    s = src
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % cfg['title'], s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content=".*?"', '<meta name="description" content="%s"' % cfg['desc'], s, count=1, flags=re.S)
    s = re.sub(r'<link rel="canonical" href=".*?"', '<link rel="canonical" href="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:url" content=".*?"', 'property="og:url" content="%s"' % cfg['canon'], s, count=1)
    s = re.sub(r'property="og:title" content=".*?"', 'property="og:title" content="%s"' % cfg['title'].replace('"', '&quot;'), s, count=1)
    s = re.sub(r'property="og:description" content=".*?"', 'property="og:description" content="%s"' % cfg['desc'].replace('"', '&quot;'), s, count=1)
    s = re.sub(r'name="twitter:title" content=".*?"', 'name="twitter:title" content="%s"' % cfg['title'].replace('"', '&quot;'), s, count=1)
    s = re.sub(r'name="twitter:description" content=".*?"', 'name="twitter:description" content="%s"' % cfg['desc'].replace('"', '&quot;'), s, count=1)
    hero = HERO if lang == 'ar' else HERO_EN
    s = re.sub(r'property="og:image" content="[^"]*"', 'property="og:image" content="%s"' % hero, s, count=1)
    s = re.sub(r'name="twitter:image" content="[^"]*"', 'name="twitter:image" content="%s"' % hero, s, count=1)
    # headline + breadcrumb crumb
    s = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>",
               "<h1 class='post-title entry-title'>%s</h1>" % cfg['title'], s, count=1, flags=re.S)
    s = re.sub(r'<nav class="crumbs"[^>]*>(.*?)</nav>',
               lambda m: '<nav class="crumbs" aria-label="مسار التنقل">%s<span>%s</span></nav>'
               % (re.sub(r'<span>.*?</span>', '', m.group(1), flags=re.S), cfg['title']), s, count=1, flags=re.S)
    # body: keep the <!--BY--> byline block, replace the rest
    i = s.index("<div class='post-body")
    j = s.index('post-footer', i); j = s.rindex('<div', i, j)
    blk = s[i:j]
    by = ''
    m = re.search(r'<!--BY-->.*?<!--/BY-->', blk, flags=re.S)
    if m:
        by = m.group(0)
    s = s[:i] + "<div class='post-body entry-content float-container'>" + by + '<div class="nw">' + img + body + '</div>' + s[j:]
    s = finalize(s, cfg)
    out = os.path.join(ROOT, cfg['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, 'w', encoding='utf8').write(s)
    print('written', cfg['out'], len(s))
