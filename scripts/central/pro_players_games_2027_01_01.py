# -*- coding: utf-8 -*-
"""نتايج وأرقام المصريين المحترفين — تحديث صفحات اللاعبين الموجودة (١ يناير ٢٠٢٧).

قرار المالك عبر Main: النتايج تتسجل في صفحة كل لاعب موجودة عندنا، **ممنوع أي صفحة جديدة**؛
اللاعب اللي ملوش صفحة يتقال اسمه بس.
كل الصفوف دي من مصادر متحقق منها (المصادر مكتوبة في كل صف).
السكربت idempotent: بيضيف الصف لو مش موجود (بمفتاح التاريخ + المباراة) وبس.
Usage: pro_players_games_2027_01_01.py [ROOT] [--apply]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
UP = 'آخر تحديث ١ يناير ٢٠٢٧'

# (slug, [(date, match, result, stats, source_html)])
DATA = {
 'assem-marei': [
   ('١ يناير ٢٠٢٧', 'تشانجوون LG × وونجو DB (الدوري الكوري)', '٨٩ مقابل ٩٣ (خسارة)', '١٨ نقطة · ١٤ متابعة',
    '<a href="https://en.yna.co.kr/" rel="noopener nofollow" target="_blank">يونهاب</a>'),
   ('٢٩ ديسمبر ٢٠٢٦', 'تشانجوون LG × أنيانج جانجانج (الدوري الكوري)', '٧٤ مقابل ٧٦ (خسارة)', '١٨ نقطة · ١٥ متابعة',
    '<a href="https://www.mydaily.co.kr/" rel="noopener nofollow" target="_blank">MyDaily</a>'),
 ],
 'omar-el-sheikh': [
   ('٢٧ ديسمبر ٢٠٢٦', 'تارتو × ريجاس جونيوري (الدوري الإستوني-اللاتفي)', '٩٩ مقابل ٦٤ (فوز)',
    '١٥ نقطة · ٦ متابعات · ٢١:٣٢ دقيقة', 'PitchLab'),
 ],
 'patrick-gardner': [
   ('٢٧ ديسمبر ٢٠٢٦', 'فوكوشيما × كوشيجايا (B.League الياباني)', 'فوز', '٢٣ نقطة · ٦ متابعات · ٢٤:٢١ دقيقة',
    'bleagueschedule'),
 ],
 'awak-kuier': [
   ('٣٠ ديسمبر ٢٠٢٦', 'جالاتاسراي × إسطنبول جنجليك سبور (الدوري التركي)', '٧٨ مقابل ٦٤ (فوز)',
    '١١ نقطة · ٥ متابعات · ٤ تمريرات · ٢ بلوك',
    '<a href="https://www.galatasaray.org/" rel="noopener nofollow" target="_blank">galatasaray.org</a>'),
 ],
 'seifeldin-hendawy': [
   ('٢٨ ديسمبر ٢٠٢٦', 'Winthrop × Morris College (NCAA)', '١٠٤ مقابل ٨٤ (فوز)',
    '١٥ نقطة · ٩ متابعات · ٤ تمريرات · ٢ بلوك · ٢ استلاب',
    '<a href="https://winthropeagles.com/" rel="noopener nofollow" target="_blank">winthropeagles.com</a>'),
 ],
 'abdullah-ahmed': [
   ('٣٠ ديسمبر ٢٠٢٦', 'UMass × أكرون (NCAA)', '٧٠ مقابل ٨١ (خسارة)',
    '٣ نقاط في ١٧ دقيقة · ٠/٣ من الميدان · ٣/٥ رميات حرة',
    '<a href="https://gozips.com/" rel="noopener nofollow" target="_blank">gozips.com</a>'),
 ],
}
LATIN = set(['assem-marei', 'omar-el-sheikh'])   # الجداول القديمة في الصفحتين دول بأرقام لاتينية
_D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

HEAD = '<tr><th>التاريخ</th><th>المباراة</th><th>النتيجة</th><th>أرقامه</th><th>المصدر</th></tr>'

# كارت «آخر ماتش» أعلى الصفحة — يتحدّث لأحدث ماتش مسجّل (لو الكارت موجود)
CARD = {
 'assem-marei': '١ يناير ٢٠٢٧ — تشانجوون LG 89 مقابل 93 وونجو DB (خسارة) · 18 نقطة و14 متابعة',
 'omar-el-sheikh': '٢٧ ديسمبر ٢٠٢٦ — تارتو 99 مقابل 64 ريجاس جونيوري (فوز) · 15 نقطة و6 متابعات في 21:32 دقيقة',
}

for slug, rows in DATA.items():
    fp = os.path.join(ROOT, 'p', 'players', slug + '.html')
    if not os.path.exists(fp):
        print('NO PAGE:', slug); continue
    s = io.open(fp, encoding='utf8').read()
    added = 0
    newrows = ''
    for d, m, r, st, src in rows:
        if slug in LATIN:
            d, r, st = d.translate(_D), r.translate(_D), st.translate(_D)
        row = '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (d, m, r, st, src)
        # لو نفس الماتش موجود (بأرقام عربية قديمة) نستبدل الصف بدل ما نكرره
        m2 = re.sub(r'<tr><td>[^<]*</td><td>%s</td>.*?</tr>' % re.escape(m), row, s, count=1, flags=re.S)
        if m2 != s:
            s = m2
            added += 1
            continue
        if '<td>%s</td><td>%s</td>' % (d, m) in s:
            continue
        newrows += row
        added += 1
    if newrows:
        if '<table class="plm">' in s:
            s = s.replace('<table class="plm">' + HEAD, '<table class="plm">' + HEAD + newrows, 1)
        else:
            blk = ('<!--PLM--><h2>مبارياته وأرقامه</h2><table class="plm">' + HEAD + newrows + '</table>')
            for anchor in ('<h2>أخباره على الموقع', '<h2>ملاحظات ومسيرة', '<h2>البيانات'):
                if anchor in s:
                    s = s.replace(anchor, blk + anchor, 1); break
            else:
                print('NO ANCHOR:', slug); continue
    if slug in CARD:
        s = re.sub(r'(<b>آخر ماتش</b><span>)[^<]*', lambda m: m.group(1) + CARD[slug], s, count=1)
    s2 = re.sub(r'آخر تحديث:? \d+ [^،<—]{1,14}20\d\d', UP, s)
    if s2 != s:
        s = s2
    print('%-20s rows added %d' % (slug, added))
    if APPLY:
        io.open(fp, 'w', encoding='utf8').write(s)
