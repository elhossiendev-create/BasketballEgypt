# News section from the DB table `news`: one page per item (p/news-<slug>.html) + the index p/news.html. Built from the profile shell. Usage: news_pages.py ROOT
import re,sqlite3,sys,html,os,datetime
import importlib.util
_spec=importlib.util.spec_from_file_location('news_links','/tmp/central/news_links.py'); nl=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(nl)
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import news_signature as _sig
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
c.execute("create table if not exists news(slug text primary key,title_ar text,summary_ar text,body_html text,image text,image_w int,image_h int,image_alt text,published_on text,source_note text,status text default 'published')")
for col in ('label','keywords','jsonld'):
    try: c.execute("alter table news add column %s text"%col)
    except Exception: pass
c.commit()
shell=open(ROOT+'/p/coach-ali-samir.html',encoding='utf8').read()
i=shell.find("<div class='post-body");j=shell.find("<div class='post-bottom'")
OLDT='كابتن علي سمير علي مرسي: مدرب كرة سلة'
CSS='<style>h1.post-title{display:block!important;font-size:1.3em;margin:10px 0;text-align:right}.crumbs{direction:rtl;text-align:right;font-size:.9rem;margin:10px 0}.crumbs a{text-decoration:none}.nw h2{font-size:1.1em;margin:14px 0 6px}.nw .related ul,.nw .quick-links ul{padding-inline-start:18px}.nw{direction:rtl;text-align:right;line-height:1.9;font-size:17px}.nw img{max-width:100%;height:auto;border-radius:12px;border:1px solid #f2d9bf;margin:8px 0}.nw .dt{color:#666;font-size:14px}.nw .tn{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0}.nw .src{color:#555;font-size:14px}.nw .ht{color:#1B2A41;font-size:15px;margin:10px 0}.nl{list-style:none;padding:0}.nl li{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:0 0 10px}.nl a{font-weight:800;color:#1B2A41}'+nl.SHARE_CSS+'</style>'
def og_autogen(ROOT,im,title):
    """Auto-build a 1200x630 landscape og image (img/<base>-og.<ext>) for an article image. Skips if the file exists (hand-made wins). Never raises."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        base,ext=im.rsplit('.',1)
        if base.endswith('-og'): return
        out=ROOT+'/img/'+base+'-og.'+ext
        if os.path.exists(out): return
        src=Image.open(ROOT+'/img/'+im).convert('RGB')
        NAVY=(27,42,65);CREAM=(255,244,232);ORANGE=(232,89,12);WHITE=(255,255,255)
        BA='/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf';BL='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
        def FA(z): return ImageFont.truetype(BA,z)
        def FL(z): return ImageFont.truetype(BL,z)
        RTL={'direction':'rtl'}
        c=Image.new('RGB',(1200,630),CREAM);d=ImageDraw.Draw(c)
        d.rectangle([0,0,1200,84],fill=NAVY)
        d.text((600,34),'Egy Basketball',font=FL(36),fill=WHITE,anchor='mm')
        d.rectangle([0,584,1200,630],fill=NAVY)
        d.text((600,607),'egybasketball.com',font=FL(26),fill=ORANGE,anchor='mm')
        h=440;w=int(src.width*h/src.height)
        src=src.resize((w,h))
        c.paste(src,(70,120))
        # title on the right, wrapped to <=3 lines
        words=title.split();lines=[];cur=''
        z=44
        while z>24:
            lines=[];cur=''
            for wd in words:
                t=(cur+' '+wd).strip()
                if d.textlength(t,font=FA(z),**RTL)>560 and cur: lines.append(cur);cur=wd
                else: cur=t
            lines.append(cur)
            if len(lines)<=3: break
            z-=2
        y0=120+max(0,(440-len(lines)*int(z*1.5))//2)
        for i,ln in enumerate(lines[:3]):
            d.text((1130,y0+int(i*z*1.5)+z//2),ln,font=FA(z),fill=NAVY,anchor='rm',**RTL)
        c.save(out)
    except Exception as e:
        print('og_autogen skip',im,e)

def mk(slug,title,desc,body,img=None,iw=1200,ih=630,kw=None,jl=None,pd_=None,ogimg=None):
    iw=iw or 1200;ih=ih or 630
    h=shell[:i]
    h=h.replace(OLDT,E(title))
    h=re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)",lambda m:m.group(1)+nl.linkify(m.group(2),ROOT)+m.group(3),h,flags=re.S)
    h=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">','',h)
    h=h.replace('coach-ali-samir.html',slug)
    _en='en/p/en-'+slug
    if not os.path.exists(ROOT+'/'+_en):
        h=re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*"/>','',h)
    # normalise image names: DB rows may store "../img/x.jpg"; og tags need a bare file name
    _im=re.sub(r'^(\.\./)+img/','',(ogimg or img or 'og-default-ar.jpg').strip())
    ogimg=_im; img=_im
    h=h.replace('og-coach-ali-samir.jpg',ogimg or img or 'og-default-ar.jpg')
    h=h.replace("https://egybasketball.com/img/"+(ogimg or img or 'og-default-ar.jpg'),"https://egybasketball.com/img/"+(ogimg or img or 'og-default-ar.jpg'))
    if not ogimg:
        h=re.sub(r"(<meta content=')1200(' property='og:image:width'/>)",r"\g<1>%d\2"%iw,h)
        h=re.sub(r"(<meta content=')630(' property='og:image:height'/>)",r"\g<1>%d\2"%ih,h)
    h=h.replace('"name":"المدربين","item":"https://egybasketball.com/p/coaches.html"','"name":"الأخبار","item":"https://egybasketball.com/p/news.html"')
    h=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    h=re.sub(r'(property="og:description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    h=re.sub(r'(name="twitter:description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    if kw: h=h.replace('</head>','<meta name="keywords" content="%s"></head>'%E(kw),1)
    if not jl and slug.startswith(('news-match-','news-rd-','news-u20g-','news-preview-')):
        import json as _j
        jl=_j.dumps({"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":"https://egybasketball.com/p/"+slug},"headline":title[:110],"description":desc,"datePublished":pd_+"T12:00:00+02:00","dateModified":pd_+"T12:00:00+02:00","inLanguage":"ar","image":{"@type":"ImageObject","url":"https://egybasketball.com/img/"+(img or 'og-default-ar.jpg'),"width":iw,"height":ih},"author":{"@type":"Person","name":"Elhossien Mohamed"},"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"}},ensure_ascii=False)
        h=h.replace('property="og:type" content="website"','property="og:type" content="article"').replace("content='website' property='og:type'","content='article' property='og:type'")
    if jl: h=h.replace('</head>','<script type="application/ld+json">%s</script></head>'%jl,1)
    h=h.replace('</head>',CSS+'</head>',1) if '.nw{' not in h else h
    return h+"<div class='post-body entry-content float-container'>"+body+nl.SHARE_JS+"</div>"+shell[j:]

def hashtags(slug):
    m=re.match(r'^(?:preview|match)-(\d+)$',slug or '')
    if not m: return []
    r=c.execute("""select ta.name_ar,tb.name_ar,ag.name_ar,st.name_ar from matches mm
        join teams ta on ta.id=mm.team_a_id join teams tb on tb.id=mm.team_b_id
        join tournaments tt on tt.id=mm.tournament_id join age_groups ag on ag.id=tt.age_group_id
        join stages st on st.id=mm.stage_id where mm.id=?""",(int(m.group(1)),)).fetchone()
    if not r: return []
    def tag(x):
        x=re.sub(r'\(.*?\)','',x or '')
        x=re.sub(r'^\s*مرحلة\s+','',x)
        x=re.sub(r'\s+من\s+\d+\s+إلى\s+\d+','',x)
        x=re.sub(r'[^0-9A-Za-z\u0600-\u06FF\s]',' ',x)
        x=re.sub(r'\s+',' ',x).strip()
        return '#'+x.replace(' ','_') if x else None
    out=[]
    for i,x in enumerate(r):
        if i==3 and x and (x.strip().startswith('المباريات القادمة') or x.strip().startswith('حتى لقطة')): continue
        t=tag(x)
        if t and t not in out: out.append(t)
    return out

items=c.execute("select slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,label,keywords,jsonld from news where status='published' order by published_on desc,rowid desc").fetchall()
li=''
for slug,t,sm,b,im,iw,ih,alt,pd,src,lab,kw,jl in items:
    if not (b or '').strip():
        # a published row with an empty body would render an empty page and wipe the live one;
        # skip it and keep whatever is already on the site (the row is reported, not published).
        continue
    fn='news-'+slug+'.html'
    # OWNER RULE 2026-12-07: no new automatic news pages. Rebuild existing match/preview pages only.
    if (slug.startswith('match-') or slug.startswith('preview-')) and not os.path.exists(ROOT+'/p/'+fn):
        continue
    d=datetime.date.fromisoformat(pd)
    ar=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد'][d.weekday()]
    mo={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}[d.month]
    imgh='<img src="../img/%s" width="%d" height="%d" alt="%s" style="max-height:460px;width:100%%;object-fit:cover;object-position:top">'%(im,iw,ih,E(alt or t)) if im else ''
    srcp='<p class="src">المصدر: %s</p>'%E(src) if src else ''
    url='https://egybasketball.com/p/news-%s.html'%slug
    tags=hashtags(slug)
    ht='<p class="ht">%s</p>'%' '.join(tags) if tags else ''
    stext=t+('\n'+' '.join(tags) if tags else '')
    rel=''
    if '<!--REL-->' in b: b,rel=b.split('<!--REL-->',1); rel='<section class="related">'+rel+'</section>'
    body='<div class="nw"><p class="dt">%s %d %s %d</p>%s%s%s%s%s%s</div>'%(ar,d.day,mo,d.year,imgh,nl.linkify(b,ROOT),srcp,nl.share_row(url,stext,'ar'),ht,rel)
    ogim=None
    if im:
        if pd>='2026-12-02': og_autogen(ROOT,im,t)
        _cand=im.rsplit('.',1)[0]+'-og.'+im.rsplit('.',1)[1]
        if os.path.exists(ROOT+'/img/'+_cand): ogim=_cand
    if re.search(r'بنات|سيدات|ناشئات',(t or '')+' '+(kw or '')) or re.search(r'girls|women',slug or ''):
        body=body.rsplit('</div>',1)[0]+'<p class="tn">بيئة رياضية آمنة حق لكل لاعبة: <a href="safety-girls-code.html">مدونة السلوك 2025 لحماية اللاعبات والفتيات</a> — القواعد الملزمة وقنوات الشكوى.</p></div>'
    pg_=mk(fn,t,sm,body,im,iw,ih,kw,jl,pd,ogim)
    crumbs='<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← <a href="https://egybasketball.com/p/news.html">الأخبار</a> ← <span>%s</span></nav>'%E(t)
    pg_=pg_.replace("<h1 class='post-title entry-title'>",crumbs+"<h1 class='post-title entry-title'>",1)
    if slug.startswith('match-') or slug.startswith('preview-'):
        pg_=re.sub(r'<meta name="robots"[^>]*>','<meta name="robots" content="noindex,follow">',pg_,count=1)
    open(ROOT+'/p/'+fn,'w',encoding='utf8').write(_sig.apply(pg_))
    li+='<li><a href="%s">%s</a><br><small>%d %s %d</small><br>%s%s</li>'%(fn,E(t),d.day,mo,d.year,E(sm),nl.share_row(url,stext,'ar'))
idx='<div class="nw"><ul class="nl">%s</ul></div>'%(li or '<li>لا توجد أخبار بعد</li>')
pg=mk('news.html','الأخبار','أخبار كرة السلة المصرية على Egy Basketball.',idx)
import re as _re2
if _re2.search(r'<style data-ng="\d">',pg): pg=_re2.sub(r'<style data-ng="\d">.*?</style>',lambda m:nl.STRETCH,pg,count=1,flags=_re2.S)
else: pg=pg.replace('</head>',nl.STRETCH+'</head>',1)
open(ROOT+'/p/news.html','w',encoding='utf8').write(pg)
print('news items',len(items))
