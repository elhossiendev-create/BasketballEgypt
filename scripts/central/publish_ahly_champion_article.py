#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the owner's own article: Al Ahly, Cairo Region U14 girls champions (7 Dec 2026).

The Arabic text is the owner's wording, verbatim (headline + three paragraphs). No numbers are
added, removed or changed. English page is a faithful translation with the same numbers.

Writes: p/news-ahly-cairo-u14g-champion-2026-12-07.html,
        en/p/en-news-ahly-cairo-u14g-champion-2026-12-07.html,
        the news-index row, and the sitemap-news.xml entries with the ar/en alternates.
No images: text only (owner instruction).

Usage: publish_ahly_champion_article.py [ROOT]
"""
import html
import json
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
PUB = '2026-12-07'
SLUG = 'news-ahly-cairo-u14g-champion-2026-12-07'
EN_SLUG = 'en-news-ahly-cairo-u14g-champion-2026-12-07'
AR_URL = SITE + '/p/' + SLUG + '.html'
EN_URL = SITE + '/en/p/' + EN_SLUG + '.html'

AR_TITLE = 'الأهلي بطل منطقة القاهرة لكرة السلة تحت ١٤ سنة بنات'
AR_DESC = ('الأهلي يتوّج ببطولة منطقة القاهرة لكرة السلة تحت 14 سنة بنات بعد فوزه على الجزيرة '
           '82-69 في المباراة النهائية للدورة المجمعة باستاد القاهرة.')
AR_PARAS = [
    'توّج فريق الأهلي ببطولة منطقة القاهرة لكرة السلة (تحت ١٤ سنة بنات)، بعد فوزه على فريق الجزيرة '
    'بنتيجة (82 - 69) في المباراة النهائية للدورة المجمعة، التي أُقيمت على الصالة رقم 3 بمجمع '
    'الصالات المغطاة باستاد القاهرة.',
    'وقدّمت لاعبات الفريقين مستوى فنيًا مميزًا، لكن الأهلي فرض أفضليته في اللقاء وحسم اللقب '
    'بفارق 13 نقطة.',
    'مبروك لفريق الأهلي ولجهازه الفني وكل التوفيق للجزيرة، ونتمنى للجميع مزيدًا من التألق '
    'في المنافسات القادمة.',
]

EN_TITLE = 'Al Ahly win the Cairo Region U14 girls basketball championship'
EN_DESC = ('Al Ahly are crowned Cairo Region U14 girls basketball champions after beating Gezira 82-69 '
           'in the final match of the round-robin at the Cairo Stadium.')
EN_PARAS = [
    'Al Ahly were crowned champions of the Cairo Region U14 girls basketball championship after beating '
    'Gezira 82-69 in the final match of the round-robin, played on Court 3 at the Cairo Stadium indoor '
    'halls complex.',
    'The players of both teams produced a fine performance, but Al Ahly imposed their superiority and '
    'sealed the title by a 13-point margin.',
    'Congratulations to Al Ahly and their coaching staff, and the best of luck to Gezira; we wish '
    'everyone more success in the coming competitions.',
]

BY_AR = 'إعداد: الحسين محمود محمد'
BY_EN = 'Prepared by: Elhossien Mohamed'
MAIL = 'egyptbasketballhub@gmail.com'


def para(p):
    return '<p>%s</p>' % html.escape(p, quote=False)


AR_BODY = (
    '<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;width:100%;'
    'font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">' + html.escape(AR_TITLE) + '</h1>'
    '<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">' + BY_AR + '</p>'
    '<p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">للتواصل: '
    '<a href="mailto:%s" style="color:#E8590C;text-decoration:none;font-weight:700">%s</a></p>' % (MAIL, MAIL)
    + ''.join(para(p) for p in AR_PARAS)
    + '<p><a href="c-u14-girls.html">ناشئات تحت 14 سنة — منطقة القاهرة: المباريات والترتيب</a> · '
      '<a href="s-cairo-u14g.html">ترتيب المراكز من 1 إلى 4 ومن 5 إلى 8</a></p>'
      '<p><a href="news-u14g-final-crowd-2026-12-07.html">أجواء التشجيع في نهائي ناشئات 14 سنة '
      'بين الأهلي والجزيرة (فيديو)</a> · <a href="news.html">كل الأخبار</a></p>'
)

EN_BODY = (
    '<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;width:100%;'
    'font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">' + html.escape(EN_TITLE) + '</h1>'
    '<p style="display:block;float:none;clear:both;width:100%;margin:2px 0 10px;font-size:14px;'
    'color:#1B2A41;font-weight:700">' + BY_EN + '</p>'
    '<p style="margin:0 0 10px;font-size:13px;color:#6b7280">Contact: '
    '<a href="mailto:%s" style="color:#E8590C;text-decoration:none;font-weight:700">%s</a></p>' % (MAIL, MAIL)
    + ''.join(para(p) for p in EN_PARAS)
    + '<p><a href="../../p/c-u14-girls.html">U14 girls, Cairo Region: fixtures and standings (Arabic)</a> · '
      '<a href="news.html">All news</a></p>'
)


def build(shell_path, old_title, old_desc, old_url, new_title, new_desc, new_url, body, lang):
    s = open(shell_path, encoding='utf8').read()
    i = s.find("<div class='post-body")
    j = s.find("<div class='post-bottom'")
    if i < 0 or j < 0:
        raise SystemExit('shell markers missing in ' + shell_path)
    head = s[:i]
    head = head.replace(old_title, new_title)
    head = head.replace(html.escape(old_desc, quote=False), html.escape(new_desc, quote=False))
    head = head.replace(old_desc, new_desc)
    head = head.replace(old_url, new_url)
    head = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', head, flags=re.S)
    jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                     "mainEntityOfPage": {"@type": "WebPage", "@id": new_url},
                     "headline": new_title[:110], "description": new_desc,
                     "datePublished": PUB + "T22:40:00+02:00",
                     "dateModified": PUB + "T22:40:00+02:00", "inLanguage": lang,
                     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                     "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                    ensure_ascii=False)
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jl, 1)
    out = head + "<div class='post-body entry-content float-container'>" + body + s[j:]
    # the shell repeats its own title/description in extra SEO metas, breadcrumbs and video JSON-LD
    # that live outside the replaced region: rewrite them all, then drop the old article/video blocks.
    out = out.replace(old_title, new_title)
    out = out.replace(html.escape(old_desc, quote=False), html.escape(new_desc, quote=False))
    out = out.replace(old_desc, new_desc)
    out = out.replace(old_url, new_url)
    out = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?"VideoObject"(?:(?!</script>).)*?</script>',
                 '', out, flags=re.S)
    out = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?"NewsArticle"(?:(?!</script>).)*?</script>',
                 '', out, flags=re.S)
    return out


def main():
    ar = build(ROOT + '/p/news-u14g-final-crowd-2026-12-07.html',
               'أجواء التشجيع في نهائي ناشئات 14 سنة بين الأهلي والجزيرة',
               'ثلاث مقاطع فيديو من داخل صالة نهائي ناشئات تحت 14 سنة بين الأهلي والجزيرة: '
               'جمهور في الاستاندات، علم أحمر كبير، وأجواء الصالة.',
               SITE + '/p/news-u14g-final-crowd-2026-12-07.html',
               AR_TITLE, AR_DESC, AR_URL, AR_BODY, 'ar')
    en = build(ROOT + '/en/p/en-news-u14g-final-crowd-2026-12-07.html',
               'Crowd atmosphere at the U14 girls final between Al Ahly and Gezira',
               'Three clips from the stands at the Egyptian U14 girls final between Al Ahly and Gezira: '
               'spectators, a large red flag and the atmosphere inside the hall.',
               SITE + '/en/p/en-news-u14g-final-crowd-2026-12-07.html',
               EN_TITLE, EN_DESC, EN_URL, EN_BODY, 'en')
    # leftover guard: the shell's own words must not survive in the new pages
    for name, page, forbidden in (('ar', ar, ['أجواء التشجيع في نهائي', 'ثلاث مقاطع فيديو']),
                                  ('en', en, ['Crowd atmosphere at the U14 girls final',
                                              'Three clips from the stands'])):
        bi = page.find("<div class='post-body")
        bj = page.find("<div class='post-bottom'")
        region = page[bi:bj if bj > 0 else None]
        for f in forbidden:
            if f in region:
                raise SystemExit('refusing to write %s: shell leftover %r' % (name, f))
    open(ROOT + '/p/%s.html' % SLUG, 'w', encoding='utf8').write(ar)
    open(ROOT + '/en/p/%s.html' % EN_SLUG, 'w', encoding='utf8').write(en)
    print('wrote AR + EN pages')

    idx = ROOT + '/p/news.html'
    s = open(idx, encoding='utf8').read()
    if SLUG not in s:
        li = ('<li><a href="%s.html">%s</a><br><small>7 ديسمبر 2026</small><br>'
              'الأهلي بطل منطقة القاهرة ناشئات تحت 14 سنة بعد الفوز على الجزيرة 82-69 في '
              'المباراة النهائية للدورة المجمعة.</li>' % (SLUG, html.escape(AR_TITLE)))
        anchor = '<li><a href="news-u14g-final-crowd-2026-12-07.html">'
        if anchor in s:
            s = s.replace(anchor, li + anchor, 1)
        else:
            raise SystemExit('news index anchor not found')
        open(idx, 'w', encoding='utf8').write(s)
        print('news index row added')
    else:
        print('news index already has the item')

    sm = ROOT + '/sitemap-news.xml'
    x = open(sm, encoding='utf8').read()
    if AR_URL not in x:
        alt = ('<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
               '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
               '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (AR_URL, EN_URL, AR_URL))
        entries = ('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>'
                   '<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>' % (AR_URL, PUB, alt, EN_URL, PUB, alt))
        x = x.replace('</urlset>', entries + '</urlset>', 1)
        open(sm, 'w', encoding='utf8').write(x)
        print('sitemap entries added')
    else:
        print('sitemap already has the item')


if __name__ == '__main__':
    main()
