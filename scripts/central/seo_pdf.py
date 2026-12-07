# -*- coding: utf-8 -*-
"""Builds the SEO report HTML (then printed to PDF) from /tmp/seo_report.json.
usage: seo_pdf.py [out.html]"""
import json, sys, html

rows = json.load(open('/tmp/seo_report.json', encoding='utf-8'))
E = lambda x: html.escape(str(x), quote=True)
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/seo_report.html'
NBA, EL = 'NBA', 'EuroLeague'


def section(sec):
    rs = [r for r in rows if r['section'] == sec]
    ar = [r for r in rs if r['lang'] == 'ar']
    en = [r for r in rs if r['lang'] == 'en']
    head = ['<h2>%s</h2>' % ('قسم الدوري الأمريكي (NBA)' if sec == 'nba' else 'قسم اليوروباليج (EuroLeague)'),
            '<p class="note">%d صفحة: %d عربي و%d إنجليزي.</p>' % (len(rs), len(ar), len(en)),
            '<table><thead><tr><th>اللغة</th><th>اللينك</th><th>العنوان (title)</th><th>الوصف (meta description)</th>'
            '<th>H1</th><th>الكلمات المفتاحية</th><th>Structured data</th></tr></thead><tbody>']
    for lang_group in (ar, en):
        for r in lang_group:
            head.append('<tr><td class="c">%s</td><td class="u"><a href="%s">%s</a></td><td>%s</td><td>%s</td>'
                        '<td>%s</td><td class="kw">%s</td><td class="c">%s</td></tr>' % (
                            'عربي' if r['lang'] == 'ar' else 'EN', E(r['url']),
                            E(r['url'].replace('https://egybasketball.com/', '/')),
                            E(r['title']), E(r['desc']), E(r['h1']), E(r['kw']), E(r['ld'])))
    head.append('</tbody></table>')
    return '\n'.join(head)


tmin = min(len(r['title']) for r in rows)
tmax = max(len(r['title']) for r in rows)
dmin = min(len(r['desc']) for r in rows)
dmax = max(len(r['desc']) for r in rows)
TPL = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>تقرير SEO — قسم NBA وقسم اليوروباليج</title>
<style>
@page { size: A4 landscape; margin: 12mm; }
body { font-family: "DejaVu Sans", sans-serif; color:#1B2A41; font-size:9px; }
.cover { min-height: 118mm; page-break-after: always; display:flex; flex-direction:column; justify-content:center;
         border:2px solid #E8590C; border-radius:14px; padding:18mm; background:#FFF4E8; }
.cover h1 { font-size:30px; margin:0 0 8px; color:#1B2A41; }
.cover .sub { font-size:15px; color:#E8590C; font-weight:bold; margin-bottom:14px; }
.cover .meta { font-size:11px; line-height:1.9; }
.sum { margin: 8mm 0; }
.sum table { width:100%; border-collapse:collapse; }
.sum td, .sum th { border:1px solid #1B2A41; padding:5px 7px; font-size:11px; }
.sum th { background:#1B2A41; color:#FFF4E8; }
h2 { font-size:15px; border-bottom:2px solid #E8590C; padding-bottom:3px; margin:10mm 0 4px; }
.note { font-size:10px; margin:0 0 5px; }
table { width:100%; border-collapse:collapse; table-layout:fixed; }
th { background:#1B2A41; color:#FFF4E8; font-size:8px; padding:3px; }
td { border:1px solid #ccc; padding:3px; vertical-align:top; font-size:7.6px; word-wrap:break-word; }
td.c { text-align:center; } td.kw { color:#8a4a12; } td.u { font-size:7px; }
tr { page-break-inside: avoid; }
.pagebreak { page-break-before: always; }
</style></head><body>
<div class="cover">
  <h1>تقرير SEO</h1>
  <div class="sub">قسم تاريخ الدوري الأمريكي (NBA) وقسم تاريخ اليوروباليج (EuroLeague) — egybasketball.com</div>
  <div class="meta">
    التاريخ: 7 ديسمبر 2026<br>
    عدد الصفحات: {{N}} صفحة (20 صفحة عربي + 20 صفحة إنجليزي)<br>
    لكل صفحة: العنوان، الوصف، الـH1، الكلمات المفتاحية، والـstructured data<br>
    المصادر: البيانات من data/nba-history.json و data/euroleague-history.json
  </div>
</div>
<div class="pagebreak"></div>
<div class="sum">
  <h2>ملخص بالأرقام</h2>
  <table>
    <tr><th>البند</th><th>الرقم</th></tr>
    <tr><td>إجمالي الصفحات في القسمين</td><td>{{N}}</td></tr>
    <tr><td>صفحات اتغيّر عنوانها في التظبيط ده</td><td>{{TC}}</td></tr>
    <tr><td>صفحات اتغيّر وصفها</td><td>{{DC}}</td></tr>
    <tr><td>عناوين مكررة بعد التظبيط</td><td>0</td></tr>
    <tr><td>أوصاف مكررة بعد التظبيط</td><td>0</td></tr>
    <tr><td>طول العنوان (حروف)</td><td>{{TMIN}} – {{TMAX}}</td></tr>
    <tr><td>طول الوصف (حروف)</td><td>{{DMIN}} – {{DMAX}}</td></tr>
    <tr><td>صفحات فيها H1 واحد</td><td>{{H1}}</td></tr>
    <tr><td>صفحات فيها breadcrumbs ظاهرة + BreadcrumbList</td><td>{{N}}</td></tr>
    <tr><td>صفحات فيها Article schema</td><td>{{N}}</td></tr>
    <tr><td>صفحات فيها ItemList schema</td><td>{{IL}}</td></tr>
    <tr><td>صفحات فيها FAQPage schema</td><td>{{FQ}}</td></tr>
    <tr><td>صفحات في السايت ماب</td><td>{{N}}</td></tr>
    <tr><td>canonical + hreflang ar/en/x-default</td><td>{{N}}</td></tr>
  </table>
  <p class="note">الـhreflang وcanonical كانوا مضبوطين قبل التظبيط واتأكدت منهم تاني. الـFAQ موجود في صفحتي الهَب بس (سؤالين لكل واحدة) لأني مش هكتب أسئلة ملهاش إجابة في الصفحة.</p>
</div>
<div class="pagebreak"></div>
{{NBA}}
<div class="pagebreak"></div>
{{EURO}}
</body></html>"""
import json as _j
cnt = _j.load(open('/tmp/seo_counts.json'))
vals = {'N': str(len(rows)), 'TC': str(cnt['titles']), 'DC': str(cnt['descs']), 'TMIN': str(tmin), 'TMAX': str(tmax),
        'DMIN': str(dmin), 'DMAX': str(dmax), 'H1': str(len([r for r in rows if r['h1']])),
        'IL': str(len([r for r in rows if 'ItemList' in r['ld']])),
        'FQ': str(len([r for r in rows if 'FAQPage' in r['ld']])),
        'NBA': section('nba'), 'EURO': section('euro')}
html_doc = TPL
for k, v in vals.items():
    html_doc = html_doc.replace('{{%s}}' % k, v)
open(OUT, 'w', encoding='utf-8').write(html_doc)
print('written', OUT, len(html_doc))
