# -*- coding: utf-8 -*-
"""Generate venue pages (p/v-ID.html) from the DB. Shell = head/nav/footer of an existing venue page; body is built from
venues + venue_ads only, so nothing leaks from another venue. Usage: venue_pages.py ID[,ID...]"""
import re,sys,sqlite3,html,os
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

E=html.escape
ROOT='/tmp/gm'
db=sqlite3.connect(os.environ.get('CENTRAL_DB','/tmp/central/multi_v3.db')); db.row_factory=sqlite3.Row
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 and not sys.argv[1].startswith('-') else []
SHELL=clean_shell(open(ROOT+'/p/v-201.html',encoding='utf8').read())
B0=re.search(r"<div dir=\"rtl\" style=\"text-align:right\"><p><a href=\"match-venues.html\">",SHELL)
B1=SHELL.find('<div class="nsh">')
if not B0 or B1<0: raise SystemExit('shell markers not found')
HEAD=SHELL[:B0.start()]; TAIL=SHELL[B1:]

AR_MONTHS=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def ar_date(v):
    """2026-12-07 -> 7 ديسمبر 2026 (Arabic month name, no leading zero)."""
    m=re.match(r'^(\d{4})-(\d{2})-(\d{2})$',str(v or '').strip())
    if not m: return str(v or 'غير متاح')
    return '%d %s %s'%(int(m.group(3)),AR_MONTHS[int(m.group(2))-1],m.group(1))
def clean_src(v):
    """Flatten a source note so it reads as one clause instead of nested brackets."""
    t=re.sub(r'\(([^()]*)\)','، \\1',str(v or '').strip())
    return re.sub(r'\s*،\s*','، ',t).strip(' ،')

def page(vid):
    v=db.execute("select v.id,v.name_ar,r.name_ar region from venues v left join regions r on r.id=v.region_id where v.id=?",(vid,)).fetchone()
    if not v: return None
    a=db.execute("select * from venue_ads where venue_id=? order by id desc limit 1",(vid,)).fetchone()
    rows=[('المحافظة',v['region'] or 'غير متاح')]
    if a:
        rows+= [('العنوان',a['address_ar']),('التليفون','<a href="tel:%s">%s</a>'%(a['phone'],a['phone'])),
                ('المميزات',a['features_ar']),('الحجز',a['booking_ar']),('متاح لـ',a['audience_ar']),
                ('إمكانية الإيجار','<span class="vst verified">%s</span><span class="vsrc" style="color:#555;font-size:14px"> — المصدر: %s</span>'%(a['rent_status'],clean_src(a['source']))),
                ('آخر تحقق من الإيجار',ar_date(a['added_on']))]
    else:
        rows+= [('المنطقة','غير متاح'),('العنوان','غير متاح'),('إمكانية الإيجار','<span class="vst unverified">لم يتم التحقق</span>')]
    body='<div dir="rtl" style="text-align:right"><p><a href="match-venues.html">← كل ملاعب المباريات</a></p>'
    body+='<div style="border-radius:16px;background:#FFF4E8;padding:18px"><h2 style="color:#1B2A41;font-size:24px;line-height:1.4">📍 %s</h2>'%E(v['name_ar'])
    for k,val in rows:
        body+='<p class="vk"><b>%s:</b> %s</p>'%(k,val if val and val.startswith('<') else E(val or 'غير متاح'))
    body+='<p class="vk"><b>الموقع على الخريطة:</b> غير متاح (لا توجد إحداثيات منشورة)</p></div></div>'
    h=HEAD+body+TAIL
    url='https://egybasketball.com/p/v-%d.html'%vid
    title='%s: الموقع والحجز | Egy Basketball'%v['name_ar']
    h=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),h,count=1,flags=re.S)
    h=h.replace('https://egybasketball.com/p/v-201.html',url).replace('v-201.html','v-%d.html'%vid)
    h=re.sub(r' · <a href="\.\./en/p/en-v-\d+\.html">🌐 الإنجليزية</a>','',h)
    # head meta still carries the shell venue's name/region: rewrite every leftover
    old=re.search(r'<title>(.*?)</title>',SHELL).group(1).split(':')[0]
    h=h.replace(old,v['name_ar'])
    h=h.replace('الغربية',v['region'] or 'غير متاح')
    desc='%s — %s. بيانات الملعب والتليفون والحجز على Egy Basketball.'%(v['name_ar'],v['region'] or '')
    h=re.sub(r'<meta[^>]*name="description"[^>]*>','<meta name="description" content="%s">'%E(desc),h,count=1)
    h=re.sub(r'<meta[^>]*property="og:title"[^>]*>','<meta property="og:title" content="%s">'%E(title),h,count=1)
    h=re.sub(r'<meta[^>]*property="og:description"[^>]*>','<meta property="og:description" content="%s">'%E(desc),h,count=1)
    h=re.sub(r'<meta[^>]*name="twitter:title"[^>]*>','<meta name="twitter:title" content="%s">'%E(title),h,count=1)
    h=re.sub(r'<meta[^>]*name="keywords"[^>]*>','<meta name="keywords" content="%s">'%E(v['name_ar']),h,count=1)
    h=re.sub(r'<meta[^>]*name="twitter:description"[^>]*>','<meta name="twitter:description" content="%s">'%E(desc),h,count=1)
    h=re.sub(r"<h1 class='post-title entry-title'>[^<]*",'<h1 class=\'post-title entry-title\'>%s'%E(v['name_ar']),h,count=1)
    h=h.replace('كفر الزيات','6 أكتوبر').replace('ملعب مركز شباب 6 أكتوبر لكرة السلة',v['name_ar'])
    h=h.replace('ملعب مركز شباب 6 أكتوبر',v['name_ar'])
    # drop the shell's matches section (this venue's matches come from the DB; a venue ad has none)
    m=re.search(r'<h3 style="color:#1B2A41;margin-top:16px">المباريات في هذا الملعب.*?</table>',h,re.S)
    if m: h=h[:m.start()]+h[m.end():]
    if 'rel="canonical"' not in h:
        h = h.replace('</head>', '<link rel="canonical" href="%s">' % url + '</head>', 1)
    open(ROOT+'/p/v-%d.html'%vid,'w',encoding='utf8').write(h)
    return vid
for vid in ids: print('page v-%d'%vid if page(vid) else 'missing %d'%vid)
