# -*- coding: utf-8 -*-
"""«مواقف وطرائف» article: the owner's own match story — The Squad Cairo 74–82 Alex Elite (25 Dec 2026).

The text is the owner's, published verbatim from fun_squad_match_story_2026_12_25.txt (the file keeps
his exact wording, emoji and hashtags). The page is cloned from the section's own article shell so the
header, nav, share row and the section's CSS stay identical.

Owner via Main (26 Dec 2026): a nice 1200x630 share image, and two-way links with the three articles
already in the section.

Usage: fun_squad_match_story_2026_12_25.py [ROOT] [--apply]
"""
import html
import io
import os
import re
import sys

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
APPLY = '--apply' in sys.argv

SLUG = 'fun-squad-alex-elite-story-2026-12-25'
PAGE = '%s/p/%s.html' % (ROOT, SLUG)
SHELL = '%s/p/fun-the-squad-alexandria-2026-12-22.html' % ROOT
TEXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fun_squad_match_story_2026_12_25.txt')
IMG = 'fun-squad-alex-elite-story-2026-12-25.jpg'
URL = 'https://egybasketball.com/p/%s.html' % SLUG
TITLE = 'خسرنا الماتش.. بس كسبنا اللمة والضحك والذكريات'
DESC = ('حكاية ماتش The Squad Cairo أمام Alex Elite في صالة المدينة الجامعية بسموحة: النتيجة ٧٤–٨٢، '
        'وثلاثيات وضحك وحكايات من قلب الملعب، بنص صاحب الحكاية.')
OLD_SLUG = 'fun-the-squad-alexandria-2026-12-22'
SIBLINGS = [
    ('fun-zawat-cairo-team-2026-12-18', 'الذوات القاهري يستعد للإسكندرية: ثلاثيات بالجملة واعتراضات على حكم مش موجود'),
    ('fun-zawat-cairo-alexandria-2026-12-18', 'الذوات القاهري في الإسكندرية: تدريب أخير وقطار فاخر جدًا'),
    ('fun-rodelfarag-night-2026-12-04', 'ليلة باسكت بطعم «الثلاثية اللي ما دخلتش» في مركز شباب روض الفرج'),
]
E = html.escape


def lines():
    raw = io.open(TEXT, encoding='utf-8').read().split('\n')
    return [x.strip() for x in raw if x.strip()]


def cards(ps):
    out = []
    for p in ps:
        head, _, body = p.partition(':')
        out.append('<div class="ts-pl"><span class="ts-n">%s</span><span><b>%s</b><small>%s</small></span></div>'
                   % (E(head.strip()[:2]), E(head.strip()[2:].strip() or head.strip()), E(body.strip())))
    return '<div class="ts-squad">%s</div>' % ''.join(out)


def body_html():
    L = lines()
    match = L[2:7]
    solo = L[7:10]
    stars = L[11:21]
    ending = L[22:28]
    tags = L[28] if len(L) > 28 else ''
    o = []
    o.append('<div class="tsx">')
    o.append('<div class="ts-hero"><img src="/img/%s" alt="%s" width="1200" height="630" loading="eager"></div>' % (IMG, E(TITLE)))
    o.append('<p class="ts-cap">%s — صالة المدينة الجامعية بسموحة، الإسكندرية</p>' % E('The Squad Cairo 74 – 82 Alex Elite'))
    o.append('<p class="dt">الجمعة ٢٥ ديسمبر ٢٠٢٦ · ودية</p>')
    o.append('<div class="ts-box"><p class="ts-bh">بيانات الماتش</p>'
             '<div class="ts-r"><span class="ts-k">النتيجة</span><span class="ts-v">The Squad Cairo ٧٤ – ٨٢ Alex Elite</span></div>'
             '<div class="ts-r"><span class="ts-k">اليوم</span><span class="ts-v">الجمعة ٢٥ ديسمبر ٢٠٢٦</span></div>'
             '<div class="ts-r"><span class="ts-k">المكان</span><span class="ts-v">صالة المدينة الجامعية بسموحة، الإسكندرية</span></div>'
             '<div class="ts-r"><span class="ts-k">المضيف</span><span class="ts-v">Alex Elite</span></div></div>')
    o.append('<p class="ts-lead">%s</p>' % E(match[0]))
    o.append('<h2>أصحاب الأرض كانوا محظوظين شوية</h2>')
    for p in match[1:]:
        o.append('<p>%s</p>' % E(p))
    o.append('<h2>يوم من أيام الإبداع الفردي</h2>')
    for p in solo:
        o.append('<p>%s</p>' % E(p))
    o.append('<h2>نجوم الليلة</h2>')
    o.append(cards(stars))
    o.append('<h2>وفي النهاية..</h2>')
    for p in ending:
        o.append('<p>%s</p>' % E(p))
    if tags:
        o.append('<p style="color:#E8590C;font-weight:800">%s</p>' % E(tags))
    o.append('<div class="rel"><b>حكايات تانية من القسم</b>' + ''.join(
        '<a href="https://egybasketball.com/p/%s.html">%s</a>' % (s, E(t)) for s, t in SIBLINGS) + '</div>')
    o.append('<!--SHR--><div class="ts-share"><span class="ts-shl">عجبتك الحكاية؟ ابعت اللينك</span></div>')
    o.append('<div class="byline" style="font-size:13.5px;color:#6b7280;font-weight:700;margin:18px 0 6px;'
             'border-top:1px solid #e5d5c2;padding-top:10px">إعداد: الحسين محمود محمد</div>')
    o.append('<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">للتواصل: '
             '<a href="mailto:elhossien@egybasketball.com" style="color:#E8590C;text-decoration:none">'
             'elhossien@egybasketball.com</a></div>')
    o.append('<p class="src">المصدر: نص صاحب الموقع (فريق The Squad Cairo) — اتنشر زي ما هو. تاريخ النشر: ٢٦ ديسمبر ٢٠٢٦.</p>')
    o.append('</div>')
    return ''.join(o)


def main():
    sh = io.open(SHELL, encoding='utf-8').read()
    s = sh
    # head fields
    s = re.sub(r'<title>[^<]*</title>', '<title>%s | Egy Basketball</title>' % E(TITLE), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + URL + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + E(DESC) + m.group(2), s, count=1)
    # the shell writes <meta property='og:title' content="..."/> (single-quoted key, double-quoted value)
    s = re.sub(r"(<meta property='og:title' content=\")[^\"]*(\")", lambda m: m.group(1) + E(TITLE) + ' | Egy Basketball' + m.group(2), s)
    s = re.sub(r"(<meta property='og:description' content=\")[^\"]*(\")", lambda m: m.group(1) + E(DESC) + m.group(2), s)
    s = re.sub(r"(<meta property='og:url' content=['\"]?)[^'\"]*(['\"]?)", lambda m: m.group(1) + URL + m.group(2), s)
    s = re.sub(r"(<meta name='twitter:title' content=\")[^\"]*(\")", lambda m: m.group(1) + E(TITLE) + ' | Egy Basketball' + m.group(2), s)
    s = re.sub(r"(<meta name='twitter:description' content=\")[^\"]*(\")", lambda m: m.group(1) + E(DESC) + m.group(2), s)
    s = s.replace('https://egybasketball.com/img/fun-the-squad-team-2026-12-22-share.jpg', 'https://egybasketball.com/img/%s' % IMG)
    # h1
    s = re.sub(r'<h1 class="post-title entry-title">.*?</h1>',
               '<h1 class="post-title entry-title"><span class="h1a">%s</span>'
               '<span class="h1b" dir="ltr"><span class="h1n">The Squad Cairo</span> <span class="h1n">74</span>'
               ' <span class="h1n">-</span> <span class="h1n">82</span> <span class="h1n">Alex Elite</span></span></h1>'
               % E(TITLE), s, count=1, flags=re.S)
    s = re.sub(r"<h1 class='post-title'>.*?</h1>",
               "<h1 class='post-title'><span class='h1a'>%s</span>"
               "<span class='h1b'><span class='h1n'>The Squad Cairo</span> <span class='h1n'>74</span>"
               " <span class='h1n'>–</span> <span class='h1n'>82</span> <span class='h1n'>Alex Elite</span></span></h1>"
               % E(TITLE), s, count=1, flags=re.S)
    # body: everything between the section CSS and the first SHR marker
    start = s.index('<style data-ts="1">')
    start = s.index('</style>', start) + len('</style>')
    end = s.index('<!--SHR-->', start)
    s = s[:start] + body_html() + s[end + len('<!--SHR-->'):]
    if not APPLY:
        print('dry run: would write %s (%d bytes)' % (PAGE, len(s)))
        return 0
    io.open(PAGE, 'w', encoding='utf-8').write(s)
    print('written %s (%d bytes)' % (PAGE, len(s)))
    link_back()
    return 0


REL = ('<a href="https://egybasketball.com/p/%s.html">%s</a>' % (SLUG, E(TITLE)))


def link_back():
    """two-way links: a link to the new story on each of the three, and a card on the section hub"""
    for slug, _t in SIBLINGS:
        f = '%s/p/%s.html' % (ROOT, slug)
        try:
            h = io.open(f, encoding='utf-8').read()
        except OSError:
            print('missing sibling', f)
            continue
        if SLUG in h:
            print('link already on', slug)
            continue
        m = re.search(r'<div class="rel">.*?</div>', h, re.S)
        if m:
            h = h[:m.end() - 6] + REL + h[m.end() - 6:]
        else:
            h = h.replace('<!--SHR-->', '<div class="rel"><b>حكايات تانية من القسم</b>' + REL + '</div><!--SHR-->', 1)
        io.open(f, 'w', encoding='utf-8').write(h)
        print('linked from', slug)
    hub = '%s/p/fun.html' % ROOT
    h = io.open(hub, encoding='utf-8').read()
    if SLUG in h:
        print('hub card already there')
        return
    card = ('<a class="card" href="%s.html"><b>خسرنا الماتش.. بس كسبنا اللمة والضحك والذكريات</b>'
            '<span>٢٦ ديسمبر ٢٠٢٦</span></a>' % SLUG)
    i = h.find('<h1 class=\'post-title entry-title\'>')
    j = h.find('</h1>', i)
    if i > 0 and j > i:
        h = h[:j + 5] + card + h[j + 5:]
        io.open(hub, 'w', encoding='utf-8').write(h)
        print('hub card added')


if __name__ == '__main__':
    sys.exit(main())
