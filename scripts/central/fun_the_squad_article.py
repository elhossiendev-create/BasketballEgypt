# -*- coding: utf-8 -*-
"""«الطرائف» article: The Squad Cairo vs Alexandria Basketball Elite (friendly, 25 Dec 2026).

Owner-supplied text, published verbatim (22 Dec 2026). Adds the two related-story links at the end,
a link from the «ارجع للباسكت» page, and lists it at the top of the الطرائف hub.

Usage: fun_the_squad_article.py [ROOT] [--apply]
"""
import html, io, os, re, sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv

SLUG = 'fun-the-squad-alexandria-2026-12-22'
PAGE = 'p/%s.html' % SLUG
TITLE = 'الإسكندرية × القاهرة.. The Squad يستعد لمواجهة Alex Elite الجمعة'
DATE_AR = '٢٢ ديسمبر ٢٠٢٦'
URL = 'https://egybasketball.com/p/%s.html' % SLUG
E = html.escape

BODY = [
    ('p', 'من روض الفرج إلى عروس البحر المتوسط.. رحلة جديدة يخوضها فريق The Squad Cairo، عندما يحل ضيفًا على فريق Alexandria Basketball Elite Team، مساء الجمعة 25 ديسمبر 2026، في مواجهة ودية بالصالة المغطاة بمدينة جامعة سموحة بالإسكندرية.'),
    ('h2', 'استعدادات خاصة قبل المواجهة'),
    ('p', 'في إطار التحضير للقاء، خاض لاعبو The Squad تدريبًا إضافيًا يوم الاثنين، لرفع درجة الجاهزية والاستعداد للتحدي المنتظر، قبل السفر إلى الإسكندرية يوم الخميس.'),
    ('p', 'The Squad هو فريق من الأصدقاء جمعتهم محبة كرة السلة، واعتادوا اللعب معًا في منطقة روض الفرج، قبل أن تتحول لقاءاتهم المستمرة إلى فريق يحمل اسمًا وروحًا خاصة.'),
    ('p', 'وهذه المرة، يخرج الفريق من ملعبه المعتاد لخوض تجربة جديدة أمام فريق من الإسكندرية، في مواجهة تجمع بين المنافسة ومتعة اللعبة وروح الصداقة.'),
    ('h2', 'THE SQUAD | القائمة المنتظرة 🏀'),
    ('p', 'يدخل The Squad المواجهة بقائمة تضم 10 لاعبين:'),
    ('ol', ['فؤش', 'محمود', 'جودة', 'هشام', 'وليد', 'حازم', 'كريم', 'عمران', 'أحمد غلاب', 'كابتن الحسيني – لاعب ومدير فني']),
    ('p', 'ويقود كابتن الحسيني الفريق فنيًا، مع مشاركته داخل الملعب كلاعب، في تجربة تجمع بين القيادة الفنية وروح المشاركة الجماعية.'),
    ('h2', 'ALEXANDRIA vs CAIRO | BATTLE FOR THE COURT'),
    ('p', 'على الجانب الآخر، يستضيف Alexandria Basketball Elite Team المواجهة على ملعبه بمدينة جامعة سموحة، في لقاء يجمع لاعبي كرة السلة من القاهرة والإسكندرية.'),
    ('p', 'وبعيدًا عن حسابات البطولات الرسمية، تحمل المباراة طابعًا تنافسيًا خاصًا، وفرصة لتبادل الخبرات والاستمتاع باللعبة، مع رغبة كل فريق في تقديم أفضل ما لديه وتحقيق الفوز.'),
    ('h2', 'MATCH DETAILS | تفاصيل المباراة'),
    ('ul', ['🏀 المباراة: Alexandria Basketball Elite Team × The Squad Cairo',
            '📅 التاريخ: الجمعة 25 ديسمبر 2026',
            '⏰ موعد المباراة: 9:00 مساءً',
            '📍 الملعب: الصالة المغطاة – Smouha University City',
            '🏆 نوع المباراة: Friendly Game – مباراة ودية']),
    ('h2', 'LIVE STREAM | المباراة على الهواء مباشرة 📺'),
    ('p', 'يمكن للأصدقاء والمتابعين مشاهدة المواجهة عبر البث المباشر أونلاين من خلال قناة فريق Alexandria Basketball Elite Team على YouTube.'),
    ('p', '📺 قناة البث المباشر: <a href="https://www.youtube.com/@basketballelite00" rel="nofollow noopener" target="_blank">https://www.youtube.com/@basketballelite00</a>'),
    ('p', 'ويمكن متابعة أخبار الفريق وإعلانات البث عبر صفحته على Facebook: <a href="https://www.facebook.com/profile.php?id=100086578006574" rel="nofollow noopener" target="_blank">صفحة Alexandria Basketball Elite Team</a>'),
    ('h2', 'الجمعة موعدنا.. والكرة هي الحكم! 🔥'),
    ('p', 'من روض الفرج إلى الإسكندرية.. رحلة جديدة، وفريق واحد يجمعه الشغف بكرة السلة.'),
    ('p', 'هل ينجح The Squad في العودة بانتصار إلى القاهرة، أم يستغل Alex Elite عاملي الأرض والجمهور ويحسم المواجهة لصالحه؟'),
    ('p', '<b>Alexandria vs Cairo – Battle for the Court!</b>'),
    ('p', 'تابعوا كواليس الرحلة والمباراة والنتيجة النهائية عبر Egy Basketball.'),
    ('p', '🏀 Egy Basketball | More Than a Game'),
]

RELATED = [('https://egybasketball.com/p/fun-zawat-cairo-team-2026-12-18.html',
            'الذوات القاهري يستعد للإسكندرية: ثلاثيات بالجملة واعتراضات على حكم مش موجود'),
           ('https://egybasketball.com/p/fun-rodelfarag-night-2026-12-04.html',
            'ليلة باسكت بطعم «الثلاثية اللي ما دخلتش» في مركز شباب روض الفرج')]

CSS = """
body{margin:0;background:#FFF7EC;color:#1B2A41;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;line-height:1.85}
main{max-width:760px;margin:0 auto;padding:16px 14px 34px}
h1{font-size:23px;line-height:1.5;margin:6px 0 10px}
h2{font-size:18px;margin:24px 0 8px;color:#16233a}
p{margin:0 0 12px;font-size:16px}
ul,ol{margin:0 0 14px;padding-inline-start:22px;font-size:16px}
li{margin:4px 0}
a{color:#B23A2E}
.meta{color:#6b7280;font-size:13px;margin:0 0 14px}
.rel{background:#fff;border:1px solid #e5d5c2;border-radius:12px;padding:12px 14px;margin:22px 0 0}
.rel b{display:block;margin-bottom:6px;font-size:14px}
.rel a{display:block;font-size:14px;margin:6px 0}
.src{margin-top:18px;font-size:12.5px;color:#6b7280;line-height:1.8}
"""


def body_html():
    out = []
    for kind, val in BODY:
        if kind == 'p':
            out.append('<p>%s</p>' % val)
        elif kind == 'h2':
            out.append('<h2>%s</h2>' % E(val))
        elif kind == 'ul':
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % E(x) for x in val))
        elif kind == 'ol':
            out.append('<ol>%s</ol>' % ''.join('<li>%s</li>' % E(x) for x in val))
    return ''.join(out)


def page():
    rel = ''.join('<a href="%s">%s</a>' % (u, E(t)) for u, t in RELATED)
    return ''.join([
        '<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>', E(TITLE), ' | Egy Basketball</title>',
        '<meta name="description" content="The Squad Cairo يحل ضيفًا على Alexandria Basketball Elite Team في مباراة ودية الجمعة 25 ديسمبر 2026 بالصالة المغطاة بمدينة جامعة سموحة بالإسكندرية — القائمة وتفاصيل المباراة والبث المباشر.">',
        '<link rel="canonical" href="', URL, '">',
        '<meta property="og:type" content="article"><meta property="og:title" content="', E(TITLE), '">',
        '<meta property="og:description" content="مواجهة ودية بين The Squad Cairo وAlex Elite بالإسكندرية الجمعة 25 ديسمبر 2026.">',
        '<meta property="og:url" content="', URL, '"><meta property="og:locale" content="ar_EG">',
        '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="', E(TITLE), '">',
        '<style>', CSS, '</style></head><body><main>',
        '<p class="meta"><a href="fun.html">الطرائف</a> › ', DATE_AR, '</p>',
        '<h1>', E(TITLE), ' 🏀🔥</h1>',
        body_html(),
        '<div class="rel"><b>حكايات تانية عن نفس الفريق</b>', rel, '</div>',
        '<p class="src">المصدر: نص من فريق The Squad Cairo (عبر صاحب الموقع). تاريخ النشر: ', DATE_AR, '.</p>',
        '</main></body></html>'])


def link_from_hub():
    fp = os.path.join(ROOT, 'p', 'fun.html')
    s = io.open(fp, encoding='utf8').read()
    if SLUG + '.html' in s:
        return 'hub: already listed'
    card = ('<a class="card" href="%s.html"><b>%s</b><span>%s</span></a>' % (SLUG, E(TITLE), DATE_AR))
    # insert right after the hub heading block
    m = re.search(r'(<h1[^>]*>.*?</h1>)', s, re.S)
    if not m:
        return 'hub: heading not found'
    s2 = s[:m.end()] + card + s[m.end():]
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s2)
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
        s2 = s[:anchor] + block + s[anchor:]
        if APPLY:
            io.open(fp, 'w', encoding='utf8').write(s2)
        return name + ': link added'
    return 'get-back page not found'


def main():
    if APPLY:
        io.open(os.path.join(ROOT, PAGE), 'w', encoding='utf8').write(page())
    print(PAGE, 'written' if APPLY else 'ready (dry)')
    print(link_from_hub())
    print(link_from_getback())


if __name__ == '__main__':
    main()
