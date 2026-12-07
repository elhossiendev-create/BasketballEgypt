#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish one hand-written article (Assem Marei, LG vs Seoul SK, 7 Dec 2026) as a news item.

Writes:
  * the row in the `news` table (Arabic) - the page itself is built by news_pages.py from that row
  * the English twin en/p/en-news-<slug>.html, built on the EN news shell (same technique as
    news_en_auto.build, but self-contained: importing that module would run its whole auto-news
    loop, which the owner has switched off)
  * the sitemap-news.xml entry with the ar/en alternates

Text is the owner's file verbatim (title, paragraphs, byline, contact). Hashtags, the alternative
title and the editorial notes in the source file are not published. No image: the site default
og:image is kept.

Usage: publish_marei_article.py [ROOT]
"""
import datetime
import html
import json
import os
import re
import sqlite3
import sys
import urllib.parse as U

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'assem-marei-lg-sk-2026-12-07'
EN_SLUG = 'en-news-' + SLUG
PUBLISHED = '2026-12-07'

AR_TITLE = 'عاصم مرعي: 14 نقطة و14 متابعة ودبل دبل سابع على التوالي في فوز LG الكبير على سول SK'
AR_DESC = ('عاصم مرعي سجل 14 نقطة و14 متابعة و6 تمريرات في فوز تشانجوون LG على سول SK 85-61 '
           'بالدوري الكوري، ودبل دبل سابع على التوالي.')

AR_PARAS = [
    'في السابع من ديسمبر/كانون الأول، فاز تشانجوون LG على سول SK بنتيجة 85-61 على ملعب تشانجوون في الدوري الكوري للمحترفين 2026-27، في مباراة سجل فيها عاصم مرعي 14 نقطة و14 متابعة و6 تمريرات.',
    'وبحسب شوسن سبورتس، كان هذا الدبل دبل السابع على التوالي لمرعي. وذكرت يونهاب أن LG أنهى المباراة بتفوق واضح في المتابعات (41-25)، وأن الفوز رفعه إلى 9 انتصارات و10 خسائر وخامس منفرد في الترتيب، بعد خسارة ثقيلة أمام دايغو كوجاس 58-73 قبل يومين.',
    'وإلى جانب مرعي، سجل آرشي جودوين 21 نقطة، ويانج جون سوك 11 نقطة و4 متابعات و6 تمريرات في يوم عيد ميلاده، وعاد يو جي سانج من الإصابة بـ11 نقطة منها ثلاث رميات ثلاثية، بحسب شوسن ويونهاب. وسجل LG 12 رميات ثلاثية بنسبة 41%، وفق باسكت كوريا. أما سول SK، فكان أفضل لاعبيه جيميل وارني بـ19 نقطة و9 متابعات و7 تمريرات.',
    'وخلال الموسم، يبلغ متوسط مرعي 16.3 نقطة و14.1 متابعة و5.8 تمريرة و53.6% في التصويب من الميدان في 18 مباراة، وهو الأول في الدوري في المتابعات والخامس في التمريرات، بحسب سكور بيس.',
    'ويلعب LG مباراته القادمة يوم 12 ديسمبر/كانون الأول أمام موبيس فيبوس، بحسب باسكتورا.',
]

SOURCES = [
    ('يونهاب: تقرير فوز LG على سول SK', 'https://www.yna.co.kr/view/AKR20261207164000007'),
    ('شوسن سبورتس: الدبل دبل السابع على التوالي', 'https://www.chosun.com/english/sports-en/2026/12/07/XHQNBRDC25FULCFHEGDXQ5PKRQ/'),
    ('باسكت كوريا: تقرير المباراة', 'https://www.basketkorea.com/news/newsview.php?ncode=1065624279112135'),
    ('سكور بيس: متوسطات مرعي 2026-27', 'https://www.scorebase.kr/players/291432?league=KBL'),
    ('باسكتورا: مواعيد LG القادمة', 'https://basketora.app/team/lg-sakers'),
]

EN_TITLE = ('Assem Marei: 14 points, 14 rebounds and a seventh straight double-double as LG rout Seoul SK')
EN_DESC = ('Assem Marei had 14 points, 14 rebounds and 6 assists as Changwon LG beat Seoul SK 85-61 in the '
           'Korean Basketball League, his seventh consecutive double-double.')

EN_PARAS = [
    'Changwon LG beat Seoul SK 85-61 at Changwon Gymnasium on 7 December in the 2026-27 Korean Basketball League, with Assem Marei finishing with 14 points, 14 rebounds and 6 assists.',
    'According to Sports Chosun, it was Marei\u2019s seventh consecutive double-double. Yonhap reported that LG dominated the boards 41-25 and that the win lifted them to 9-10 and sole fifth place, two days after a heavy 58-73 defeat to Daegu KOGAS.',
    'Archie Goodwin scored 21 points, Yang Jun-seok had 11 points, 4 rebounds and 6 assists on his birthday, and Yoo Gi-sang returned from injury with 11 points including three three-pointers, according to Sports Chosun and Yonhap. LG made 12 three-pointers at 41 percent, per Basket Korea. Jameel Warney led SK with 19 points, 9 rebounds and 7 assists.',
    'For the season, Marei is averaging 16.3 points, 14.1 rebounds, 5.8 assists and 53.6 percent shooting from the field in 18 games, ranking first in the league in rebounds and fifth in assists, according to Scorebase.',
    'LG\u2019s next game is against Mobis Phoebus on 12 December, according to Basketora.',
]

EN_SOURCES = [
    ('Yonhap: LG 85-61 Seoul SK report', 'https://www.yna.co.kr/view/AKR20261207164000007'),
    ('Sports Chosun: seventh straight double-double', 'https://www.chosun.com/english/sports-en/2026/12/07/XHQNBRDC25FULCFHEGDXQ5PKRQ/'),
    ('Basket Korea: match report', 'https://www.basketkorea.com/news/newsview.php?ncode=1065624279112135'),
    ('Scorebase: Marei 2026-27 averages', 'https://www.scorebase.kr/players/291432?league=KBL'),
    ('Basketora: LG upcoming schedule', 'https://basketora.app/team/lg-sakers'),
]

E = lambda s: html.escape(str(s), quote=False)


def ar_body():
    h = ['<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">إعداد: الحسين محمود محمد</p>',
         '<p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">للتواصل: '
         '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">'
         'egyptbasketballhub@gmail.com</a></p>']
    h += ['<p>%s</p>' % E(p) for p in AR_PARAS]
    h.append('<p class="src">المصادر:<br>' + '<br>'.join(
        '<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (E(u, ), E(t)) for t, u in SOURCES) + '</p>')
    h.append('<p class="src">صفحة اللاعب: <a href="legend-assem-marei.html">عاصم مرعي</a></p>')
    return ''.join(h)


def en_body():
    h = ['<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;width:100%;font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">%s</h1>' % html.escape(EN_TITLE, quote=False),
         '<p style="display:block;float:none;clear:both;width:100%;margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">Prepared by: Elhossien Mohamed</p>',
         '<p style="margin:0 0 10px;font-size:13px;color:#6b7280">Contact: '
         '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">'
         'egyptbasketballhub@gmail.com</a></p>']
    h += ['<p>%s</p>' % E(p) for p in EN_PARAS]
    h.append('<p class="src">Sources:<br>' + '<br>'.join(
        '<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (E(u), E(t)) for t, u in EN_SOURCES) + '</p>')
    h.append('<p class="src">Player page (Arabic): '
             '<a href="../../p/legend-assem-marei.html">Assem Marei</a></p>')
    return ''.join(h)


def build_en():
    shell = open(ROOT + '/en/p/en-news-qadema-men-senior.html', encoding='utf8').read()
    i = shell.find("<div class='post-body")
    j = shell.find("<div class='post-bottom'")
    if i < 0 or j < 0:
        raise SystemExit('EN shell markers not found')
    mid = shell[i:j]
    k = mid.find('<!--SHR-->')
    shr = mid[k:] if k >= 0 else ''
    OT, OS = 'Upcoming matches: Men', 'en-news-qadema-men-senior'

    def fix(x):
        return x.replace(OS, EN_SLUG).replace(U.quote(OT, safe=''), U.quote(EN_TITLE, safe='')).replace(OT, EN_TITLE)

    head = fix(shell[:i])
    for pat in ('name="description" content="', 'property="og:description" content="',
                'name="twitter:description" content="'):
        head = re.sub('(' + re.escape(pat) + ')[^"]*', lambda m: m.group(1) + html.escape(EN_DESC, quote=True), head)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', head)
    head = re.sub(r'<script type=.application/ld\+json.>(?:(?!</script>).)*BlogPosting.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<script type=.application/ld\+json.>(?:(?!</script>).)*NewsArticle.*?</script>', '', head, flags=re.S)
    head = head.replace('</head>',
                        '<link rel="alternate" hreflang="ar" href="%s/p/news-%s.html">'
                        '<link rel="alternate" hreflang="en" href="%s/en/p/%s.html">'
                        '<link rel="canonical" href="%s/en/p/%s.html"></head>'
                        % (SITE, SLUG, SITE, EN_SLUG, SITE, EN_SLUG), 1)
    jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                     "mainEntityOfPage": {"@type": "WebPage", "@id": "%s/en/p/%s.html" % (SITE, EN_SLUG)},
                     "headline": EN_TITLE[:110], "description": EN_DESC,
                     "datePublished": PUBLISHED + "T12:00:00+02:00",
                     "dateModified": PUBLISHED + "T12:00:00+02:00", "inLanguage": "en",
                     "image": {"@type": "ImageObject", "url": SITE + "/img/og-default-en.jpg",
                               "width": 1200, "height": 630},
                     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                     "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                    ensure_ascii=False)
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jl, 1)
    out = head + "<div class='post-body entry-content float-container'>" + en_body() + fix(shr) + shell[j:]
    path = ROOT + '/en/p/' + EN_SLUG + '.html'
    open(path, 'w', encoding='utf8').write(out)
    print('wrote', path, os.path.getsize(path), 'bytes')


def db_row():
    con = sqlite3.connect(DB)
    con.execute('CREATE TABLE IF NOT EXISTS news(slug text primary key,title_ar text,summary_ar text,'
                'body_html text,image text,image_w int,image_h int,image_alt text,published_on text,'
                'source_note text,status text default \'published\', label text, keywords text, jsonld text)')
    con.execute('INSERT OR REPLACE INTO news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,'
                'published_on,source_note,status,label,keywords) VALUES(?,?,?,?,NULL,1200,630,NULL,?,NULL,'
                '\'published\',?,?)',
                (SLUG, AR_TITLE, AR_DESC, ar_body(), PUBLISHED, 'خبر',
                 'عاصم مرعي, تشانجوون LG, سول SK, الدوري الكوري, KBL 2026-27'))
    con.commit()
    print('news row ok:', SLUG)


def sitemap():
    p = ROOT + '/sitemap-news.xml'
    s = open(p, encoding='utf8').read()
    ar = '%s/p/news-%s.html' % (SITE, SLUG)
    en = '%s/en/p/%s.html' % (SITE, EN_SLUG)
    if ar in s:
        print('sitemap already has', ar)
        return
    entry = ('<url><loc>%s</loc><lastmod>%s</lastmod>'
             '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n'
             % (ar, PUBLISHED, ar, en, ar))
    m = re.search(r'(<urlset[^>]*>\s*\n)', s)
    s = s[:m.end()] + entry + s[m.end():]
    open(p, 'w', encoding='utf8').write(s)
    print('sitemap entry added')


if __name__ == '__main__':
    db_row()
    build_en()
    sitemap()
