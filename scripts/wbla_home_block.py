# -*- coding: utf-8 -*-
"""Homepage WBLA 2026 news block (owner request 2026-12-10, via main).

Inserts one clear block at the top of the homepage content (Arabic index.html and
English en/index.html) listing the latest WBLA 2026 news, linked to the tournament
page. Idempotent: the block lives between <!--WBLA-NEWS--> and <!--/WBLA-NEWS-->.
Run: python3 scripts/wbla_home_block.py [ROOT]
"""
import os, re, sys

R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'

AR = [('p/news-wbla-2026-draw-groups.html', 'p/news-wbla-2026-draw-groups.html', '8 ديسمبر 2026'),
      ('p/news-wbla-2026-draw-2026-12-09.html', 'p/news-wbla-2026-draw-2026-12-09.html', '8 ديسمبر 2026'),
      ('p/news-wbla-2026-ahly-women-signings.html', 'p/news-wbla-2026-ahly-women-signings.html', '5 ديسمبر 2026'),
      ('p/news-wbla-2026-cairo-ahly-host.html', 'p/news-wbla-2026-cairo-ahly-host.html', '4 ديسمبر 2026')]
EN = [('p/en-news-wbla-2026-draw-2026-12-09.html', 'en/p/en-news-wbla-2026-draw-2026-12-09.html', '8 December 2026'),
      ('p/en-news-wbla-2026-ahly-women-signings.html', 'en/p/en-news-wbla-2026-ahly-women-signings.html', '5 December 2026'),
      ('p/en-news-wbla-2026-cairo-ahly-host.html', 'en/p/en-news-wbla-2026-cairo-ahly-host.html', '4 December 2026')]


def title(path):
    s = open(os.path.join(R, path), encoding='utf-8').read()
    t = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    return re.sub(r'\s+', ' ', t).split(' | ')[0].strip()


def card(href, date, head):
    return ('<a href="%s" style="background:#FFF4E8;border-radius:12px;padding:10px 12px;color:#1B2A41;'
            'text-decoration:none;display:block">'
            '<small style="display:block;color:#E8590C;font-weight:800;font-size:12px">%s</small>'
            '<span style="display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;'
            'margin-top:4px;font-weight:700;font-size:15px;line-height:1.5">%s</span></a>'
            % (href, date, head))


def btn(href, text):
    return ('<a href="%s" style="background:#E8590C;color:#FFF4E8;border-radius:999px;padding:8px 16px;'
            'font-weight:800;font-size:14px;text-decoration:none;display:inline-block">%s</a>' % (href, text))


def build(items, d, h2, sub, cta, more, tour):
    cards = ''.join(card(href, dt, title(f)) for href, f, dt in items)
    return ('<!--WBLA-NEWS--><section class="wnb" dir="%s" style="margin:0 0 16px;background:#1B2A41;border-radius:16px;'
            'padding:16px 18px;color:#FFF4E8;text-align:%s">'
            '<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap">'
            '<h2 style="margin:0;font-size:21px;color:#FFF4E8;font-weight:800">%s</h2>'
            '<a href="%s" style="color:#E8590C;font-weight:800;text-decoration:none;font-size:15px">%s</a></div>'
            '<p style="margin:6px 0 12px;font-size:14px;opacity:.92">%s</p>'
            '<div style="display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">%s</div>'
            '<div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">%s%s</div></section><!--/WBLA-NEWS-->'
            % (d, 'right' if d == 'rtl' else 'left', h2, tour, cta, sub, cards, btn(tour, cta),
               btn(more, 'مباريات البطولة' if d == 'rtl' else 'WBLA 2026 matches')))


BLOCKS = {
    'index.html': build(AR, 'rtl', 'بطولة إفريقيا للأندية سيدات 2026 (WBLA)',
                        'تبدأ غدًا ١١ ديسمبر في صالة الأهلي بالجزيرة — آخر أخبار البطولة',
                        'صفحة البطولة ←', 'p/wbla-2026-matches.html', 'p/wbla-2026.html'),
    'en/index.html': build(EN, 'ltr', 'FIBA Women\'s Basketball League Africa 2026 (WBLA)',
                           'Starts tomorrow, 11 December, at Al Ahly Hall, Gezira — the latest WBLA news',
                           'Tournament page →', 'p/en-wbla-2026-ahly-women-basketball-schedule.html',
                           'p/en-wbla-2026.html'),
}

for f, block in BLOCKS.items():
    p = os.path.join(R, f)
    s = open(p, encoding='utf-8').read()
    if '<!--WBLA-NEWS-->' in s:
        s = re.sub(r'<!--WBLA-NEWS-->.*?<!--/WBLA-NEWS-->', block, s, count=1, flags=re.S)
        act = 'replaced'
    else:
        assert s.count('<!--HROW-->') == 1, (f, s.count('<!--HROW-->'))
        s = s.replace('<!--HROW-->', block + '<!--HROW-->', 1)
        act = 'inserted'
    open(p, 'w', encoding='utf-8').write(s)
    print(f, act, 'len', len(s))
