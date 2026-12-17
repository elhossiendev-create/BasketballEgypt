# -*- coding: utf-8 -*-
"""Cross-link the Alexandria first-division-women page to the national الدرجة الأولى سيدات hub.

mk_standings_pages.py rebuilds p/s-alexandria-first-women.html; this re-adds one marked line
after the H1 so a reader can reach the national competition page (six groups) and the way back.
Idempotent, touches only that one page. Usage: alex_first_women_link.py ROOT
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = os.path.join(ROOT, 'p', 's-alexandria-first-women.html')
MARK_A, MARK_B = '<!--ALEXFDWLINK-->', '<!--/ALEXFDWLINK-->'
LINE = ('%s<p style="margin:8px 0;font-size:15px;line-height:1.9">دي بطولة <b>الإسكندرية</b> للدرجة الأولى سيدات. '
        'للدوري الوطني للدرجة الأولى سيدات (٦ مجموعات و٣٥ فريق): '
        '<a href="c-first-women.html" style="color:#E8590C;font-weight:700">الترتيب والنتائج وجدول المباريات ←</a></p>%s'
        % (MARK_A, MARK_B))

if not os.path.exists(PAGE):
    sys.exit('missing %s' % PAGE)
s = io.open(PAGE, encoding='utf-8').read()
s = re.sub(re.escape(MARK_A) + r'.*?' + re.escape(MARK_B) + r'\s*', '', s, flags=re.S)
m = re.search(r'</h1>', s)
if not m:
    sys.exit('no H1 in %s' % PAGE)
s = s[:m.end()] + '\n' + LINE + s[m.end():]
io.open(PAGE, 'w', encoding='utf-8').write(s)
print('alex_first_women_link: linked to c-first-women.html')
