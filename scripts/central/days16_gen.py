#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""16 Days of Activism dossier generator (owner approved 2026-12-03).
Hub + one article per campaign day. Days 1-9 launched 2026-12-03; days 10-16 publish
one per day at 10:00 Cairo (Dec 4 -> Dec 10). Usage: days16_gen.py ROOT [N]
N = number of days published; default = auto from today's date."""
import html, os, sys, datetime, re, json

ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
TODAY=datetime.date.today()
def auto_n():
    if TODAY < datetime.date(2026,12,3): return 9
    return min(16, 9 + (TODAY - datetime.date(2026,12,3)).days)
N=int(sys.argv[2]) if len(sys.argv)>2 else auto_n()
N=max(1,min(16,N))

SITE='https://egybasketball.com'
HUB_SLUG='16-days-activism'
AXES=['الرياضة حق للجميع','ملاعب آمنة','المرأة في القيادة الرياضية','المسؤولية الجماعية']

# reuse content (DAYS, CSS helpers) from the preview builder
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_dossier.py'),encoding='utf8').read()
exec(_src[:_src.index('def slug(n)')],globals())

def slug(n): return '16days-day-%02d'%n

AR_DAYS=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
CAMPAIGN_START=datetime.date(2026,11,25)
MO=['','يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def camp_date(n): return CAMPAIGN_START+datetime.timedelta(days=n-1)
def fmt(d): return '%d %s'%(d.day,MO[d.month])
PUB={n:(datetime.date(2026,12,3) if n<=9 else datetime.date(2026,12,3)+datetime.timedelta(days=n-9)) for n in range(1,17)}
TODAY_DAY=(TODAY-CAMPAIGN_START).days+1  # campaign day number of today

# direct match links (verified existing m-pages)
ML={
 1:[('مباراة: مدينة نصر × الزهور - دوري المرتبط سيدات','/p/m-3610.html')],
 2:[('مباراة: م ش ستاد المنصورة × الحوار - تحت 18 سنة بنات','/p/m-3980.html')],
 3:[('مباراة: م.ش سموحة × العبور - الدوري الممتاز ب سيدات','/p/m-2899.html')],
 4:[('مباراة: أصحاب الجياد × وادي دجلة - الدوري الممتاز ب سيدات','/p/m-2892.html')],
 5:[('مباراة: شباب بلقاس × جزيرة الورد - تحت 18 سنة بنات','/p/m-3978.html')],
 6:[('مباراة: القاهرة × الترام - الدوري الممتاز ب سيدات','/p/m-2894.html')],
 7:[('مباراة: فيبا ستارز × جزيرة الورد - تحت 14 سنة بنات','/p/m-3761.html')],
 8:[('مباراة: م ش دمياط × نادي الصيد - تحت 18 سنة بنات','/p/m-3976.html')],
 9:[],
 10:[('مباراة: مدينة نصر × الزهور - دوري المرتبط سيدات','/p/m-3610.html')],
 14:[('مباراة: م ش ستاد المنصورة × الحوار - تحت 14 سنة بنات','/p/m-3767.html')],
}

ART_IMG={
 9:('/img/16days-day09-hero.jpg','/img/16days-day09-og.jpg','لاعبات كرة سلة على كراسي متحركة داخل صالة رياضية، إحداهن تحمل الكرة وتبتسم، مع عبارة "الحق في اللعب.. حق للجميع" وشعار Egy Basketball وإشارة إلى اليوم الدولي للأشخاص ذوي الإعاقة 3 ديسمبر','اليوم الدولي للأشخاص ذوي الإعاقة · 3 ديسمبر — الحق في اللعب حق للجميع','100%',1200,800),
 1:('/img/16days-day01-hero.jpg','/img/16days-day01-og.jpg','تصميم ملف 16 يومًا: لاعبات كرة سلة بالحجاب داخل صالة مضاءة، وإحداهن تحمل الكرة، مع عبارة "الملعب الآمن حق لكل لاعبة" و"16 يومًا لمناهضة العنف ضد المرأة 25 نوفمبر – 10 ديسمبر"','الملعب الآمن حق لكل لاعبة · 16 يومًا لمناهضة العنف ضد المرأة','560px',800,1423),
 3:('/img/refs-day03-hero.jpg','/img/refs-day03-og.jpg','ثلاث حكمات كرة سلة يقفن على أرضية ملعب داخل صالة مغطاة، إحداهن بحجاب، مع شارة الموقع egybasketball.com | إيجي باسكتبول','صورة توضيحية: الحكمات على أرض الملعب — للموقع شارة egybasketball.com | إيجي باسكتبول','100%',1200,800,'إدارة المباريات والتدريب والقيادة الرياضية'),
}
FIG_CSS=('.art figure{margin:16px 0 22px;padding:0}'
 '.art figure img{width:100%;height:auto;display:block;border-radius:14px}'
 '.art figcaption{font-size:13px;color:#8A6A4F;margin-top:7px;text-align:center;line-height:1.6}')

SAFETY_BTNS=('''<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px">
<a href="https://egybasketball.com/p/safety-girls-code.html" style="background:#FFF4E8;color:#1B2A41;border-radius:12px;padding:10px 20px;font-weight:800;text-decoration:none">مدونة السلوك 2025 لحماية اللاعبات والفتيات - عربي</a>
<a href="https://egybasketball.com/p/safety-girls-code-en.html" hreflang="en" style="background:transparent;color:#fff;border:2px solid #FFF4E8;border-radius:12px;padding:10px 20px;font-weight:800;text-decoration:none">Code of Conduct 2025 - English</a>
</div>''')

def seo_head(title, desc, canon_path, jl_list, img=None, alt_en=None):
    url=SITE+'/p/'+canon_path+'.html'
    imgurl = (SITE+img) if img else (SITE+'/img/og-default-ar.jpg')
    enurl = (SITE+'/en/p/'+alt_en+'.html') if alt_en else None
    h=('<title>'+html.escape(title,quote=False)+'</title>\n'
      '<meta name="description" content="'+html.escape(desc)+'">\n'
      '<link rel="canonical" href="'+url+'">\n'+(('<link rel="alternate" hreflang="ar-EG" href="'+url+'">\n<link rel="alternate" hreflang="en" href="'+enurl+'">\n<link rel="alternate" hreflang="x-default" href="'+url+'">\n') if enurl else '')+
      '<meta name="robots" content="index,follow,max-image-preview:large">\n'
      '<meta property="og:title" content="'+html.escape(title)+'">\n'
      '<meta property="og:description" content="'+html.escape(desc)+'">\n'
      '<meta property="og:type" content="article">\n'
      '<meta property="og:url" content="'+url+'">\n'
      '<meta property="og:locale" content="ar_EG">\n'
      '<meta property="og:image" content="'+imgurl+'">\n'
      '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
      '<meta name="twitter:card" content="summary_large_image">\n'
      '<meta name="twitter:title" content="'+html.escape(title)+'">\n'
      '<meta name="twitter:description" content="'+html.escape(desc)+'">\n'
      '<meta name="twitter:image" content="'+imgurl+'">\n')
    for jl in jl_list:
        h+='<script type="application/ld+json">'+json.dumps(jl,ensure_ascii=False)+'</script>\n'
    return h

def shell2(title, desc, inner, canon_path, jl_list, img=None, alt_en=None):
    return ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
      +seo_head(title, desc, canon_path, jl_list, img, alt_en)+
      '<style>'+CSS+'\n'
      '.today{background:linear-gradient(135deg,var(--or),#C2410C);color:#fff;border-radius:18px;padding:22px;margin:24px 0}\n'
      '.today h3{color:#fff;font-size:22px;margin:8px 0}\n.today p{color:#FFE8D6}\n.today a.go{display:inline-block;background:#fff;color:var(--or);border-radius:12px;padding:8px 22px;font-weight:800;text-decoration:none;margin-top:10px}\n'
      '.chip{display:inline-block;background:#1B2A41;color:#fff;border-radius:999px;padding:2px 14px;font-size:13px;font-weight:800}\n'
      '.soon{opacity:.55}.soon h3 a{color:#8A6A4F;pointer-events:none;text-decoration:none}\n'+FIG_CSS+'\n'
      '</style>\n</head>\n<body>\n'
      '<div class="topbar"><a class="brand" href="'+SITE+'">إيجي باسكتبول</a><a href="'+HUB_SLUG+'.html">ملف 16 يومًا من النشاط</a>'+(('<a href="'+SITE+'/en/p/'+alt_en+'.html" hreflang="en" style="font-weight:800">English</a>') if alt_en else '')+'</div>\n'
      +inner+
      '\n<div class="foot">ملف صحفي خاص على <a href="'+SITE+'">Egy Basketball</a> · حملة 16 يومًا من النشاط لمناهضة العنف القائم على النوع الاجتماعي · 25 نوفمبر – 10 ديسمبر 2026</div>\n</body>\n</html>')

def links_with_matches(n, links):
    out=list(links)
    for lab,u in ML.get(n,[]):
        out.insert(0,(lab,SITE+u))
    return out

def crumbs(links):
    out='<nav class="crumbs" aria-label="مسار التنقل" style="font-size:14px;color:#8A6A4F;margin-bottom:6px">'
    out+=' ← '.join('<a href="%s" style="color:var(--or);text-decoration:none">%s</a>'%(u,t) for t,u in links)
    return out+'</nav>'

def hub_jl():
    return [
     {"@context":"https://schema.org","@type":"CollectionPage",
      "name":"16 يومًا من النشاط.. الرياضة في مواجهة العنف القائم على النوع الاجتماعي",
      "description":"ملف صحفي: مقال يومي من 25 نوفمبر إلى 10 ديسمبر 2026 يربط حقوق المرأة ومشاركة الفتيات في الرياضة بكرة السلة النسائية.",
      "url":SITE+"/p/"+HUB_SLUG+".html","inLanguage":"ar",
      "isPartOf":{"@type":"WebSite","name":"Egy Basketball","url":SITE},
      "about":{"@type":"Thing","name":"حملة 16 يومًا من النشاط لمناهضة العنف القائم على النوع الاجتماعي"}},
     {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE+"/"},
      {"@type":"ListItem","position":2,"name":"ملف 16 يومًا من النشاط","item":SITE+"/p/"+HUB_SLUG+".html"}]}]

def art_jl(n,t,lead,img=None):
    pd=str(PUB[n])
    imgurl=(SITE+img) if img else (SITE+'/img/og-default-ar.jpg')
    return [
     {"@context":"https://schema.org","@type":"NewsArticle",
      "mainEntityOfPage":{"@type":"WebPage","@id":SITE+"/p/"+slug(n)+".html"},
      "headline":t[:110],"description":lead,
      "datePublished":pd+"T10:00:00+02:00","dateModified":pd+"T10:00:00+02:00",
      "inLanguage":"ar",
      "image":{"@type":"ImageObject","url":imgurl,"width":1200,"height":630},
      "author":{"@type":"Person","name":"Elhossien Mohamed"},
      "publisher":{"@type":"Organization","name":"Egy Basketball","url":SITE},
      "isPartOf":{"@type":"CollectionPage","name":"ملف 16 يومًا من النشاط","url":SITE+"/p/"+HUB_SLUG+".html"}},
     {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE+"/"},
      {"@type":"ListItem","position":2,"name":"ملف 16 يومًا من النشاط","item":SITE+"/p/"+HUB_SLUG+".html"},
      {"@type":"ListItem","position":3,"name":t}]}]

# ---------------- hub ----------------
def build_hub():
    cur = N if 1 <= TODAY_DAY <= 16 else None  # featured "today" card only while campaign runs
    axes_html=''.join('<div class="axis"><b>%s</b>%s</div>'%(a,d) for a,d in zip(AXES,[
     'حق الفتيات في ممارسة الرياضة والمشاركة في البطولات دون تمييز.',
     'مواجهة التحرش والتنمر والإساءة اللفظية والنفسية والجسدية.',
     'دعم المدربات والحكمات والإداريات والقيادات النسائية في اللعبة.',
     'دور الأندية والمدربين والأسر والجماهير والإعلام في الحماية.']))
    feat=''
    if cur and cur<=N:
        n,d,t,ax,lead,body,links=DAYS[cur-1]
        feat=('<div class="today"><span class="chip" style="background:#fff;color:var(--or)">مقال اليوم · '+fmt(camp_date(cur))+'</span>'
              '<h3>'+html.escape(t)+'</h3><p>'+lead+'</p>'
              '<a class="go" href="'+slug(cur)+'.html">اقرأ المقال</a></div>')
    arch=[]
    for n,d,t,ax,lead,body,links in DAYS[:N]:
        if cur and n==cur: continue
        axl = AXES[ax] if ax is not None else ('افتتاحية الملف' if n==1 else 'ختام الملف')
        arch.append('<div class="day"><div class="num"><span>اليوم %d</span><small>%s</small></div><div class="ax">%s</div><h3><a href="%s.html">%s</a></h3><p>%s</p></div>'%(n,fmt(camp_date(n)),axl,slug(n),t,lead))
    soon=[]
    for n,d,t,ax,lead,body,links in DAYS[N:]:
        axl = AXES[ax] if ax is not None else ('افتتاحية الملف' if n==1 else 'ختام الملف')
        soon.append('<div class="day soon"><div class="num"><span>اليوم %d</span><small>%s</small></div><div class="ax">%s</div><h3>%s</h3><p>%s</p><small style="color:var(--or);font-weight:700">يُنشر %s</small></div>'%(n,fmt(camp_date(n)),axl,t,lead,fmt(PUB[n])))
    sec=''
    if feat: sec+='<h2 style="color:var(--or)">مقال اليوم</h2>'+feat
    if arch: sec+='<h2 style="color:var(--or);margin-top:26px">من الأرشيف</h2><div class="grid">'+''.join(arch)+'</div>'
    if soon: sec+='<h2 style="color:var(--or);margin-top:26px">الأيام القادمة</h2><div class="grid">'+''.join(soon)+'</div>'
    inner=('''
<div class="hero">
<div class="ribbon">ملف صحفي خاص · 25 نوفمبر – 10 ديسمبر 2026</div>
<h1>16 يومًا من النشاط.. الرياضة في مواجهة العنف القائم على النوع الاجتماعي</h1>
<p>سلسلة صحفية يومية تربط حقوق المرأة ومشاركة الفتيات في الرياضة بكرة السلة النسائية ومحتوى الموقع الحقيقي: مباريات وبطولات وفرق وأخبار. مقال جديد كل يوم حتى 10 ديسمبر.</p>
'''+SAFETY_BTNS+'''
</div>
<div class="wrap">
'''+crumbs([('الرئيسية',SITE+'/'),('ملف 16 يومًا من النشاط',HUB_SLUG+'.html')])+ '''
<p style="font-size:17px;margin-top:6px">حملة "16 يومًا من النشاط لمناهضة العنف القائم على النوع الاجتماعي" حملة دولية سنوية تُقام من 25 نوفمبر (اليوم الدولي للقضاء على العنف ضد المرأة) حتى 10 ديسمبر (اليوم العالمي لحقوق الإنسان). في هذا الملف نترجم رسالة الحملة إلى لغة الملاعب: ستة عشر مقالًا، يومًا بيوم، كل منها مربوط بمباريات وبطولات وفرق حقيقية على موقعنا، وكلها تعود إلى مرجع ثابت واحد.</p>
<h2 style="margin-top:26px;color:var(--or)">محاور الملف الأربعة</h2>
<div class="axes">'''+axes_html+'''</div>
'''+REFBOX+sec+'''
<div class="note"><b>مبدأ تحريري:</b> هذا الملف توعوي وقائي. لا نربط أي واقعة عنف أو تحرش بمباراة أو نادٍ أو لاعب بعينه دون معلومات موثقة ومراجعة دقيقة. هدفنا الوقاية والتوعية وتوفير قنوات الحماية.</div>
<div class="byline">إعداد: الحسين محمود محمد · انطلق الملف: 3 ديسمبر 2026 · يُحدَّث يوميًا حتى 10 ديسمبر</div>
<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">للتواصل: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></div>
</div>''')
    open(ROOT+'/p/'+HUB_SLUG+'.html','w',encoding='utf8').write(shell2(
      '16 يومًا من النشاط.. الرياضة في مواجهة العنف القائم على النوع الاجتماعي | Egy Basketball',
      'ملف صحفي خاص: مقال يومي من 25 نوفمبر إلى 10 ديسمبر 2026 يربط حقوق المرأة ومشاركة الفتيات في الرياضة بكرة السلة النسائية ومحتوى موقع Egy Basketball الحقيقي.',
      inner, HUB_SLUG, hub_jl(), None, 'en-16-days-activism'))

# ---------------- articles ----------------
def build_article(n):
    d=fmt(camp_date(n));_,_,t,ax,lead,body,links=DAYS[n-1]
    axl = AXES[ax] if ax is not None else ('افتتاحية الملف' if n==1 else 'ختام الملف')
    is_today = (n==TODAY_DAY and 1<=TODAY_DAY<=16)
    chip='<span class="badge">مقال اليوم · اليوم %d من 16</span>'%n if is_today else '<span class="badge" style="background:#1B2A41">اليوم %d من 16</span>'%n
    aimg = ART_IMG.get(n)
    figure = ('<figure style="max-width:'+aimg[4]+';margin-left:auto;margin-right:auto"><img src="'+SITE+aimg[0]+'" alt="'+aimg[2]+'" width="'+str(aimg[5])+'" height="'+str(aimg[6])+'" loading="eager" decoding="async" style="width:100%;height:auto;border-radius:14px;display:block"><figcaption>'+aimg[3]+'</figcaption></figure>') if aimg else ''
    if aimg and len(aimg)>7 and aimg[7] and aimg[7] in body:
        _k=body.find(aimg[7]); _ps=body.rfind('<p',0,_k)
        if _ps>0:
            body=body[:_ps]+figure+body[_ps:]; figure=''
    prevl = '<a href="%s.html">→ اليوم %d: %s</a>'%(slug(n-1),n-1,DAYS[n-2][2]) if n>1 else '<span></span>'
    if n<16 and n<N:
        nextl='<a href="%s.html">اليوم %d: %s ←</a>'%(slug(n+1),n+1,DAYS[n][2])
    else:
        nextl='<a href="%s.html">عودة إلى الملف الكامل ←</a>'%HUB_SLUG
    inner=('''
<div class="hero" style="padding:30px 18px 30px">
<div class="ribbon">16 يومًا من النشاط · '''+d+''' 2026</div>
<h1 style="font-size:24px">'''+t+'''</h1>
'''+SAFETY_BTNS+'''
</div>
<div class="wrap">
<div class="art">
'''+crumbs([('الرئيسية',SITE+'/'),('ملف 16 يومًا من النشاط',HUB_SLUG+'.html'),('اليوم '+str(n),slug(n)+'.html')])+ '''
'''+chip+'''
<div class="meta">'''+d+''' · المحور: '''+axl+''' · نُشر: '''+fmt(PUB[n])+''' 2026 · <a href="'''+HUB_SLUG+'''.html" style="color:var(--or)">الملف الكامل</a></div>
<p class="lead" style="font-size:18px;font-weight:600;color:#7A3A08">'''+lead+'''</p>
'''+figure+body+'''
'''+linkbox(links_with_matches(n,links))+'''
'''+REFBOX+'''
<div class="pn">'''+prevl+nextl+'''</div>
<div class="byline">إعداد: الحسين محمود محمد · ملف "16 يومًا من النشاط.. الرياضة في مواجهة العنف القائم على النوع الاجتماعي"</div>
<div class="byc" style="text-align:center;font-size:13px;color:#6b7280;margin:0 0 12px">للتواصل: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></div>
</div>
</div>''')
    open(ROOT+'/p/'+slug(n)+'.html','w',encoding='utf8').write(shell2(
      t+' | ملف 16 يومًا من النشاط | Egy Basketball', lead, inner, slug(n), art_jl(n,t,lead,(aimg[1] if aimg else None)), (aimg[1] if aimg else None), ('en-'+slug(n))))

# Guard: never overwrite a published day or the hand-edited hub. The site pages
# carry chrome (WBLA bar, nav, gtag, share block, footer) that this generator does
# not emit, and days 11+ were edited by hand. Pass --force only for a fresh ROOT.
FORCE='--force' in sys.argv
if not os.path.exists(ROOT+'/p/'+HUB_SLUG+'.html') or FORCE:
    build_hub()
else:
    print('skip existing hub (hand-edited):', ROOT+'/p/'+HUB_SLUG+'.html')
for n in range(1,N+1):
    _p=ROOT+'/p/'+slug(n)+'.html'
    if os.path.exists(_p) and not FORCE:
        print('skip existing', _p); continue
    build_article(n)
print('days16: hub + %d articles (through day %d) -> %s/p/'%(N,N,ROOT))
