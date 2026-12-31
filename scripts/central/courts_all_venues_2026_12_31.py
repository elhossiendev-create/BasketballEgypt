# -*- coding: utf-8 -*-
"""صفحة الملاعب (p/courts.html): كل صالات الموقع من الداتابيز — الاسم والمحافظة/المنطقة واللينك بس.

طلب المالك (٣١ ديسمبر ٢٠٢٦، عن طريق Main): «كل الملاعب على courts.html … من غير الماتشات — أسماء
الصالات والمنطقة/المحافظة واللينك بس، مفيش عدد ماتشات ولا قايمة ماتشات»، والتصميم الداكن.

The venue list comes from venues joined to their place page through venue_alias; a venue without a
place page is still listed, just without a link. Grouped by governorate (venue_places.gov, falling
back to the region). Idempotent: the block is rewritten between its markers.

Usage: courts_all_venues_2026_12_31.py ROOT [--apply]
"""
import html, io, os, re, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
E = html.escape
ORDER = ['القاهرة', 'الجيزة', 'الإسكندرية', 'القليوبية', 'الدقهلية ودمياط', 'الشرقية', 'الغربية',
         'البحيرة', 'كفر الشيخ', 'بورسعيد', 'السويس والإسماعيلية', 'أسيوط', 'قنا والأقصر والبحر الأحمر']
START, END = '<!--CT:start-->', '<!--CT:end-->'

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
rows = list(c.execute("""
  select v.id vid, v.name_ar vname, r.name_ar rn, a.place_id pid, p.name_ar pname, p.gov, p.area
  from venues v
  left join regions r on r.id = v.region_id
  left join venue_alias a on a.venue_id = v.id and a.place_id is not null
  left join venue_places p on p.id = a.place_id
  order by v.id"""))

seen = set(); seen_name = set(); items = []
for r in rows:
    if r['pid'] is not None:
        if r['pid'] in seen:
            continue
        seen.add(r['pid'])
    if re.search(r'يُ?علن\s*لاحق', (r['pname'] or r['vname']) or ''):
        continue   # «يُعلن لاحقاً» مش صالة — خانة ملعب متأكدش (المالك ٣١ ديسمبر ٢٠٢٦)
    gov = (r['gov'] or r['rn'] or 'صالات أخرى').strip()
    if gov in ('أولمبياد الجامعات المصرية', 'الدوريات الوطنية (كبار)', 'مصر', 'إفريقيا'):
        gov = 'صالات أخرى'   # مش محافظة: بنعرضها في مجموعة عامة بدل ما نخترع محافظة
    name = (r['pname'] or r['vname']).strip()
    key = (gov, re.sub(r'\s+', ' ', name))
    if key in seen_name:
        continue          # نفس الاسم في نفس المحافظة: صف واحد بس في الدليل
    seen_name.add(key)
    items.append({'gov': gov, 'name': name, 'area': (r['area'] or '').strip(),
                  'link': ('v-%d.html' % r['pid']) if r['pid'] else None})

groups = {}
for it in items:
    groups.setdefault(it['gov'], []).append(it)
govs = [g for g in ORDER if g in groups] + sorted(g for g in groups if g not in ORDER)
for g in groups:
    groups[g].sort(key=lambda x: ((x['area'] or '~'), x['name']))

def anchor(g):
    return 'g%d' % abs(hash(g)) % 100000 if False else 'gov-' + str(abs(sum(ord(ch) for ch in g)))

parts = [START, '<div dir="rtl" style="text-align:right">']
parts.append('<div style="background:#0F1A2B;border-radius:18px;padding:22px 18px 18px;color:#FFF4E8;margin:0 0 18px">'
             '<h2 style="color:#FFF4E8;margin:0 0 10px;font-size:26px;line-height:1.4">ملاعب وصالات كرة السلة في مصر</h2>'
             '<p style="margin:0 0 14px;font-size:16px;line-height:1.9;color:#E8DFD2">كل صالات الموقع على خريطة واحدة: '
             'اسم الصالة، المحافظة والمنطقة، ولينك صفحة كل صالة.</p>'
             '<div style="display:flex;flex-wrap:wrap;gap:8px">')
for g in govs:
    parts.append('<a href="#%s" style="background:#1B2A41;border:1px solid #2C3E5C;color:#FFF4E8;text-decoration:none;'
                 'border-radius:999px;padding:6px 14px;font-size:14px;font-weight:700">%s</a>' % (anchor(g), E(g)))
parts.append('</div></div>')
for g in govs:
    parts.append('<h2 id="%s" style="background:#1B2A41;color:#FFF4E8;border-radius:12px;padding:10px 14px;'
                 'font-size:20px;margin:18px 0 12px">%s</h2>' % (anchor(g), E(g)))
    parts.append('<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px">')
    for it in groups[g]:
        inner = ('<b style="display:block;font-size:15px;font-weight:700;line-height:1.6">%s</b>' % E(it['name'])
                 + (('<small style="display:block;color:#F0B27A;font-size:13px;margin-top:2px">%s</small>' % E(it['area']))
                    if it['area'] else ''))
        box = ('background:#1B2A41;border:1px solid #2C3E5C;border-radius:12px;padding:10px 12px;color:#FFF4E8;'
               'text-decoration:none;display:block')
        if it['link']:
            parts.append('<a href="%s" style="%s">%s</a>' % (it['link'], box, inner))
        else:
            parts.append('<div style="%s">%s</div>' % (box, inner))
    parts.append('</div>')
parts.append('<p style="margin:22px 0 0;font-size:15px"><a href="match-venues.html" style="color:#E8590C;font-weight:700">'
             'دليل الملاعب والأكاديميات</a> · <a href="register.html" style="color:#E8590C;font-weight:700">ضيف ملعبك</a></p>')
parts.append('</div>')
parts.append(END)
block = ''.join(parts)
DARK = """<style id="ct-dark">
body{background:#0F1A2B!important}
.bg-photo,.bg-photo-container,.bg-photo-overlay{background:#0F1A2B!important;opacity:1!important}
.post-outer-container{background:#0F1A2B!important;box-shadow:none!important;border-radius:0!important}
.page,.page_body,.centered,main.centered-bottom,.main.section,.widget.Blog,.blog-posts,.post-outer,.post,.post-body{background:#0F1A2B!important}
.sidebar-container{display:none!important}
.centered{max-width:100%!important}
.main.section,.post-outer,.post,.post-body{width:100%!important;max-width:100%!important}
h1.post-title,.post-title{color:#FFF4E8!important}
.post-body,.post-body p,.post-body small,.post-body b,.post-body div{color:#FFF4E8}
.post-body a{color:#F0B27A}
.post-footer,.post-footer a,.post-footer-line,.post-footer-line a{color:#C9BFB2!important}
</style>"""

block = block.replace(START, START + DARK, 1)

p = os.path.join(ROOT, 'p', 'courts.html')
s = io.open(p, encoding='utf8').read()
if START in s and END in s:
    i = s.index(START); j = s.index(END) + len(END)
    new = s[:i] + block + s[j:]
else:
    i = s.index("post-body entry-content")
    i = s.index('>', i) + 1
    j = s.index('<!--SHR-->', i)
    new = s[:i] + block + s[j:]
print('venues listed: %d in %d governorates | changed: %s' % (len(items), len(govs), new != s))
if APPLY and new != s:
    io.open(p, 'w', encoding='utf8').write(new)
print('applied' if APPLY else 'dry run')
