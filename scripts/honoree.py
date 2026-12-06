# Of-the-month honoree page template. Usage: python3 /tmp/honoree.py  (builds pages in /tmp/gm from p/contact.html + en/p/en-contact.html)
import re,html,sys
R='/tmp/gm/'; BASE='https://elhossiendev-create.github.io/BasketballEgypt/'
H={
 'coach':dict(slug='coach-month-mohamed-ragab',
  ar=dict(kind='مدرب الشهر',name='الكابتن محمد رجب',role='مدرب السكة الحديد (أ) تحت 16 سنة أولاد',
    body='فاز على الغابة <span dir="ltr" style="unicode-bidi:isolate">40-41</span> في آخر مباراة من الدور التمهيدي لدوري السوبر، وصعد بفريقه للدور الثاني في إنجاز كبير يحسب له.<br>وذلك بعد تصدّر مجموعته في الدور التمهيدي الاول والفوز على فرق كبيرة كالأهلي (ب) والجزيرة (ب).',
    desc='الكابتن محمد رجب، مدرب السكة الحديد (أ) تحت 16 سنة أولاد، مدرب الشهر على Egy Basketball.',alt='المدرب والفريق',back='الرئيسية',soon='قريباً',l_role='الدور',l_club='النادي',l_comp='المسابقة',l_grade='الدرجة',h_info='معلومات المدرب',h_bio='نبذة',h_cv='الخبرة والسيرة',h_news='أخبار عن المدرب',club_link='<a href="club-railways-club.html">السكة الحديد</a>',comp_link='دوري السوبر، تحت 16 سنة أولاد',grade=None,copy='انسخ رابط الصفحة',copied='تم نسخ الرابط'),
  en=dict(kind='Coach of the Month',name='Captain Mohamed Ragab',role='Coach of El Sekka El Hadid (A), U16 Boys',
    body='Beat El Ghaba 41-40 in the last preliminary-round game of the Super League, and advancing with his team to the second round, a great achievement that counts in his favor.<br>This came after topping his group in the first preliminary round and beating big teams such as Al Ahly (B) and El Gezira (B).',
    desc='Captain Mohamed Ragab, coach of El Sekka El Hadid (A) U16 Boys, Coach of the Month on Egy Basketball.',alt='Coach and team',back='Home',soon='Coming soon',l_role='Role',l_club='Club',l_comp='Competition',l_grade='Level',h_info='Coach info',h_bio='About',h_cv='Experience and CV',h_news='News about the coach',club_link='<a href="club-railways-club.html">Railways Club</a>',comp_link='Super League, U16 Boys',grade=None,copy='Copy page link',copied='Link copied')),
}
def build(key,l):
    d=H[key]; t=d[l]; en=l=='en'
    base=R+('en/p/en-contact.html' if en else 'p/contact.html')
    s=open(base,encoding='utf8').read()
    fn=('en/p/en-' if en else 'p/')+d['slug']+'.html'
    url=BASE+fn
    img=('../../' if en else '../')+'img/coach-team.jpg'
    home='../index.html'
    title=t['name']+' - '+t['kind']
    full=title+' | Egy Basketball'
    old_t=re.search(r'<title>(.*?)</title>',s,re.S).group(0)
    s=s.replace(old_t,'<title>%s</title>'%html.escape(full,quote=False),1)
    s=re.sub(r"<link href='[^']*' rel='canonical'/?>",'',s)
    s=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',s)
    seo=('<!--seo-custom--><link rel="canonical" href="%s"><meta name="description" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="article"><meta property="og:url" content="%s"><meta property="og:locale" content="%s">'
         %(url,html.escape(t['desc']),html.escape(full),html.escape(t['desc']),url,'en_US' if en else 'ar_EG'))
    s=s.replace('</head>',seo+'</head>',1)
    # headers
    oldh='Contact us' if en else 'اتصل بنا'
    s=re.sub(r"(class='hdr'><h1><a href='\.\./index\.html'>)[^<]*(</a></h1><p>)[^<]*(</p>)",lambda m:m.group(1)+t['kind']+m.group(2)+t['name']+m.group(3),s,1)
    s=re.sub(r"(<div class='header-widget'>\s*<div>\s*<h1>\s*<a href='\.\./index\.html'>\s*)"+oldh+r"(\s*</a>)",lambda m:m.group(1)+t['kind']+m.group(2),s,1)
    s=re.sub(r"(post-title entry-title'>)[^<]*",lambda m:m.group(1)+html.escape(title,quote=False),s,1)
    s=re.sub(r"data-title='[^']*'","data-title='%s'"%html.escape(full,quote=True),s)
    # body
    j=s.index("<div class='post-bottom'>"); k=s.index("class='post-body"); st=s.rfind('<div ',0,k)
    dr='ltr' if en else 'rtl'; ta='left' if en else 'right'
    sec=lambda h,x:'<h2>%s</h2>%s'%(h,x)
    soon=t['soon']
    info='<ul><li>%s: %s</li><li>%s: %s</li><li>%s: %s</li><li>%s: %s</li></ul>'%(t['l_role'],t['role'],t['l_club'],t['club_link'],t['l_comp'],t['comp_link'],t['l_grade'],t['grade'] or soon)
    content=('<div dir="%s" style="text-align:%s"><style>.hn{max-width:680px;margin:0 auto}.hn h1.pt{color:#1B2A41!important;line-height:1.3!important;margin:4px 0 10px}.hn img{width:100%%;height:auto;display:block;border-radius:14px}.hn h2{color:#1B2A41;border-bottom:3px solid #E8590C;padding-bottom:4px}.hn p,.hn li{font-size:17px;line-height:1.9;color:#333}.hn .soon{color:#E8590C;font-weight:800}.hn .ac{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}.hn .ac a,.hn .ac button{background:#E8590C;color:#fff!important;border:0;border-radius:10px;padding:9px 16px;font-weight:700;font-size:15px;text-decoration:none;cursor:pointer;font-family:inherit}.hn .ac a.sec{background:#1B2A41}.hn .cap{font-size:13px;color:#777;margin:6px 0 0}</style>'
     '<div class="hn"><small style="color:#E8590C;font-weight:800">%s</small><h1 class="pt">%s</h1><img src="%s" alt="%s" width="720" height="540"><p class="cap">%s</p>'
     '%s%s%s%s'
     '<div class="ac"><button type="button" id="cp">%s</button><a class="sec" href="%s">%s</a></div></div>'
     '<script>document.getElementById("cp").onclick=function(){var b=this,u=location.href.split("?")[0].split("#")[0];function ok(){b.textContent="%s"}if(navigator.share){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(ok)}else{prompt("",u)}}</script></div>'
     %(dr,ta,t['kind'],t['name'],img,html.escape(t['alt']),t['alt'],
       sec(t['h_info'],info),sec(t['h_bio'],'<p>'+t['body']+'</p>'),sec(t['h_cv'],'<p class="soon">'+soon+'</p>'),sec(t['h_news'],'<p class="soon">'+soon+'</p>'),
       t['copy'],home,t['back'],t['copied']))
    s=s[:st]+"<div class='post-body entry-content float-container' id='post-body-honoree'>"+content+"</div>\n"+s[j:]
    open(R+fn,'w',encoding='utf8').write(s); print('wrote',fn,url)
for key in H:
    for l in ('ar','en'): build(key,l)
