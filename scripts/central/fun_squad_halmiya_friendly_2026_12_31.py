# -*- coding: utf-8 -*-
"""«مواقف وطرائف» article: The Squad Cairo vs مركز شباب الحلمية (friendly, ended 53–50).

The owner wrote the story himself (31 Dec 2026, via Main); it is published with light editing only —
sub-headings, the squad as cards, and his hashtags kept at the end. Nothing is added to his account.
Byline is «إعداد: الحسين محمود محمد» with the site address, per his instruction.

The hero photo is the owner's own match photos from WhatsApp; until they arrive the page carries no
image, and --photo PATH puts one in.

Usage: fun_squad_halmiya_friendly_2026_12_31.py [ROOT] [--apply] [--photo IMG_NAME]
"""
import html, io, json, os, re, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv
PHOTO = None
for i, a in enumerate(sys.argv):
    if a == '--photo' and i + 1 < len(sys.argv):
        PHOTO = sys.argv[i + 1]
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'central'))
import news_links as NL

SLUG = 'fun-squad-cairo-halmiya-friendly-2026-12-31'
PAGE = 'p/%s.html' % SLUG
SHELL = 'p/fun-zawat-cairo-team-2026-12-18.html'
OLD_SLUG = 'fun-zawat-cairo-team-2026-12-18'
OLD_TITLE = 'الذوات القاهري يستعد للإسكندرية: ثلاثيات بالجملة واعتراضات على حكم مش موجود'
OLD_DESC = ('تدريب أخير لفريق الذوات القاهري في مركز شباب روض الفرج قبل السفر إلى الإسكندرية: '
            'ثلاثيات بالجملة، واعتراضات على حكم مش موجود أصلًا، وكشري اتلغى، وقطار فاخر جدًا.')
OLD_IMG = 'fun-zawat-cairo-alexandria-2026-12-18.jpg'
TITLE = 'The Squad Cairo خسر ٥٣–٥٠.. والتعليق اللي وقّف الماتش!'
SEO_TITLE = 'The Squad Cairo × الحلمية: ودية ٥٣–٥٠ انتهت قبل الصافرة'
DESC = ('حكاية أول مباراة ودية لفريق The Squad Cairo ضد مركز شباب الحلمية: التشكيل، ومجريات الماتش، '
        'والتعليق اللي حوّل آخر ٣ دقايق لجلسة نقاش، وكابتن عمر اللي صوّر كل حاجة وما لعبش ولا دقيقة.')
DATE_AR = '٣١ ديسمبر ٢٠٢٦'
DATE_ISO = '2026-12-31T13:00:00+02:00'
URL = 'https://egybasketball.com/p/%s.html' % SLUG
PHOTO = PHOTO or 'fun-squad-halmiya-2026-12-31-team.jpg'
OG_IMG = 'https://egybasketball.com/img/fun-squad-halmiya-2026-12-31-share.jpg'
ALT = 'فريق The Squad Cairo في ملعب مركز شباب الحلمية قبل المباراة'
BYLINE = 'إعداد: الحسين محمود محمد'
SITE_MAIL = 'info@egybasketball.com'
E = html.escape

LEAD = ('🏀 مباراة ودية.. انتهت قبل ما الود يخلص! 😂<br>The Squad Cairo × مركز شباب الحلمية — '
        'ثلاث نقاط كانت تفصلنا عن نهاية سعيدة!')
START_H = 'إزاي بدأت الحكاية؟'
START = [
    'كل الحكاية بدأت بفكرة بسيطة جدًا: إيه المانع إننا نجمع شوية ناس بتحب كرة السلة، نكوّن فريق، '
    'ونلعب مباريات ودية بشكل منتظم؟',
    'لا دوري، ولا بطولة، ولا عقود احترافية.. مجرد ناس بتحب اللعبة، وعايزة ترجع تستمتع بيها، حتى لو '
    'الركبة واللياقة البدنية عندهم وجهات نظر مختلفة! 😂',
    'وبالفعل، جهزنا فريق The Squad Cairo، واتفقنا على مباراة ودية مع فريق مركز شباب الحلمية بقيادة '
    'كابتن باسل.',
]
SQUAD_H = '🔴 تشكيل The Squad Cairo'
SQUAD_LEAD = 'دخلنا المباراة بتشكيلة متنوعة من الخبرة والطموح:'
SQUAD = [('نور', 'مركز 5', 'مهمته تأمين المنطقة تحت السلة'),
         ('فؤش', 'مركز 4', 'قوة وخبرة'),
         ('غلاب', 'مركز 1', 'موزع اللعب وصاحب مفاتيح الهجمات'),
         ('حسن', 'مركز 3', 'الجناح المتحرك'),
         ('كريم', 'مركز 4', 'دعم إضافي تحت السلة')]
STAFF = [('كابتن جوده', 'الكابتن الكبير — المدير الفني'),
         ('كابتن كريم', '')]
CAPTAIN = ('الحسين', 'لاعب', 'وفي أوقات الضرورة مسؤول التنظيم والعلاقات العامة وفض الاشتباكات! 😂')
OTHER = ('وعلى الجانب الآخر، فريق مركز شباب الحلمية بقيادة كابتن باسل، ومعاه هوبا وعبد الرحمن ومازن وبوده.')
OPP_H = '🔵 تشكيل مركز شباب الحلمية'
OPP_LEAD = 'وعلى الجانب الآخر، فريق مركز شباب الحلمية بقيادة كابتن باسل:'
OPP_PLAYERS = [('هوبا', 'مركز ١'), ('عبد الرحمن', 'مركز ١'), ('بوده', 'مركز ١'), ('مازن', 'مركز ٣')]
OPP_CAPTAIN = ('كابتن باسل', 'مركز ٤ و٥ — كابتن الفريق')
OPP_PHOTO = 'fun-squad-halmiya-2026-12-31-a.jpg'
OPP_CAP = 'فريق مركز شباب الحلمية في ملعبهم قبل المباراة'
MATCH_H = '🔥 المباراة.. منافسة حقيقية!'
MATCH = [
    'من أول دقيقة كان واضح إننا داخلين مباراة جدية، رغم إنها ودية.',
    'فريقنا كان الأكبر سنًا، وكلنا تقريبًا فوق الثلاثين، لكن الروح كانت عالية والمنافسة متكافئة.',
    'المباراة ماشية كويس، والاعتراضات في حدود الطبيعي، وكل فريق بيحاول يكسب أفضلية على التاني.',
    'وبدأنا نحس إن المشروع ممكن ينجح، وإننا مش مجرد مجموعة أصدقاء قرروا يجرروا ورا كرة السلة بعد سنين!',
]
END_H = '😂 الدقائق الأخيرة.. وهنا بدأت الأحداث!'
ENDGAME = [
    'قبل نهاية الكوارتر الرابع بثلاث دقائق، والنتيجة 53–50 لصالح مركز شباب الحلمية، كان كابتن باسل '
    'بيستعد لتنفيذ رميتين حرتين.',
    'وفجأة حصل سوء تفاهم بسبب تعليق اتقال أثناء اللعب واتفسر بأكثر من طريقة.',
    'وفي لحظات، المباراة تحولت من منافسة على الثلاث نقاط إلى جلسة نقاش مفتوحة حول المقصود من الجملة!',
    'حاولنا نهدّي الأجواء ونكمل المباراة، لكن للأسف ما قدرناش نرجع للعب.',
    'وهكذا انتهت التجربة قبل صافرة النهاية الرسمية، والنتيجة المسجلة 53–50 لصالح مركز شباب الحلمية.',
    'يعني خسرنا بثلاث نقاط، وكنا محتاجين ثلاث نقاط تانية علشان نكمل المباراة.. لكن يبدو إن اليوم كان '
    'مكتوب له نهاية مختلفة! 😂',
]
PHOTO_H = '📸 والجوائز الخاصة خارج الملعب!'
PHOTO_P = [
    'لازم هنا نوجه شكر خاص لكابتن عمر، اللي حضر ومعاه الكاميرا علشان يوثق لنا اللحظات التذكارية.',
    'كابتن عمر نجح في تصوير كل حاجة تقريبًا، صور الفريق، واللاعبين، والذكريات.. لكنه للأسف ما لحقش '
    'يلعب ولا دقيقة!',
    'يعني طلع من المباراة بألبوم صور محترم، لكن من غير أي نقاط في الإحصائيات الشخصية! 😂',
    'نعتذر لكابتن عمر عن حرمانه من المشاركة، ووعد في الماتش القادم إن شاء الله تكون ضمن قائمة اللاعبين، '
    'مش بس المصور الرسمي للفريق! ❤️',
]
MONEY_H = '💰 أما خارج الملعب فكان فيه نظام مالي!'
MONEY = [
    'الفكرة من البداية ما كانتش مجرد ماتش وخلاص.',
    'كنا بنحاول نعمل نظام ثابت لفريق The Squad Cairo، باشتراك منتظم يضمن حجز الملعب وتنظيم المباريات '
    'واستمرار النشاط.',
    'لكن بعد التجربة، قررت إعادة المبالغ للمشاركين، احترامًا للجميع، ولأننا لسه في مرحلة تأسيس الفكرة، '
    'ومش عايزين حد يحس إنه دفع مقابل تجربة ما اكتملتش بالشكل اللي كنا بنتمناه.',
]
CLOSE_H = '❤️ الخلاصة.. المشروع مستمر!'
CLOSE = [
    'بعيدًا عن نتيجة المباراة، إحنا كسبنا تجربة، واتعرفنا على ناس جديدة، ولعبنا كرة سلة، وافتكرنا إن '
    'اللعبة دي لسه قادرة تجمعنا مهما اختلفت أعمارنا وظروفنا.',
    'شكرًا لكابتن باسل ولاعبي مركز شباب الحلمية على المباراة، وكل الاحترام لكل اللي شاركوا معانا، وشكر '
    'خاص لكابتن عمر على التوثيق الجميل.',
    'أما The Squad Cairo، فالحكاية لسه في أولها.',
    'إحنا مش بنكوّن فريق علشان نكسب بطولة العالم، إحنا بنكوّن فريق علشان نفضل نلعب، ونستمتع، ونجمع كل '
    'اللي عندهم نفس الشغف.',
    'والريماتش وارد جدًا.. بس المرة الجاية هنجيب حكم، ومصور، ومترجم فوري، ويمكن لجنة لفض المنازعات! 😂🏀',
    'ولو بتحب كرة السلة وعايز ترجع تلعب، أو نفسك تكون جزء من مجموعة بتلعب مباريات ودية في القاهرة، '
    'ابعتلنا.',
    'The Squad Cairo — العمر مجرد رقم.. لكن اللياقة محتاجة شغل! 😂❤️',
]
TAGS = '#TheSquadCairo #EgyBasketball #BasketballNeverStops #كرة_السلة_بتجمعنا'

CSS = """<style data-ts="1">
.post-title{font-size:22px;line-height:1.5}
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
.tsx .tags{font-size:14px;color:#B23A2E;font-weight:700;margin:16px 0 10px;line-height:1.9}
.tsx .byline{margin:22px 0 0;padding:13px 15px;background:#FFF4E8;border:1.5px solid #f0c8a8;border-radius:14px;font-size:14.5px;line-height:1.9}
.tsx .byline b{display:block;font-size:15.5px;color:#1B2A41}
.tsx .byline a{color:#B23A2E}
.tsx .ts-share{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:14px 0 4px;padding:10px 12px;background:#FFF4E8;border:1.5px solid #f0c8a8;border-radius:14px}
.tsx .ts-share .ts-shl{font-size:13px;font-weight:800;color:#1B2A41}
.tsx .ts-share .nsh{margin:0}
.tsx a{color:#B23A2E;unicode-bidi:isolate}
@media (min-width:641px){
 .post-title{font-size:26px}
 .tsx{font-size:18px}
 .tsx h2{font-size:22px}
 .tsx .ts-squad{grid-template-columns:repeat(3,1fr)}
}
</style>"""


def sh(tag=''):
    return ('<!--SHR--><div class="ts-share"><span class="ts-shl">%s</span>%s</div>'
            % (tag or 'شارك الحكاية', NL.share_row(URL, TITLE, 'ar')))


def body_html():
    h = [CSS, '<div class="nw tsx">',
         '<p class="dt">مواقف وطرائف · %s</p>' % DATE_AR]
    h.append('<figure class="ts-hero" style="margin:0"><img src="../img/%s" alt="%s"></figure>'
             % (E(PHOTO), E('فريق The Squad Cairo في ملعب مركز شباب الحلمية قبل المباراة')))
    h.append('<p class="ts-cap">%s</p>' % E('فريق The Squad Cairo في ملعب مركز شباب الحلمية قبل المباراة'))
    h.append(sh())
    h.append('<p class="ts-lead">%s</p>' % LEAD)
    h.append('<h2>%s</h2>' % E(START_H))
    h += ['<p>%s</p>' % E(p) for p in START]
    h.append('<h2>%s</h2>' % E(SQUAD_H))
    h.append('<p>%s</p>' % E(SQUAD_LEAD))
    # الكابتن الكبير أول اسم في الطاقم، مش وسط اللاعبين (المالك ٣١ ديسمبر ٢٠٢٦)
    h.append('<div class="ts-squad">%s</div>' % ''.join(
        '<div class="ts-pl cap"><span class="ts-n">★</span><span><b>%s</b>%s</span></div>'
        % (E(n), ('<small>%s</small>' % E(note)) if note else '') for n, note in STAFF))
    cards = ['<div class="ts-pl"><span class="ts-n">%d</span><span><b>%s</b><small>%s — %s</small></span></div>'
             % (i, E(n), E(pos), E(note)) for i, (n, pos, note) in enumerate(SQUAD, 1)]
    cards.append('<div class="ts-pl cap"><span class="ts-n">6</span><span><b>%s</b><small>%s — %s</small></span></div>'
                 % (E(CAPTAIN[0]), E(CAPTAIN[1]), E(CAPTAIN[2])))
    h.append('<div class="ts-squad">%s</div>' % ''.join(cards))
    h.append('<p class="ts-note" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
             'padding:10px 14px;margin:14px 0;font-size:16px;line-height:1.9">%s</p>' % E(
        'وصل كابتن كريم متأخر، فركب أوبر سكوتر بـ١٢٠ جنيه، وكان ليه دور مهم في إنهاء المباراة… '
        'لأنه ماكانش عارف مين فريقه.'))
    h.append('<h2>%s</h2>' % E(OPP_H))
    h.append('<p>%s</p>' % E(OPP_LEAD))
    h.append('<figure class="ts-hero" style="margin:14px 0 6px"><img src="../img/%s" alt="%s"></figure>'
             % (E(OPP_PHOTO), E(OPP_CAP)))
    h.append('<p class="ts-cap">%s</p>' % E(OPP_CAP))
    ocards = ['<div class="ts-pl"><span class="ts-n">%d</span><span><b>%s</b><small>%s</small></span></div>'
              % (i, E(n), E(pos)) for i, (n, pos) in enumerate(OPP_PLAYERS, 1)]
    ocards.append('<div class="ts-pl cap"><span class="ts-n">%d</span><span><b>%s</b><small>%s</small></span></div>'
                  % (len(OPP_PLAYERS) + 1, E(OPP_CAPTAIN[0]), E(OPP_CAPTAIN[1])))
    h.append('<div class="ts-squad">%s</div>' % ''.join(ocards))
    h.append('<h2>%s</h2>' % E(MATCH_H))
    h += ['<p>%s</p>' % E(p) for p in MATCH]
    h.append('<h2>%s</h2>' % E(END_H))
    h += ['<p>%s</p>' % E(p) for p in ENDGAME]
    h.append('<h2>%s</h2>' % E(PHOTO_H))
    h += ['<p>%s</p>' % E(p) for p in PHOTO_P]
    for ph in ('fun-squad-halmiya-2026-12-31-b.jpg', 'fun-squad-halmiya-2026-12-31-c.jpg'):
        h.append('<figure class="ts-hero" style="margin:14px 0 6px"><img src="../img/%s" alt="%s"></figure>'
                 % (E(ph), E('لقطة جماعية في ملعب مركز شباب الحلمية')))
    h.append('<h2>%s</h2>' % E(MONEY_H))
    h += ['<p>%s</p>' % E(p) for p in MONEY]
    h.append('<h2>%s</h2>' % E(CLOSE_H))
    for p in CLOSE:
        h.append('<p>%s</p>' % E(p))
    # the one internal link of the article
    h.append('<p>عايز ترجع للملعب؟ ابدأ من '
             '<a href="get-back-into-basketball.html">صفحة «ارجع للباسكت»</a>.</p>')
    h.append('<p class="tags">%s</p>' % E(TAGS))
    h.append(sh('عجبتك الحكاية؟ ابعت اللينك'))
    h.append('<div class="byline"><b>%s</b><a href="mailto:%s">%s</a></div>' % (E(BYLINE), SITE_MAIL, SITE_MAIL))
    h.append('<p class="dt" style="margin-top:14px">نص من صاحب الموقع، نُشر كما كتبه بتاريخ %s.</p>' % DATE_AR)
    h.append('</div>')
    return ''.join(h)


def dedupe_social(head):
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
        raise SystemExit('shell markers not found')
    head, tail = s[:i], s[j:]
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', head)
    head = head.replace('</head>', '<link rel="alternate" hreflang="ar" href="%s"></head>' % URL, 1)
    head = head.replace(OLD_TITLE, TITLE).replace(OLD_DESC, DESC)
    head = head.replace(OLD_SLUG + '.html', SLUG + '.html').replace(OLD_IMG, OG_IMG.rsplit('/', 1)[-1])
    head = re.sub(r"<title>[^<]*</title>", '<title>%s | Egy Basketball</title>' % E(SEO_TITLE), head, count=1)
    head = re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + E(DESC) + m.group(2), head, count=1)
    head = re.sub(r"<h1 class='post-title entry-title'>.*?</h1>",
                  "<h1 class='post-title entry-title'>%s</h1>" % E(TITLE), head, count=1, flags=re.S)
    head = head.replace('https://egybasketball.com/p/news.html', 'https://egybasketball.com/p/fun.html')
    head = head.replace('<a href="https://egybasketball.com/p/fun.html">الأخبار</a>',
                        '<a href="https://egybasketball.com/p/fun.html">مواقف وطرائف</a>')
    head = re.sub(r'("position":2,"name":")الأخبار(")', r'\1مواقف وطرائف\2', head)
    head = re.sub(r' ← <span>[^<]*</span></nav>', '</nav>', head)
    extra = ''.join([
        '<meta property="og:site_name" content="Egy Basketball">',
        '<meta property="og:locale" content="ar_EG">',
        '<meta property="og:image" content="', OG_IMG, '">',
        '<meta name="twitter:image" content="', OG_IMG, '">',
        '<meta property="article:published_time" content="', DATE_ISO, '">',
        '<meta property="article:section" content="مواقف وطرائف">',
        '<script type="application/ld+json">', json.dumps({
            "@context": "https://schema.org", "@type": "NewsArticle",
            "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
            "headline": TITLE, "description": DESC,
            "datePublished": DATE_ISO, "dateModified": DATE_ISO, "inLanguage": "ar",
            "author": {"@type": "Person", "name": "الحسين محمود محمد"},
            "publisher": {"@type": "Organization", "name": "Egy Basketball",
                          "url": "https://egybasketball.com/",
                          "logo": {"@type": "ImageObject", "url": "https://egybasketball.com/img/logo-b-64.png"}},
        }, ensure_ascii=False), '</script>'])
    head = head.replace('</head>', extra + '</head>', 1)
    head = dedupe_social(head)
    # a share card reads better without the site suffix, and the image needs alt text
    head = re.sub(r'(<meta\s+(?:property|name)=[\'"](?:og:title|twitter:title)[\'"]\s+content=)[\'"][^\'"]*[\'"]',
                  lambda m: m.group(1) + '"' + E(TITLE) + '"', head)
    alt = ('<meta property="og:image:alt" content="%s">'
           '<meta name="twitter:image:alt" content="%s">' % (E(ALT), E(ALT)))
    head = head.replace('</head>', alt + '</head>', 1)
    out = head + "<div class='post-body entry-content float-container'>" + body_html() + tail
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(out)
    return len(out)


def hub_card():
    fp = os.path.join(ROOT, 'p', 'fun.html')
    s = io.open(fp, encoding='utf8').read()
    if SLUG + '.html' in s:
        return 'hub: already listed'
    card = '<a class="card" href="%s.html"><b>%s</b><span>%s</span></a>' % (SLUG, E(TITLE), DATE_AR)
    m = re.search(r'(<h1[^>]*>.*?</h1>)', s, re.S)
    if not m:
        return 'hub: heading not found'
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s[:m.end()] + card + s[m.end():])
    return 'hub: card added'


def sitemap():
    fp = os.path.join(ROOT, 'sitemap-pages.xml')
    if not os.path.exists(fp):
        return 'sitemap: not found'
    s = io.open(fp, encoding='utf8').read()
    if URL in s:
        return 'sitemap: already listed'
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(
            s.replace('</urlset>', '<url><loc>%s</loc><lastmod>2026-12-31</lastmod></url>\n</urlset>' % URL))
    return 'sitemap: entry added'


print(PAGE, 'written' if APPLY else 'ready (dry)', build(), 'bytes')
print(hub_card())
print(sitemap())
