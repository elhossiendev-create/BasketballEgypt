# -*- coding: utf-8 -*-
"""«الطرائف» article: The Squad Cairo vs Alexandria Basketball Elite (friendly, 25 Dec 2026).

Owner-supplied text, published verbatim (22 Dec 2026). The page is built on the site shell (an
existing «الطرائف» article) so it keeps the header, nav, footer, share CSS/JS, breadcrumbs and the
site's own styles. Owner 22 Dec asked for: hero photo, a clear section flow, the ten players as
cards, the match details as a prominent box readable on a phone, bigger type, share buttons top
and bottom, and a clean og/twitter card.

Also keeps the hub card on p/fun.html and the link from the «ارجع للباسكت» page.

Usage: fun_the_squad_article.py [ROOT] [--apply]
"""
import html, io, json, os, re, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'central'))
import news_links as NL

SLUG = 'fun-the-squad-alexandria-2026-12-22'
PAGE = 'p/%s.html' % SLUG
SHELL = 'p/fun-zawat-cairo-team-2026-12-18.html'
TITLE = 'الإسكندرية × القاهرة.. ودية الجمعة ٢٥ ديسمبر'
DATE_AR = '٢٢ ديسمبر ٢٠٢٦'
URL = 'https://egybasketball.com/p/%s.html' % SLUG
OG_IMG = 'https://egybasketball.com/img/fun-the-squad-alexandria-2026-12-22-v3.jpg'
PHOTO = 'fun-the-squad-team-2026-12-22.jpg'
DESC = ('مواجهة ودية بين فريق The\u00a0Squad\u00a0Cairo وفريق Alexandria\u00a0Basketball\u00a0Elite، '
        'الجمعة ٢٥ ديسمبر ٢٠٢٦، ٩:٠٠ مساءً، بالصالة المغطاة بمدينة جامعة سموحة بالإسكندرية&#10;'
        'Friendly game: The Squad Cairo vs Alexandria Basketball Elite, Friday, December 25, 2026 '
        'at 9:00 PM, Smouha University City Hall, Alexandria.')
E = html.escape

# ---- the shell page this one is cloned from (its strings are what we replace) ----
OLD_SLUG = 'fun-zawat-cairo-team-2026-12-18'
OLD_TITLE = 'الذوات القاهري يستعد للإسكندرية: ثلاثيات بالجملة واعتراضات على حكم مش موجود'
OLD_DESC = ('تدريب أخير لفريق الذوات القاهري في مركز شباب روض الفرج قبل السفر إلى الإسكندرية: '
            'ثلاثيات بالجملة، واعتراضات على حكم مش موجود أصلًا، وكشري اتلغى، وقطار فاخر جدًا.')
OLD_IMG = 'fun-zawat-cairo-alexandria-2026-12-18.jpg'
OLD_EN_LINK = ('<div class=\'u1\'><a class=\'lgx\' href=\'../en/p/en-fun-zawat-cairo-team-2026-12-18.html\' '
               'hreflang=\'en\'>English</a></div>')

# ---- the owner's text, verbatim, split into the sections he asked for ----
INTRO = ('من روض الفرج إلى عروس البحر المتوسط.. رحلة جديدة يخوضها فريق The Squad Cairo، عندما يحل '
         'ضيفًا على فريق Alexandria Basketball Elite Team، مساء الجمعة 25 ديسمبر 2026، في مواجهة ودية '
         'بالصالة المغطاة بمدينة جامعة سموحة بالإسكندرية.')
PREP_H = 'استعدادات خاصة قبل المواجهة'
PREP = [
    ('في إطار التحضير للقاء، خاض لاعبو The Squad تدريبًا إضافيًا يوم الاثنين، لرفع درجة الجاهزية '
     'والاستعداد للتحدي المنتظر، قبل السفر إلى الإسكندرية يوم الخميس.'),
    ('The Squad هو فريق من الأصدقاء جمعتهم محبة كرة السلة، واعتادوا اللعب معًا في منطقة روض الفرج، '
     'قبل أن تتحول لقاءاتهم المستمرة إلى فريق يحمل اسمًا وروحًا خاصة.'),
    ('وهذه المرة، يخرج الفريق من ملعبه المعتاد لخوض تجربة جديدة أمام فريق من الإسكندرية، في مواجهة '
     'تجمع بين المنافسة ومتعة اللعبة وروح الصداقة.'),
]
SQUAD_H = 'THE SQUAD | القائمة المنتظرة 🏀'
SQUAD_LEAD = 'يدخل The Squad المواجهة بقائمة تضم 10 لاعبين:'
SQUAD = ['فؤش', 'محمود', 'جودة', 'هشام', 'وليد', 'حازم', 'كريم', 'عمران', 'أحمد غلاب']
CAPTAIN = ('كابتن الحسيني', 'لاعب ومدير فني')
SQUAD_TAIL = ('ويقود كابتن الحسيني الفريق فنيًا، مع مشاركته داخل الملعب كلاعب، في تجربة تجمع بين '
              'القيادة الفنية وروح المشاركة الجماعية.')
ALEX_H = 'ALEXANDRIA vs CAIRO | BATTLE FOR THE COURT'
ALEX = [
    ('على الجانب الآخر، يستضيف Alexandria Basketball Elite Team المواجهة على ملعبه بمدينة جامعة سموحة، '
     'في لقاء يجمع لاعبي كرة السلة من القاهرة والإسكندرية.'),
    ('وبعيدًا عن حسابات البطولات الرسمية، تحمل المباراة طابعًا تنافسيًا خاصًا، وفرصة لتبادل الخبرات '
     'والاستمتاع باللعبة، مع رغبة كل فريق في تقديم أفضل ما لديه وتحقيق الفوز.'),
]
DET_H = 'MATCH DETAILS | تفاصيل المباراة'
DET = [('🏀 المباراة', 'Alexandria Basketball Elite Team × The Squad Cairo'),
       ('📅 التاريخ', 'الجمعة 25 ديسمبر 2026'),
       ('⏰ موعد المباراة', '9:00 مساءً'),
       ('📍 الملعب', 'الصالة المغطاة – Smouha University City'),
       ('🏆 نوع المباراة', 'Friendly Game – مباراة ودية')]
LIVE_H = 'LIVE STREAM | المباراة على الهواء مباشرة 📺'
LIVE_1 = ('يمكن للأصدقاء والمتابعين مشاهدة المواجهة عبر البث المباشر أونلاين من خلال قناة فريق '
          'Alexandria Basketball Elite Team على YouTube.')
LIVE_YT = ('📺 قناة البث المباشر: <a class="ts-u" href="https://www.youtube.com/@basketballelite00" '
           'rel="nofollow noopener" target="_blank">https://www.youtube.com/@basketballelite00</a>')
LIVE_2 = ('ويمكن متابعة أخبار الفريق وإعلانات البث عبر صفحته على Facebook: '
          '<a href="https://www.facebook.com/profile.php?id=100086578006574" rel="nofollow noopener" '
          'target="_blank">صفحة Alexandria Basketball Elite Team</a>')
END_H = 'الجمعة موعدنا.. والكرة هي الحكم! 🔥'
END = [
    'من روض الفرج إلى الإسكندرية.. رحلة جديدة، وفريق واحد يجمعه الشغف بكرة السلة.',
    'هل ينجح The Squad في العودة بانتصار إلى القاهرة، أم يستغل Alex Elite عاملي الأرض والجمهور ويحسم المواجهة لصالحه؟',
    '<b>Alexandria vs Cairo – Battle for the Court!</b>',
    'تابعوا كواليس الرحلة والمباراة والنتيجة النهائية عبر Egy Basketball.',
    '🏀 Egy Basketball | More Than a Game',
]
RELATED = [('https://egybasketball.com/p/fun-zawat-cairo-team-2026-12-18.html',
            'الذوات القاهري يستعد للإسكندرية: ثلاثيات بالجملة واعتراضات على حكم مش موجود'),
           ('https://egybasketball.com/p/fun-rodelfarag-night-2026-12-04.html',
            'ليلة باسكت بطعم «الثلاثية اللي ما دخلتش» في مركز شباب روض الفرج')]

H1_AR = 'الإسكندرية × القاهرة.. مواجهة ودية الجمعة'
H1_LAT = ['The Squad Cairo', 'vs', 'Alexandria Basketball Elite']

CSS = """<style data-ts="1">
.post-title{font-size:22px;line-height:1.5}
.post-title .h1a{display:block}
.post-title .h1b{display:block;direction:ltr;unicode-bidi:isolate;font-size:15px;line-height:1.55;color:#E8590C;margin-top:8px;font-weight:800}
.post-title .h1n{white-space:nowrap}
@media(min-width:641px){.post-title{font-size:26px}.post-title .h1b{font-size:17px}}
.tsx{font-size:17px;line-height:1.95;color:#1B2A41}
.tsx p{margin:0 0 15px}
.tsx h2{font-size:19px;line-height:1.55;margin:30px 0 12px;padding:0 0 7px;border-bottom:3px solid #E8590C;color:#16233a}
.tsx .ts-hero{margin:0 0 10px;border-radius:16px;overflow:hidden;border:2px solid #E8590C;background:#1B2A41;box-shadow:0 8px 22px rgba(27,42,65,.14)}
.tsx .ts-hero img{display:block;width:100%;height:auto;max-height:520px;object-fit:cover;object-position:center 42%}
.tsx .ts-cap{font-size:12.5px;color:#6b7280;margin:0 0 14px;text-align:center}
.tsx .dt{font-size:13.5px;color:#6b7280;font-weight:700;margin:0 0 12px}
.tsx .ts-lead{font-size:18.5px;font-weight:600;line-height:1.9}
.tsx .ts-squad{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0 16px}
.tsx .ts-pl{display:flex;align-items:center;gap:9px;background:#fff;border:1.5px solid #f0c8a8;border-radius:14px;padding:10px 11px;box-shadow:0 2px 6px rgba(27,42,65,.06)}
.tsx .ts-n{flex:0 0 28px;width:28px;height:28px;border-radius:50%;background:#1B2A41;color:#fff;font-weight:800;font-size:13.5px;display:flex;align-items:center;justify-content:center}
.tsx .ts-pl b{display:block;font-size:16px;line-height:1.35}
.tsx .ts-pl small{display:block;font-size:11.5px;color:#8a5a2b;font-weight:700;line-height:1.4}
.tsx .ts-pl.cap{grid-column:1/-1;background:#FFF1E3;border-color:#E8590C}
.tsx .ts-pl.cap .ts-n{background:#E8590C}
.tsx .ts-box{background:#1B2A41;color:#fff;border-radius:18px;padding:16px 16px 8px;margin:18px 0 24px;box-shadow:0 10px 26px rgba(27,42,65,.22)}
.tsx .ts-box .ts-bh{margin:0 0 8px;font-size:15px;color:#FFC9A3!important;font-weight:800;background:none!important;padding:0!important;border:0!important}
.tsx .ts-r{display:grid;grid-template-columns:1fr;gap:1px;padding:11px 0;border-bottom:1px dashed rgba(255,255,255,.22)}
.tsx .ts-r:last-child{border-bottom:0}
.tsx .ts-k{font-size:14px;color:#FFC9A3;font-weight:800;line-height:1.6}
.tsx .ts-v{font-size:17.5px;font-weight:800;line-height:1.55;color:#fff}
.tsx .rel{background:#fff;border:1.5px solid #e5d5c2;border-radius:14px;padding:13px 15px;margin:26px 0 18px}
.tsx .rel b{display:block;margin:0 0 8px;font-size:14.5px;color:#1B2A41}
.tsx .rel a{display:block;font-size:15px;margin:7px 0;line-height:1.6}
.tsx .src{margin:16px 0 0;font-size:12.5px;color:#6b7280;line-height:1.8}
.tsx a{color:#B23A2E;unicode-bidi:isolate}
.tsx a.ts-u{direction:ltr;display:inline-block;unicode-bidi:isolate;overflow-wrap:anywhere;word-break:break-all;font-size:15px;line-height:1.7}
.tsx .ts-share{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:14px 0 4px;padding:10px 12px;background:#FFF4E8;border:1.5px solid #f0c8a8;border-radius:14px}
.tsx .ts-share .ts-shl{font-size:13px;font-weight:800;color:#1B2A41}
.tsx .ts-share .nsh{margin:0}
@media (min-width:641px){
 .tsx{font-size:18px}
 .tsx h2{font-size:22px}
 .tsx .ts-squad{grid-template-columns:repeat(3,1fr)}
 .tsx .ts-r{grid-template-columns:130px 1fr;gap:12px;align-items:baseline}
 .tsx .ts-v{font-size:18px}
}
</style>"""


def sh(tag=''):
    """Share row (WhatsApp / Facebook / X / Telegram / copy link) - owner rule 2026-11-30."""
    return ('<!--SHR--><div class="ts-share"><span class="ts-shl">%s</span>%s</div>'
            % ('شارك الصفحة' if not tag else tag, NL.share_row(URL, TITLE, 'ar')))


def body_html():
    h = [CSS, '<div class="nw tsx">',
         '<p class="dt">الطرائف · %s</p>' % DATE_AR,
         '<figure class="ts-hero" style="margin:0"><img src="../img/%s" width="1024" height="986" '
         'alt="لاعبو The Squad Cairo في تدريبهم بملعب روض الفرج قبل مواجهة Alexandria Basketball Elite '
         'بالإسكندرية"></figure>' % PHOTO,
         '<p class="ts-cap">لاعبو The Squad Cairo في تدريبهم الأخير بملعب روض الفرج</p>',
         sh(),
         '<p class="ts-lead">%s</p>' % E(INTRO),
         '<h2>%s</h2>' % E(PREP_H)]
    h += ['<p>%s</p>' % E(p) for p in PREP]
    h.append('<h2>%s</h2>' % E(SQUAD_H))
    h.append('<p>%s</p>' % E(SQUAD_LEAD))
    cards = []
    for i, name in enumerate(SQUAD, 1):
        cards.append('<div class="ts-pl"><span class="ts-n">%d</span><b>%s</b></div>' % (i, E(name)))
    cards.append('<div class="ts-pl cap"><span class="ts-n">10</span><span><b>%s</b><small>%s</small></span></div>'
                 % (E(CAPTAIN[0]), E(CAPTAIN[1])))
    h.append('<div class="ts-squad">%s</div>' % ''.join(cards))
    h.append('<p>%s</p>' % E(SQUAD_TAIL))
    h.append('<h2>%s</h2>' % E(ALEX_H))
    h += ['<p>%s</p>' % E(p) for p in ALEX]
    h.append('<h2>%s</h2>' % E(DET_H))
    h.append('<div class="ts-box">%s</div>'
             % ''.join('<div class="ts-r"><span class="ts-k">%s</span><span class="ts-v">%s</span></div>'
                       % (E(k), E(v)) for k, v in DET))
    h.append('<h2>%s</h2>' % E(LIVE_H))
    h.append('<p>%s</p>' % E(LIVE_1))
    h.append('<p>%s</p>' % LIVE_YT)
    h.append('<p>%s</p>' % LIVE_2)
    h.append('<h2>%s</h2>' % E(END_H))
    for p in END:
        h.append('<p>%s</p>' % p)
    h.append('<div class="rel"><b>حكايات تانية عن نفس الفريق</b>%s</div>'
             % ''.join('<a href="%s">%s</a>' % (u, E(t)) for u, t in RELATED))
    h.append(sh('عجبتك الحكاية؟ ابعت اللينك'))
    h.append('<p class="src">المصدر: نص من فريق The Squad Cairo (عبر صاحب الموقع). تاريخ النشر: %s.</p>'
             % DATE_AR)
    h.append('</div>')
    return ''.join(h)


def dedupe_social(head):
    """One tag per og:/twitter: key.

    The shell page carries the social block twice (the template's copy and the data-seo="1"
    copy), so a crawler could read a title with the site suffix, or a stale image. Keep the
    first tag for each key and drop the rest (owner 22 Dec: WhatsApp/Facebook showed a mixed
    preview).
    """
    seen = set()

    def repl(m):
        tag = m.group(0)
        km = re.search(r'(?:property|name)=[\'"]([^\'"]+)[\'"]', tag)
        key = km.group(1).lower() if km else ''
        if not (key.startswith('og:') or key.startswith('twitter:')):
            return tag
        if key in seen:
            return ''
        seen.add(key)
        return tag

    return re.sub(r'<meta\b[^>]*>', repl, head)


def build():
    s = io.open(os.path.join(ROOT, SHELL), encoding='utf8').read()
    i = s.find("<div class='post-body")
    j = s.find('<!--SHR-->', i)
    if i < 0 or j < 0:
        raise SystemExit('shell markers not found in ' + SHELL)
    head = s[:i]
    tail = s[j:]
    # the shell's English twin link: point it at this article's own English page
    head = re.sub(r"<div class='u1'><a class='lgx' href='[^']*' hreflang='en'>English</a></div>",
                  "<div class='u1'><a class='lgx' href='../en/p/en-fun-the-squad-alexandria-2026-12-22.html'"
                  " hreflang='en'>English</a></div>", head)
    # hreflang pair with the English page (the shell's own pair pointed at the zawat story)
    head = re.sub(r'<link rel="alternate" hreflang="(en|ar|x-default)"[^>]*>', '', head)
    head = head.replace('</head>', ''.join([
        '<link rel="alternate" hreflang="ar" href="', URL, '">',
        '<link rel="alternate" hreflang="en" '
        'href="https://egybasketball.com/en/p/en-fun-the-squad-alexandria-2026-12-22.html">',
        '<link rel="alternate" hreflang="x-default" href="', URL, '">',
        '</head>']), 1)
    # head + breadcrumbs + h1: the shell's own strings, swapped for ours
    head = head.replace(OLD_TITLE, TITLE).replace(OLD_DESC, DESC)
    head = head.replace(OLD_SLUG + '.html', SLUG + '.html')
    head = head.replace(OLD_IMG, 'fun-the-squad-alexandria-2026-12-22-v3.jpg')
    # H1: Arabic first, the Latin team names together on their own isolated line (owner 22 Dec:
    # the mixed-direction headline broke mid-word on a phone)
    h1 = ('<h1 class="post-title entry-title"><span class="h1a">%s</span>'
          '<span class="h1b" dir="ltr"><span class="h1n">The Squad Cairo</span> '
          '<span class="h1n">vs</span> <span class="h1n">Alexandria Basketball Elite</span></span></h1>'
          % E(H1_AR))
    head = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>", h1, head, count=1, flags=re.S)
    # breadcrumb trail: الطرائف, not الأخبار
    head = head.replace('https://egybasketball.com/p/news.html', 'https://egybasketball.com/p/fun.html')
    head = head.replace('<a href="https://egybasketball.com/p/fun.html">الأخبار</a>',
                        '<a href="https://egybasketball.com/p/fun.html">الطرائف</a>')
    head = re.sub(r'("position":2,"name":")الأخبار(")', r'\1الطرائف\2', head)
    head = re.sub(r' ← <span>[^<]*</span></nav>', '</nav>', head)
    head = re.sub(r',\{"@type":"ListItem","position":3,[^]]*\]\}', ']}', head)
    # our own social block + article structured data
    extra = ''.join([
        '<meta property="og:site_name" content="Egy Basketball">',
        '<meta property="og:locale" content="ar_EG">',
        '<meta property="og:locale:alternate" content="en_US">',
        '<meta property="og:image" content="', OG_IMG, '">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="', E(TITLE), '">',
        '<meta name="twitter:image" content="', OG_IMG, '">',
        '<meta property="article:published_time" content="2026-12-22T12:00:00+02:00">',
        '<meta property="article:section" content="الطرائف">',
        '<script type="application/ld+json">', json.dumps({
            "@context": "https://schema.org", "@type": "NewsArticle",
            "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
            "headline": TITLE[:110], "description": DESC,
            "datePublished": "2026-12-22T12:00:00+02:00",
            "dateModified": "2026-12-22T12:00:00+02:00",
            "inLanguage": "ar",
            "image": {"@type": "ImageObject", "url": OG_IMG, "width": 1200, "height": 630},
            "author": {"@type": "Person", "name": "Elhossien Mohamed"},
            "publisher": {"@type": "Organization", "name": "Egy Basketball",
                          "url": "https://egybasketball.com/",
                          "logo": {"@type": "ImageObject",
                                   "url": "https://egybasketball.com/img/logo-b-64.png"}},
        }, ensure_ascii=False), '</script>'])
    head = head.replace('</head>', extra + '</head>', 1)
    head = dedupe_social(head)
    out = head + "<div class='post-body entry-content float-container'>" + body_html() + tail
    if OLD_SLUG + '.html' in out.replace('https://egybasketball.com/p/' + OLD_SLUG + '.html', ''):
        raise SystemExit('old slug still present outside the related-story link - fix the template swap')
    if URL not in out:
        raise SystemExit('canonical/og:url missing from the built page')
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(out)
    return len(out)


def link_from_hub():
    fp = os.path.join(ROOT, 'p', 'fun.html')
    s = io.open(fp, encoding='utf8').read()
    if SLUG + '.html' in s:
        return 'hub: already listed'
    card = ('<a class="card" href="%s.html"><b>%s</b><span>%s</span></a>' % (SLUG, E(TITLE), DATE_AR))
    m = re.search(r'(<h1[^>]*>.*?</h1>)', s, re.S)
    if not m:
        return 'hub: heading not found'
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s[:m.end()] + card + s[m.end():])
    return 'hub: card added'


def link_from_getback():
    for name in ('p/get-back-into-basketball.html', 'p/gb-news.html'):
        fp = os.path.join(ROOT, name)
        if not os.path.exists(fp):
            continue
        s = io.open(fp, encoding='utf8').read()
        if SLUG + '.html' in s:
            return name + ': already linked'
        anchor = s.find('</main>')
        if anchor < 0:
            anchor = s.find('</body>')
        block = ('<p style="margin:18px 0"><b>حكاية جديدة:</b> '
                 '<a href="%s.html">%s</a></p>' % (SLUG, E(TITLE)))
        if APPLY:
            io.open(fp, 'w', encoding='utf8').write(s[:anchor] + block + s[anchor:])
        return name + ': link added'
    return 'get-back page not found'


def sitemap():
    """Keep sitemap-pages.xml in step: one entry for this page (idempotent)."""
    fp = os.path.join(ROOT, 'sitemap-pages.xml')
    if not os.path.exists(fp):
        return 'sitemap: not found'
    s = io.open(fp, encoding='utf8').read()
    if URL in s:
        return 'sitemap: already listed'
    entry = '<url><loc>%s</loc><lastmod>2026-12-22</lastmod></url>\n' % URL
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s.replace('</urlset>', entry + '</urlset>'))
    return 'sitemap: entry added'


def main():
    n = build()
    print(PAGE, 'written' if APPLY else 'ready (dry)', n, 'bytes')
    print(link_from_hub())
    print(link_from_getback())
    print(sitemap())


if __name__ == '__main__':
    main()
