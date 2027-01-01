# -*- coding: utf-8 -*-
"""نيو جيزة بطل شابات ٢٠ منطقة الجيزة ٢٠٢٦/٢٠٢٧ — قرار المالك عبر Main (١ يناير ٢٠٢٧).

١) بلوك البطل على صفحة المرحلة p/st-326.html وصفحة الفريق p/t-gz-new-giza-u20-girls.html
   (اسم الفريق بالبرتقالي، فوق الجدول)، وسجل البطل في tournament_champion.
٢) خبر قصير ببايلاين «إعداد: الحسين محمود محمد» على قالب خبر موجود (مفيش تصميم جديد).
مفيش صفحات ماتشات جديدة. idempotent.
Usage: giza_u20g_champion_2027_01_01.py [ROOT] [--apply]
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TID, CHAMP = 50, 'نيو جيزة'
LABEL = 'بطل منطقة الجيزة شابات تحت ٢٠ سنة ٢٠٢٦/٢٠٢٧'
START, END = '<!--CHAMP:start-->', '<!--CHAMP:end-->'
BLOCK = (START + '<div style="background:#FFF4E8;border:2px solid #E8590C;border-radius:14px;padding:14px 16px;'
         'margin:12px 0;font-size:18px;line-height:1.9">🏆 <b>%s:</b> <b style="color:#E8590C">%s</b></div>' % (LABEL, CHAMP) + END)

c = sqlite3.connect(DB)
if APPLY:
    c.execute('insert or replace into tournament_champion(tournament_id,champion) values(?,?)', (TID, CHAMP))
    c.commit()

# 1) بلوك البطل على صفحة المرحلة وصفحة الفريق
for page in ('p/st-326.html', 'p/t-gz-new-giza-u20-girls.html'):
    fp = os.path.join(ROOT, page)
    if not os.path.exists(fp):
        print('missing', page); continue
    s = io.open(fp, encoding='utf8').read()
    if START in s and END in s:
        i, j = s.index(START), s.index(END) + len(END)
        s2 = s[:i] + BLOCK + s[j:]
    else:
        # فوق الجدول: بعد العنوان الرئيسي مباشرةً (أو بعد مقدمة المرحلة لو موجودة)
        m = re.search(r"</h1>", s, re.S)
        s2 = s[:m.end()] + BLOCK + s[m.end():] if m else s
    print(page, 'champion block', 'updated' if s2 != s else 'already')
    if APPLY and s2 != s:
        io.open(fp, 'w', encoding='utf8').write(s2)

# 1ب) الترتيب النهائي الرسمي (قرار المالك ١ يناير): نيو جيزة · صيد الدقي · ٦ أكتوبر · الزمالك
FINAL = ['نيو جيزة', 'صيد الدقي', '٦ أكتوبر', 'الزمالك']
FS, FE = '<!--CHAMPSTAND:start-->', '<!--CHAMPSTAND:end-->'
rows = ''.join('<tr><td style="text-align:center;font-weight:700">%d</td><td%s>%s%s</td></tr>'
               % (i + 1, ' style="color:#E8590C;font-weight:900"' if i == 0 else '', t,
                  ' 🏆' if i == 0 else '') for i, t in enumerate(FINAL))
STAND = (FS + '<h2>الترتيب النهائي</h2><table style="width:100%;border-collapse:collapse;margin:8px 0">'
         '<tr><th style="background:#1B2A41;color:#fff;padding:6px 8px">#</th>'
         '<th style="background:#1B2A41;color:#fff;padding:6px 8px;text-align:right">الفريق</th></tr>'
         + rows.replace('<tr>', '<tr style="border-bottom:1px solid #f2d9bf">') + '</table>' + FE)
fp = os.path.join(ROOT, 'p/st-326.html')
if os.path.exists(fp):
    s326 = io.open(fp, encoding='utf8').read()
    if FS in s326 and FE in s326:
        i, j = s326.index(FS), s326.index(FE) + len(FE)
        s326b = s326[:i] + STAND + s326[j:]
    else:
        k = s326.find(END) + len(END) if END in s326 else s326.find('</h1>') + 5
        s326b = s326[:k] + STAND + s326[k:]
    print('p/st-326.html final standings', 'updated' if s326b != s326 else 'already')
    if APPLY and s326b != s326:
        io.open(fp, 'w', encoding='utf8').write(s326b)

# 2) الخبر
SLUG = 'news-new-giza-u20g-giza-champion-2027-01-01'
OUT = 'p/%s.html' % SLUG
SHELL = 'p/news-zamalek-super-cup-champion-2026-12-14.html'
TITLE = 'نيو جيزة بطل منطقة الجيزة لشابات تحت ٢٠ سنة ٢٠٢٦/٢٠٢٧'
DESC = 'نيو جيزة يتوّج بلقب منطقة الجيزة لشابات تحت ٢٠ سنة موسم ٢٠٢٦/٢٠٢٧ بعد الفوز على صيد الدقي ٧٣–٦٨ في آخر مباريات الدورة يوم ١ يناير ٢٠٢٧.'
CANON = 'https://egybasketball.com/p/%s.html' % SLUG
BODY = ('<p class="dt">الجمعة 1 يناير 2027</p>'
        '<p style="font-size:18px;font-weight:900;color:#1B2A41;margin:10px 0 4px">نيو جيزة يحسم لقب شابات تحت ٢٠</p>'
        '<p>توّج نيو جيزة بطلًا لمنطقة الجيزة لشابات تحت ٢٠ سنة موسم 2026/2027، بعد فوزه على صيد الدقي 73–68 في آخر مباريات الدورة، يوم الجمعة 1 يناير 2027.</p>'
        '<p><a href="st-326.html">مرحلة الدور النهائي — شابات تحت 20 سنة، منطقة الجيزة</a></p>')
fp = os.path.join(ROOT, SHELL)
s = io.open(fp, encoding='utf8').read()
i = s.index('<div class="nw">'); j = s.index('<div class="nsh1">', i)
s = s[:i] + '<div class="nw">' + BODY + '</div>' + s[j:]
s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | Egy Basketball</title>' % TITLE, s, count=1, flags=re.S)
s = re.sub(r'<h1([^>]*)>.*?</h1>', lambda m: '<h1%s>%s</h1>' % (m.group(1), TITLE), s, count=1, flags=re.S)
for rx in (r'(<meta (?:data-seo="1" )?name="description" content=")[^"]*(")',
           r'(<meta property="og:description" content=")[^"]*(")',
           r'(<meta name="twitter:description" content=")[^"]*(")'):
    s = re.sub(rx, lambda m: m.group(1) + DESC + m.group(2), s, count=1)
for rx in (r'(<meta property="og:title" content=")[^"]*(")', r'(<meta name="twitter:title" content=")[^"]*(")'):
    s = re.sub(rx, lambda m: m.group(1) + TITLE + m.group(2), s, count=1)
s = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', lambda m: m.group(1) + CANON + m.group(2), s, count=1)
s = re.sub(r'(<meta[^>]*property="og:url"[^>]*content=")[^"]*(")', lambda m: m.group(1) + CANON + m.group(2), s, count=1)
s = s.replace('news-zamalek-super-cup-champion-2026-12-14.html', SLUG + '.html')
OLD_T = 'الزمالك يكتسح الأهلي 100–77 ويتوّج بطلاً للسوبر المصري 🏆🤍'
s = s.replace(OLD_T, TITLE)   # breadcrumb + JSON-LD
for rx in (r'(<meta property="og:image" content=")[^"]*(")', r'(<meta name="twitter:image" content=")[^"]*(")'):
    s = re.sub(rx, lambda m: m.group(1) + 'https://egybasketball.com/img/logo-b-512.png' + m.group(2), s, count=1)
# نص المشاركة في أزرار الشير لازم يبقى الخبر الجديد مش القديم
import urllib.parse as _u
_share = _u.quote(TITLE + ' — ' + CANON)
s = re.sub(r'(wa\.me/\?text=)[^"&]+', lambda m: m.group(1) + _share, s)
print('news page', OUT, 'built')
if APPLY:
    io.open(os.path.join(ROOT, OUT), 'w', encoding='utf8').write(s)
    cols = [r[1] for r in c.execute('PRAGMA table_info(news)')]
    row = dict(slug=SLUG, title_ar=TITLE, summary_ar=DESC, body_html=BODY, published_on='2027-01-01',
               status='published', label='منطقة الجيزة شابات تحت 20 سنة', image='', keywords='نيو جيزة, شابات تحت 20, منطقة الجيزة',
               jsonld='')
    use = {k: v for k, v in row.items() if k in cols}
    q = 'insert or replace into news(%s) values(%s)' % (','.join(use), ','.join('?' * len(use)))
    c.execute(q, list(use.values()))
    c.commit()
    print('news row upserted')
c.close()
