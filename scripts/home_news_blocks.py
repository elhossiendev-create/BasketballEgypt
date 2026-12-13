# -*- coding: utf-8 -*-
"""Homepage news blocks that pull the newest news files automatically.

Replaces the fixed WBLA list in scripts/wbla_home_block.py and adds a Super Cup
news list under the Super Cup match card. Order comes from each page's own
datePublished (JSON-LD), newest first, so the blocks never go stale.

Run: python3 scripts/home_news_blocks.py [ROOT]
"""
import os, re, sys, json, glob, html

R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
             'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def page_date(path):
    """datePublished from the page's NewsArticle JSON-LD, else the <p class="dt"> line."""
    s = open(path, encoding='utf-8').read()
    for block in re.findall(r"<script type=['\"]application/ld\+json['\"]>(.*?)</script>", s, re.S):
        try:
            d = json.loads(block)
        except Exception:
            continue
        for obj in (d if isinstance(d, list) else [d]):
            if isinstance(obj, dict) and obj.get('datePublished'):
                return obj['datePublished'][:10], s
    m = re.search(r'class="dt"[^>]*>([^<]+)<', s)
    return ('', s)


def title_of(s):
    t = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    return re.sub(r'\s+', ' ', t).split(' | ')[0].strip()


def collect(pattern, root, skip_words=()):
    out = []
    for p in glob.glob(os.path.join(R, pattern)):
        base = os.path.basename(p).lower()
        if any(w in base for w in skip_words):
            continue
        date, s = page_date(p)
        if not date:
            continue
        rel = os.path.relpath(p, R).replace(os.sep, '/')
        out.append((date, rel, title_of(s)))
    out.sort(key=lambda x: x[0], reverse=True)
    return out


def card(href, date_label, head):
    return ('<a href="%s" style="background:#FFF4E8;border-radius:12px;padding:10px 12px;color:#1B2A41;'
            'text-decoration:none;display:block">'
            '<small style="display:block;color:#E8590C;font-weight:800;font-size:12px">%s</small>'
            '<span style="display:block;margin-top:4px;font-weight:700;font-size:15px;line-height:1.5">%s</span></a>'
            % (href, date_label, html.escape(head, quote=False)))


def btn(href, text):
    return ('<a href="%s" style="background:#E8590C;color:#FFF4E8;border-radius:999px;padding:8px 16px;'
            'font-weight:800;font-size:14px;text-decoration:none;display:inline-block">%s</a>' % (href, text))


def section(marker, items, d, h2, sub, cta_text, cta_href, more_text=None, more_href=None, ar=True):
    cards = ''.join(card(h, dt, t) for _, h, t, dt in items)
    more = btn(more_href, more_text) if more_href else ''
    return ('<!--%s--><section class="wnb" dir="%s" style="margin:0 0 16px;background:#1B2A41;border-radius:16px;'
            'padding:16px 18px;color:#FFF4E8;text-align:%s">'
            '<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap">'
            '<h2 style="margin:0;font-size:21px;color:#FFF4E8;font-weight:800">%s</h2>'
            '<a href="%s" style="color:#E8590C;font-weight:800;text-decoration:none;font-size:15px">%s</a></div>'
            '<p style="margin:6px 0 12px;font-size:14px;opacity:.92">%s</p>'
            '<div style="display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">%s</div>'
            '<div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">%s%s</div></section><!--/%s-->'
            % (marker, d, 'right' if d == 'rtl' else 'left', h2, cta_href, cta_text, sub, cards,
               btn(cta_href, cta_text), more, marker))


def ar_label(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), AR_MONTHS[int(m) - 1], y)


def en_label(iso):
    import datetime
    dt = datetime.date.fromisoformat(iso)
    return dt.strftime('%-d %B %Y')


def replace_marked(s, marker, block):
    pat = re.compile(r'<!--%s-->.*?<!--/%s-->' % (marker, marker), re.S)
    if pat.search(s):
        return pat.sub(lambda m: block, s, count=1), 'replaced'
    return s, 'missing'


# ---------- Arabic homepage ----------
ar_wbla = [(d, h, t, ar_label(d)) for d, h, t in collect('p/news-*.html', R, skip_words=()) if 'wbla' in h]
ar_super = [(d, h, t, ar_label(d)) for d, h, t in collect('p/news-*.html', R) if 'super-cup' in h or 'supercup' in h]
ar_wbla, ar_super = ar_wbla[:4], ar_super[:4]

p = os.path.join(R, 'index.html')
s = open(p, encoding='utf-8').read()
wb = section('WBLA-NEWS', ar_wbla, 'rtl', 'بطولة إفريقيا للأندية سيدات 2026 (WBLA)',
             '١١ إلى ٢٠ ديسمبر في صالة الأمير عبد الله الفيصل — آخر أخبار البطولة',
             'صفحة البطولة ←', 'p/wbla-2026.html', 'مباريات البطولة', 'p/wbla-2026-matches.html')
sc = section('SUPERCUP-NEWS', ar_super, 'rtl', 'كأس السوبر المصري (رجال) — آخر أخبار السوبر',
             'الأهلي × الزمالك، الاثنين ١٤ ديسمبر ٢٠٢٦، ٨:٠٠ م — الصالة الرئيسية بمجمع صالات د. حسن مصطفى',
             'المباريات القادمة ←', 'p/matches.html', None, None)
s, a1 = replace_marked(s, 'WBLA-NEWS', wb)
if '<!--SUPERCUP-NEWS-->' not in s:
    # insert right after the Super Cup match card block
    i = s.find('<div class="sprow">')
    depth, j = 0, i
    while True:
        o = s.find('<div', j + 1); c = s.find('</div>', j + 1)
        if 0 < o < c:
            depth += 1; j = o + 4
        else:
            if depth == 0:
                j = c + 6; break
            depth -= 1; j = c + 6
    s = s[:j] + sc + s[j:]
    a2 = 'inserted'
else:
    s, a2 = replace_marked(s, 'SUPERCUP-NEWS', sc)
open(p, 'w', encoding='utf-8').write(s)
print('index.html WBLA', a1, len(ar_wbla), 'items | SUPERCUP', a2, len(ar_super), 'items')

# ---------- English homepage ----------
en_wbla = [(d, h, t, en_label(d)) for d, h, t in collect('en/p/en-news-*.html', R) if 'wbla' in h][:4]
en_super = [(d, h, t, en_label(d)) for d, h, t in collect('en/p/en-news-*.html', R) if 'super-cup' in h][:4]
q = os.path.join(R, 'en/index.html')
e = open(q, encoding='utf-8').read()
ewb = section('WBLA-NEWS', en_wbla, 'ltr', "FIBA Women's Basketball League Africa 2026 (WBLA)",
              '11 to 20 December at Al Ahly Hall, Gezira — the latest WBLA news',
              'Tournament page →', 'p/en-wbla-2026.html', 'WBLA 2026 matches',
              'p/en-wbla-2026-ahly-women-basketball-schedule.html')
e, b1 = replace_marked(e, 'WBLA-NEWS', ewb)
open(q, 'w', encoding='utf-8').write(e)
print('en/index.html WBLA', b1, len(en_wbla), 'items | EN super news found:', len(en_super))
for d, h, t in (ar_wbla + ar_super):
    print(' ', d, h, '|', t[:70])
