#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the U14 girls final crowd video as a news page (AR + EN).

The page describes only what the video shows: an indoor hall, spectators standing along the
sideline, a large red flag, players on the floor. No score, no names, no numbers - the result is
not confirmed yet, so the page says so.

Files it expects in the repo (already committed):
  video/u14g-final-crowd-2026-12-07.mp4          the owner's clip
  img/u14g-final-crowd-2026-12-07-poster.jpg     first visible frame, used as the poster

Both pages are built on today's news pages (same shell the news builder uses): the old title,
description, URL, JSON-LD and post body are replaced, nothing else is touched.

Usage: publish_u14g_crowd_video.py [ROOT]
"""
import html
import json
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
SLUG = 'u14g-final-crowd-2026-12-07'
EN_SLUG = 'en-news-' + SLUG
PUB = '2026-12-07'
VID = '/video/%s.mp4' % SLUG
POSTER = '/img/%s-poster.jpg' % SLUG
VID2 = '/video/%s-2.mp4' % SLUG
POSTER2 = '/img/%s-2-poster.jpg' % SLUG
VID3 = '/video/%s-3.mp4' % SLUG
POSTER3 = '/img/%s-3-poster.jpg' % SLUG
E = lambda s: html.escape(str(s), quote=False)

AR_TITLE = 'أجواء التشجيع في نهائي ناشئات 14 سنة بين الأهلي والجزيرة'
AR_DESC = ('ثلاثة مقاطع فيديو من مدرجات نهائي ناشئات تحت 14 سنة بين الأهلي والجزيرة: جمهور وعلم أحمر '
           'وأجواء تشجيع داخل الصالة.')
AR_BODY = (
    '<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">إعداد: الحسين محمود محمد</p>'
    '<p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">للتواصل: '
    '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">'
    'egyptbasketballhub@gmail.com</a></p>'
    '<p>ثلاث مقاطع فيديو من داخل صالة نهائي ناشئات تحت 14 سنة بين الأهلي والجزيرة.</p>'
    '<p>المقطع الأول من المدرجات: جمهور في الاستاندات، وعدد من المشجعين واقفين على جانب الملعب، '
    'وعلم أحمر كبير بيترفع في الهوا، ولاعبات على أرضية الملعب.</p>'
    '<p>المقطع التاني من ورا سور الصالة: المدرجات ورا السور، وأرضية الصالة خضراء، ولاعبات باللبس الأحمر '
    'في صف على أرضية الملعب، والجمهور في المدرجات، وفي آخر اللقطة كراسي صفراء في الاستاندات.</p>'
    '<p>المقطع التالت لعب فعلي على أرضية الصالة الخضراء: لاعيبات بلبس أحمر وأسود بيتحركوا على الملعب '
    'والكرة بتتنقل بينهم، والسلال في طرفي الملعب، والجمهور في الاستاندات، ولقطات من ورا السور.</p>'
    '<figure class="vidfig" style="margin:16px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">متصفحك لا يدعم تشغيل الفيديو. '
    '<a href="%s">تحميل الفيديو</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'أجواء المدرجات في نهائي ناشئات تحت 14 سنة بين الأهلي والجزيرة</figcaption></figure>'
    '<figure class="vidfig" style="margin:10px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">متصفحك لا يدعم تشغيل الفيديو. '
    '<a href="%s">تحميل الفيديو</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'من ورا سور الصالة: اللاعبات بالأحمر على أرضية الملعب والجمهور في الاستاندات</figcaption></figure>'
    '<figure class="vidfig" style="margin:10px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">متصفحك لا يدعم تشغيل الفيديو. '
    '<a href="%s">تحميل الفيديو</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'لعب على أرضية الصالة والجمهور في الاستاندات</figcaption></figure>'
    '<p class="src">فيديو: الحسين محمود محمد</p>'
    '<p>النتيجة الرسمية: <a href="news-ahly-cairo-u14g-champion-2026-12-07.html">الأهلي بطل منطقة القاهرة '
    'لكرة السلة تحت ١٤ سنة بنات</a>.</p>'
    '<p><a href="c-u14-girls.html">ناشئات تحت 14 سنة: كل المباريات والترتيب</a> · '
    '<a href="news.html">كل الأخبار</a></p>'
) % (POSTER, VID, VID, POSTER2, VID2, VID2, POSTER3, VID3, VID3)

EN_TITLE = 'Crowd atmosphere at the U14 girls final between Al Ahly and Gezira'
EN_DESC = ('Three clips from the stands at the Egyptian U14 girls final between Al Ahly and Gezira: '
           'spectators, a large red flag and the atmosphere inside the hall.')
EN_BODY = (
    '<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;width:100%;font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">' + EN_TITLE + '</h1>'
    '<p style="display:block;float:none;clear:both;width:100%;margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">Prepared by: Elhossien Mohamed</p>'
    '<p style="margin:0 0 10px;font-size:13px;color:#6b7280">Contact: '
    '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">'
    'egyptbasketballhub@gmail.com</a></p>'
    '<p>Three clips from inside the hall at the Egyptian U14 girls final between Al Ahly and Gezira.</p>'
    '<p>The first is from the stands: spectators in the stands, a group of fans standing along the sideline, '
    'a large red flag being waved, and players on the floor.</p>'
    '<p>The second is from behind the barrier at the side of the hall: the stands behind the fence, the hall\'s '
    'green floor, players in red lined up on the floor, the crowd in the stands, and a closing shot of yellow '
    'seats in the stands.</p>'
    '<p>The third is actual play on the green floor: players in red and black moving on the court, the ball '
    'being played, the baskets at both ends, the crowd in the stands, and shots from behind the barrier.</p>'
    '<figure class="vidfig" style="margin:16px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">Your browser does not support the video tag. '
    '<a href="%s">Download the video</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'Crowd atmosphere at the U14 girls final between Al Ahly and Gezira</figcaption></figure>'
    '<figure class="vidfig" style="margin:10px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">Your browser does not support the video tag. '
    '<a href="%s">Download the video</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'Behind the barrier: players in red on the green floor and the crowd in the stands</figcaption></figure>'
    '<figure class="vidfig" style="margin:10px 0 10px;text-align:center">'
    '<video controls playsinline preload="metadata" poster="%s" '
    'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
    '<source src="%s" type="video/mp4">Your browser does not support the video tag. '
    '<a href="%s">Download the video</a></video>'
    '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
    'Play on the green floor and the crowd in the stands</figcaption></figure>'
    '<p class="src">Video: Elhossien Mohamed</p>'
    '<p>The official result: <a href="../en-news-ahly-cairo-u14g-champion-2026-12-07.html">Al Ahly win the '
    'Cairo Region U14 girls basketball championship</a>.</p>'
    '<p><a href="../../p/c-u14-girls.html">U14 girls: fixtures and standings (Arabic)</a> · '
    '<a href="news.html">All news</a></p>'
) % (POSTER, VID, VID, POSTER2, VID2, VID2, POSTER3, VID3, VID3)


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
    # one fresh NewsArticle block, no leftovers from the shell page
    head = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', head, flags=re.S)
    jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                     "mainEntityOfPage": {"@type": "WebPage", "@id": new_url},
                     "headline": new_title[:110], "description": new_desc,
                     "datePublished": PUB + "T20:00:00+02:00",
                     "dateModified": PUB + "T20:00:00+02:00", "inLanguage": lang,
                     "video": [{"@type": "VideoObject", "name": new_title,
                                "thumbnailUrl": SITE + POSTER, "contentUrl": SITE + VID,
                                "uploadDate": PUB + "T20:00:00+02:00"},
                               {"@type": "VideoObject", "name": new_title + ' (2)',
                                "thumbnailUrl": SITE + POSTER2, "contentUrl": SITE + VID2,
                                "uploadDate": PUB + "T21:05:00+02:00"},
                               {"@type": "VideoObject", "name": new_title + ' (3)',
                                "thumbnailUrl": SITE + POSTER3, "contentUrl": SITE + VID3,
                                "uploadDate": PUB + "T21:15:00+02:00"}],
                     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                     "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                    ensure_ascii=False)
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jl, 1)
    out = head + "<div class='post-body entry-content float-container'>" + body + s[j:]
    return out


def main():
    ar_shell = ROOT + '/p/news-assem-marei-lg-sk-2026-12-07.html'
    en_shell = ROOT + '/en/p/en-news-assem-marei-lg-sk-2026-12-07.html'
    ar = build(ar_shell,
               'عاصم مرعي: 14 نقطة و14 متابعة ودبل دبل سابع على التوالي في فوز LG الكبير على سول SK',
               'عاصم مرعي سجل 14 نقطة و14 متابعة و6 تمريرات في فوز تشانجوون LG على سول SK 85-61 بالدوري الكوري، ودبل دبل سابع على التوالي.',
               '%s/p/news-assem-marei-lg-sk-2026-12-07.html' % SITE,
               AR_TITLE, AR_DESC, '%s/p/news-%s.html' % (SITE, SLUG), AR_BODY, 'ar')
    en = build(en_shell,
               'Assem Marei: 14 points, 14 rebounds and a seventh straight double-double as LG rout Seoul SK',
               'Assem Marei had 14 points, 14 rebounds and 6 assists as Changwon LG beat Seoul SK 85-61 in the Korean Basketball League, his seventh consecutive double-double.',
               '%s/en/p/en-news-assem-marei-lg-sk-2026-12-07.html' % SITE,
               EN_TITLE, EN_DESC, '%s/en/p/%s.html' % (SITE, EN_SLUG), EN_BODY, 'en')
    # language alternates both ways
    for page, other, other_lang in ((ar, '%s/en/p/%s.html' % (SITE, EN_SLUG), 'en'),
                                    (en, '%s/p/news-%s.html' % (SITE, SLUG), 'ar')):
        pass
    ar = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', ar)
    en = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', en)
    alts = ('<link rel="alternate" hreflang="ar" href="%s/p/news-%s.html">'
            '<link rel="alternate" hreflang="en" href="%s/en/p/%s.html">'
            '<link rel="alternate" hreflang="x-default" href="%s/p/news-%s.html">'
            % (SITE, SLUG, SITE, EN_SLUG, SITE, SLUG))
    ar = ar.replace('</head>', alts + '</head>', 1)
    en = en.replace('</head>', alts + '</head>', 1)
    open(ROOT + '/p/news-%s.html' % SLUG, 'w', encoding='utf8').write(ar)
    open(ROOT + '/en/p/%s.html' % EN_SLUG, 'w', encoding='utf8').write(en)
    print('wrote p/news-%s.html (%d) and en/p/%s.html (%d)'
          % (SLUG, len(ar), EN_SLUG, len(en)))
    # news index entry
    idx = ROOT + '/p/news.html'
    s = open(idx, encoding='utf8').read()
    if 'news-%s.html' % SLUG in s:
        print('index already has the item')
    else:
        li = ('<li><a href="news-%s.html">%s</a><br><small>7 ديسمبر 2026</small><br>%s</li>'
              % (SLUG, AR_TITLE, AR_DESC))
        m = re.search(r'<ul class="nl">', s)
        s = s[:m.end()] + li + s[m.end():]
        open(idx, 'w', encoding='utf8').write(s)
        print('index entry added')
    # sitemap
    sm = ROOT + '/sitemap-news.xml'
    x = open(sm, encoding='utf8').read()
    arurl = '%s/p/news-%s.html' % (SITE, SLUG)
    if arurl in x:
        print('sitemap already has the item')
    else:
        entry = ('<url><loc>%s</loc><lastmod>%s</lastmod>'
                 '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
                 '<xhtml:link rel="alternate" hreflang="en" href="%s/en/p/%s.html"/>'
                 '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n'
                 % (arurl, PUB, arurl, SITE, EN_SLUG, arurl))
        m = re.search(r'(<urlset[^>]*>\s*\n)', x)
        x = x[:m.end()] + entry + x[m.end():]
        open(sm, 'w', encoding='utf8').write(x)
        print('sitemap entry added')


if __name__ == '__main__':
    main()
