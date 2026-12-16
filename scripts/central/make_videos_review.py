# -*- coding: utf-8 -*-
"""Build p/videos-review.html: an unlisted review page for the new videos.

Not linked from the menu and not in any sitemap (robots: noindex,nofollow); the shell and the
chrome come from p/matches.html so the page looks like the rest of the site.
Every video plays from a <video> tag pointing at the file inside the repo's video/ folder, and
each entry carries the match page link when there is one.

Usage: make_videos_review.py ROOT
Add a video by adding one dict to VIDEOS; run it again (the page is rewritten, never appended).
"""
import html
import os
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'

# newest first
VIDEOS = [
    dict(file='wbla-2026-ahly-fba-2026-12-13.mp4',
         title='الأهلي × فريندز باسكت بول (FBA) — بطولة إفريقيا للأندية سيدات',
         line='ماتش الأهلي التاني في البطولة، الأحد ١٣ ديسمبر ٢٠٢٦ — ٢٠:٠٠ صالة الأمير عبد الله الفيصل – الجزيرة.',
         page='m-4873.html', page_label='صفحة الماتش'),
    dict(file='wbla-2026-ahly-cnss-2026-12-11.mp4',
         title='الأهلي ٩٣ – ٦٤ C.N.S.S. (سي إن إس إس) — بطولة إفريقيا للأندية سيدات',
         line='ملخص وأرقام ماتش الأهلي الأول في البطولة، الجمعة ١١ ديسمبر ٢٠٢٦.',
         page='m-4865.html', page_label='صفحة الماتش'),
    dict(file='wbla-2026-results-day2-2026-12-12.mp4',
         title='نتايج اليوم التاني — بطولة إفريقيا للأندية سيدات',
         line='نتايج مباريات السبت ١٢ ديسمبر ٢٠٢٦ في البطولة.',
         page='wbla-2026-matches.html', page_label='كل مباريات البطولة'),
]

TITLE = 'فيديوهات — مراجعة قبل النشر | Egy Basketball'
DESC = 'صفحة مراجعة داخلية لفيديوهات الموقع قبل نشرها.'


def main():
    shell = open(os.path.join(ROOT, 'p', 'matches.html'), encoding='utf-8').read()
    s = shell
    # keep the page out of search and out of every crawler
    s = s.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                  '<meta name="robots" content="noindex,nofollow,noarchive">', 1)
    s = s.replace('<title>مباريات كرة السلة اليوم في مصر | Egy Basketball</title>', '<title>%s</title>' % TITLE, 1)
    s = s.replace('content="كل مباريات كرة السلة المصرية اليوم: المواعيد والنتائج والصالات في كل البطولات."',
                  'content="%s"' % DESC, 1)
    for prop in ('og:title', 'twitter:title'):
        s = s.replace('property="%s" content="' % prop, 'property="%s" content="' % prop)
    # body
    i = s.find("</h1>")
    j = s.find("<div class='post-bottom'>")
    if i < 0 or j < 0 or j < i:
        print('shell layout changed: no body markers'); return 1
    i += len('</h1>')
    cards = []
    for v in VIDEOS:
        path = os.path.join(ROOT, 'video', v['file'])
        if not os.path.exists(path):
            continue
        src = '%s/video/%s' % (SITE, v['file'])
        size = os.path.getsize(path) / 1048576.0
        link = ('<a href="%s" style="color:#E8590C;font-weight:700;text-decoration:none">%s</a>'
                % (v['page'], html.escape(v['page_label']))) if v.get('page') else ''
        cards.append(
            '<div style="border:1px solid #eadfd0;border-radius:14px;padding:10px;margin:0 0 16px;background:#fff">'
            '<video controls preload="metadata" playsinline style="width:100%%;border-radius:10px;background:#000" '
            'src="%s"></video>'
            '<div style="font-weight:800;font-size:16px;margin:8px 0 2px">%s</div>'
            '<div style="color:#555;font-size:14px;line-height:1.6">%s</div>'
            '<div style="font-size:13px;color:#777;margin-top:6px">%s · <a href="%s" style="color:#0b57d0">'
            'تحميل الملف المباشر</a> · %.1f ميجا</div></div>'
            % (src, html.escape(v['title']), html.escape(v['line']), link, src, size))
    body = ('<div class="nw" style="margin-top:10px">'
            '<div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 12px;'
            'font-size:14px;line-height:1.7;margin-bottom:14px">'
            '<b>صفحة مراجعة داخلية.</b> مش مربوطة بالمنيو ومش في الـsitemap ومعلّمة noindex — '
            'اللينك ده للمراجعة بس، وبعد الموافقة الفيديوهات تتنقل لصفحة الفيديوهات العامة.</div>'
            + ''.join(cards) +
            '<p style="font-size:13px;color:#777">عدد الفيديوهات في الصفحة: %d</p></div>' % len(cards))
    s = s[:i] + body + s[j:]
    open(os.path.join(ROOT, 'p', 'videos-review.html'), 'w', encoding='utf-8').write(s)
    print('videos-review.html: %d videos' % len(cards))
    return 0


if __name__ == '__main__':
    sys.exit(main())
