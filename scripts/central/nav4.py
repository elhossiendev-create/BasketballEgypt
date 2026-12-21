import re,os,posixpath,html
ROOT=os.environ.get('SITE_ROOT','/downloads/site')
def top(f): return f.split('/')[0] if '/' in f else ''
CSS="""<style data-nav='u'>.navbox{display:contents}.mnc,.navbox .bar,.navbox .ov{display:none}
.nav{display:block!important;background:#1B2A41;padding:6px 12px!important;position:sticky;top:0;z-index:60;font-size:14px;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.nav>.u1,.nav>details{display:inline-block;vertical-align:top;margin:2px 3px!important;position:relative}
.nav summary,.nav .u1>a{display:block;list-style:none;cursor:pointer;color:#fff!important;font-weight:700;font-size:14px;padding:8px 12px;border-radius:8px;background:transparent;text-decoration:none;white-space:nowrap}
.nav summary::-webkit-details-marker{display:none}.nav summary:after{content:' \\25BE';font-size:11px}
.nav summary:hover,.nav .u1>a:hover{background:rgba(255,255,255,.14)}.nav details[open]>summary{background:#E8590C}
.nav>details>.sub{position:absolute;top:100%;inset-inline-start:0;min-width:230px;max-height:70vh;overflow:auto;background:#FFF4E8;border-radius:10px;padding:6px 10px;box-shadow:0 8px 24px rgba(0,0,0,.3);z-index:70}
.nav .sub a,.nav .sub .h{display:block;padding:8px 6px;font-size:14px}.nav .sub a{color:#1B2A41!important;text-decoration:none;border-bottom:1px solid #f2d9bf;font-weight:600}.nav .sub .h{color:#E8590C;font-weight:800}
.nav .sub details{margin:4px 0}.nav .sub details summary{background:#fff;color:#E8590C!important;border:1px solid #E8590C;font-size:14px;padding:7px 10px}.nav .sub details[open]>summary{background:#E8590C;color:#fff!important}.nav .sub details .sub{background:#fff;position:static;box-shadow:none;max-height:none;padding:4px 8px}.nav .sub a:last-child{border-bottom:0}
summary a{display:inline!important;padding:0!important;border:0!important;color:inherit!important;font-weight:inherit!important;background:none!important;text-decoration:none!important;white-space:normal}
a.tl{color:#1B2A41!important;text-decoration:underline dotted #E8590C;font-weight:700}
@media(max-width:899px){.nav{overflow-x:auto;white-space:nowrap;padding:3px 4px!important;-webkit-overflow-scrolling:touch;scrollbar-width:none}.nav::-webkit-scrollbar{display:none}.nav>.u1,.nav>details{margin:1px 0!important}.nav summary,.nav .u1>a{font-size:14px;padding:11px 7px}.nav summary:after{font-size:9px}.nav{padding:3px 2px!important}.nav>.u1,.nav>details{margin:1px 0!important}.nav>details>.sub{position:fixed;top:48px;left:0;right:0;min-width:0;max-height:62vh;border-radius:0 0 12px 12px;white-space:normal;z-index:95}.nav summary:after{content:' \\25BE'}}@media(min-width:900px){.page_body .centered{padding-top:8px!important}article.post-outer-container{padding-top:6px!important}.post-body.entry-content{margin-top:0!important}}</style>"""
def build(lang,out,lg=None):
    d=posixpath.dirname(out) or '.'
    def L(t,anchor=''): return posixpath.relpath(t,d)+anchor
    ar=lang=='ar'
    P={'matches':'p/matches.html','res':'p/results.html','st':'p/standings.html','comp':'p/competitions-2026-27.html','teams':'p/teams.html','clubs':'p/clubs.html','courts':'p/courts.html','mv':'p/match-venues.html','home':'p/basketball-egypt.html','reg':'p/register.html','rent':'p/rent-academies.html','players':'p/players.html','tour':'p/tournaments.html','ref':'p/referees-admins.html','coach':'p/coaches.html','contact':'p/contact.html','venue':'p/register-venue.html','getback':'p/get-back-into-basketball.html','opps':'p/opportunities.html','venues':'p/venues.html','learn':'p/learn.html','safety':'p/safety.html','alex':'alex/p/_9.html','alexteams':'alex/p/_4.html'} if ar else {'matches':'en/p/en-matches.html','res':'en/p/en-results.html','st':'en/p/en-standings.html','comp':'en/p/en-competitions.html','learn':'en/p/en-learn.html','safety':'en/p/en-safety.html','teams':'en/p/en-teams.html','clubs':'en/p/en-clubs.html','courts':'en/p/en-courts.html','mv':'en/p/en-match-venues.html','home':'en/p/en.html','reg':'en/p/en-register.html','rent':'en/p/en-rent-academies.html','players':'en/p/en-players.html','tour':'en/p/en-competitions.html','ref':'en/p/en-referees.html','coach':'en/p/en-coaches.html','contact':'en/p/en-contact.html','venue':'en/p/en-register-venue.html','getback':'en/p/en-get-back-into-basketball.html','opps':'en/p/en-opportunities.html','venues':'en/p/en-venues.html','alex':'alex-en/p/alexandria-home.html','alexteams':'alex-en/p/teams.html'}
    def a(k,t,anc=''): return "<a href='%s'>%s</a>"%(L(P[k],anc),t)
    def aa(path,t): return "<a href='%s'>%s</a>"%(L(path),t)
    def det(t,inner,cls='sub'): return "<details><summary>%s</summary><div class='%s'>%s</div></details>"%(t,cls,inner)
    def u1(x): return "<div class='u1'>%s</div>"%x
    def sec(t,items): return det(t,''.join(items))
    if ar:
        home=u1(aa('index.html','الرئيسية'))
        zn=sec('المناطق',[aa('p/z-cairo.html','القاهرة'),aa('p/z-alexandria.html','الإسكندرية'),aa('p/z-giza.html','الجيزة'),aa('p/z-dakahlia.html','الدقهلية ودمياط'),aa('p/z-sharqia.html','الشرقية'),aa('p/z-beheira.html','البحيرة'),aa('p/z-kfs.html','كفرالشيخ'),aa('p/z-portsaid.html','بورسعيد'),aa('p/z-suez-ismailia.html','السويس والإسماعيلية'),aa('p/z-gharbia.html','الغربية'),aa('p/z-assiut.html','أسيوط'),aa('p/z-qlr.html','قنا والأقصر والبحر الأحمر'),aa('p/regions.html','كل المناطق')])
        tr=sec('البطولات',[a('tour','كل البطولات'),a('res','دوري المرتبط','#d-murtabit-men'),a('res','الممتاز ب رجال','#d-premier-b'),a('res','الدرجة الأولى رجال','#d-first-men'),a('res','الدرجة الأولى سيدات','#d-first-women'),aa('p/regions.html','المراحل السنية والمناطق')])
        m=sec('المباريات',[a('matches','المباريات القادمة'),a('res','النتائج'),a('st','الترتيب')])
        cl=sec('الأندية',[a('clubs','كل الأندية'),a('clubs','القاهرة والمحافظات','#cz-0'),a('clubs','الإسكندرية','#cz-1'),a('clubs','كفرالشيخ','#cz-2'),a('clubs','أسيوط','#cz-3'),a('clubs','قنا والأقصر والبحر الأحمر','#cz-4'),a('clubs','أندية الدوريات الوطنية','#cz-5'),a('teams','الفرق'),det('الملاعب والأكاديميات',a('mv','ملاعب المباريات')+a('courts','ملاعب اللعب الحر والإيجار')+a('venues','دليل الملاعب والأكاديميات')+a('rent','الأكاديميات')+a('venue','سجّل ملعبك أو أكاديميتك'))])
        co=sec('المجتمع',[a('coach','المدربين'),aa('p/players.html','اللاعبون'),aa('p/administrators.html','الإداريون'),aa('p/referees.html','الحكام'),aa('p/statisticians.html','الإحصائيين'),aa('p/executives.html','التنفيذيين'),aa('p/making-champions.html','صناعة الأبطال')])
        op=sec('الفرص',[a('opps','فرص وتجارب أداء'),a('getback','رجّع كرة السلة'),det('تعلّم وسلامة',a('learn','تعلّم كرة السلة')+a('safety','سلامة الناشئين والرياضة الآمنة'))])
        hs=sec('التاريخ',[aa('p/basketball-history-egypt.html','تاريخ كرة السلة في مصر'),aa('p/basketball-history.html','تاريخ كرة السلة في العالم'),aa('p/basketball-champions.html','أبطال كرة السلة'),aa('p/afrobasket-champions.html','أبطال أفروباسكت'),aa('p/basketball-olympic-champions.html','أبطال الأولمبياد'),aa('p/basketball-world-cup-champions.html','أبطال كأس العالم'),aa('p/basketball-websites.html','دليل المواقع'),aa('p/basketball-research.html','بحث عن كرة السلة')])
        vn=sec('الملاعب',[a('mv','ملاعب المباريات'),a('courts','ملاعب اللعب الحر والإيجار'),a('venues','دليل الملاعب والأكاديميات'),a('rent','الأكاديميات'),a('venue','سجّل ملعبك أو أكاديميتك')])
        ct=u1(a('contact','تواصل معنا'));nw=u1(aa('p/news.html','الأخبار'))
    else:
        home=u1(aa('en/index.html','Home'))
        tr=sec('Tournaments',[a('tour','All tournaments'),a('res','Murtabit League','#d-murtabit-men'),a('res','Premier B, men','#d-premier-b'),a('res','First Division, men','#d-first-men'),a('res','First Division, women','#d-first-women'),aa('en/p/en-regions.html','Youth age groups and regions')])
        m=sec('Matches',[a('matches','Upcoming matches'),a('res','Results'),a('st','Standings')])
        cl=sec('Clubs',[a('clubs','Clubs'),a('teams','Teams'),det('Venues and academies',a('mv','Match venues')+a('courts','Courts to play and rent')+a('venues','Venues and academies guide')+a('rent','Academies')+a('venue','Register your court or academy'))])
        co=sec('Community',[a('coach','Coaches'),a('ref','Referees and officials'),aa('en/p/en-making-champions.html','Making Champions')])
        op=sec('Opportunities',[a('opps','Opportunities and trials'),a('getback','Get back into basketball'),det('Learn and safety',a('learn','Learn basketball')+a('safety','Youth safety and safe sport'))])
        ct=u1(a('contact','Contact us'));nw=u1(a('home','News'));hs='';vn=''
    JS="<script>(function(){var n=document.querySelector('.nav');if(!n)return;var ds=n.querySelectorAll(':scope>details');ds.forEach(function(d){d.addEventListener('toggle',function(){if(d.open){ds.forEach(function(o){if(o!==d)o.open=false});var s=d.querySelector(':scope>.sub');if(s&&innerWidth<900)s.style.top=n.getBoundingClientRect().bottom+'px'}})});document.addEventListener('click',function(e){if(!n.contains(e.target))ds.forEach(function(o){o.open=false})})})();</script>"
    if lg is None: lg=L('en/index.html' if ar else 'index.html')
    lgl=u1("<a class='lgx' href='%s' hreflang='%s'>%s</a>"%(lg,'en' if ar else 'ar','English' if ar else 'العربية'))
    return CSS+"<div class='navbox'><div class='nav' dir='%s'>%s%s%s%s%s%s%s%s%s%s%s%s</div>%s</div>"%('rtl' if ar else 'ltr',home,nw,(zn if ar else ''),tr,m,cl,vn,hs,co,op,ct,lgl,JS)
def find_nav(s):
    i=s.find("<div class='navbox'")
    if i<0: i=s.find("<div class='nav'")
    if i<0: return None
    depth=0
    for m in re.finditer(r'<(/?)div\b[^>]*>',s[i:]):
        depth+=-1 if m.group(1) else 1
        if depth==0: return i,i+m.end()
for dp,dn,fn in os.walk(ROOT):
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); out=os.path.relpath(p,ROOT)
        s=open(p,encoding='utf8').read()
        s=re.sub(r"<style data-nav='u'>.*?</style>",'',s,flags=re.S)
        r=find_nav(s)
        if not r: print('nonav',out); continue
        lang='en' if top(out) in ('en','alex-en') else 'ar'
        lg=None
        fm=re.search(r'<p[^>]*>\s*<a href=["\']([^"\']+)["\']>🌐 (?:الإنجليزية|Arabic|العربية|English)</a>\s*</p>',s)
        if fm:
            lg=fm.group(1); s=s[:fm.start()]+s[fm.end():]
            r=find_nav(s)
        else:
            om=re.search(r"<a class='lgx' href='([^']+)'",s[r[0]:r[1]])
            if om: lg=om.group(1)
        s=s[:r[0]]+build(lang,out,lg)+s[r[1]:]
        open(p,'w',encoding='utf8').write(s)
