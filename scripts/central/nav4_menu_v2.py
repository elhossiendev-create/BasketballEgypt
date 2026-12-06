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
@media(max-width:899px){.navbox .bar{display:block;position:fixed;top:0;left:0;right:0;z-index:80;background:#1B2A41;color:#fff;font-weight:800;font-size:15px;padding:10px 14px;cursor:pointer;border-bottom:3px solid #E8590C}
.navbox .ov{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:90}.mnc:checked~.ov{display:block}
.nav{position:fixed;top:0;bottom:0;inset-inline-start:0;width:max-content;min-width:190px;max-width:78vw;overflow:auto;z-index:100;transform:translateX(-105%);transition:transform .2s;padding:12px!important;box-shadow:none}
html,body{overflow-x:clip}body{padding-top:50px!important}.nav{visibility:hidden}.mnc:checked~.nav{visibility:visible}html[dir=rtl] .nav{left:auto!important;right:0!important;inset-inline:auto!important;transform:translateX(105%)}
.mnc:checked~.nav{transform:none!important;box-shadow:0 0 30px rgba(0,0,0,.5)}
.nav>.u1,.nav>details{display:block;margin:4px 0!important}.nav summary,.nav .u1>a{font-size:16px;padding:11px 12px;background:rgba(255,255,255,.1)}
.nav>details>.sub{position:static;max-height:none;box-shadow:none;border-radius:0 0 10px 10px}
.nav summary{background:#E8590C!important;border-radius:8px;display:flex!important;justify-content:space-between;align-items:center}.nav summary:after{content:'\\25BE'!important;font-size:14px;transition:transform .15s}.nav details[open]>summary:after{transform:rotate(180deg)}.nav details[open]>summary{border-radius:8px 8px 0 0}.nav details{margin:8px 0!important}.nav .sub details summary{background:#fff!important;border-radius:6px}.nav .sub details[open]>summary{background:#E8590C!important}}</style>"""
def build(lang,out):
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
        m=sec('المباريات',[a('matches','المباريات القادمة'),a('res','النتائج'),a('st','الترتيب')])
        tr=det(a('tour','البطولات'),a('res','دوري المرتبط','#d-murtabit-men')+a('res','الممتاز ب رجال','#d-premier-b')+a('res','الدرجة الأولى رجال','#d-first-men')+a('res','الدرجة الأولى سيدات','#d-first-women')+aa('p/regions.html','المراحل السنية والمناطق')+a('tour','كل البطولات'))
        cl=sec('الأندية والفرق',[a('clubs','الأندية'),a('teams','الفرق')])
        co=sec('المجتمع',[a('coach','المدربين'),a('ref','الحكام والإداريين')])
        vn=sec('الملاعب والأكاديميات',[a('mv','ملاعب المباريات'),a('courts','ملاعب اللعب الحر والإيجار'),a('venues','دليل الملاعب والأكاديميات'),a('rent','الأكاديميات'),a('venue','سجّل ملعبك أو أكاديميتك')])
        op=sec('فرص',[a('opps','فرص وتجارب أداء'),a('getback','رجّع كرة السلة')])
        lr=sec('تعلّم وسلامة',[a('learn','تعلّم كرة السلة'),a('safety','سلامة الناشئين والرياضة الآمنة')])
        nw=det(a('home','الأخبار'),a('home','كل الأخبار')+a('contact','اتصل بنا'))
    else:
        home=u1(aa('en/index.html','Home'))
        m=sec('Matches',[a('matches','Upcoming matches'),a('res','Results'),a('st','Standings')])
        tr=det(a('tour','Tournaments'),a('res','Murtabit League','#d-murtabit-men')+a('res','Premier B, men','#d-premier-b')+a('res','First Division, men','#d-first-men')+a('res','First Division, women','#d-first-women')+aa('en/p/en-regions.html','Youth age groups and regions')+a('tour','All tournaments'))
        cl=sec('Clubs and teams',[a('clubs','Clubs'),a('teams','Teams')])
        co=sec('Community',[a('coach','Coaches'),a('ref','Referees and officials')])
        vn=sec('Venues and academies',[a('mv','Match venues'),a('courts','Courts to play and rent'),a('venues','Venues and academies guide'),a('rent','Academies'),a('venue','Register your court or academy')])
        op=sec('Opportunities',[a('opps','Opportunities and trials'),a('getback','Get back into basketball')])
        lr=sec('Learn and safety',[a('learn','Learn basketball'),a('safety','Youth safety and safe sport')])
        nw=det(a('home','News'),a('home','All news')+a('contact','Contact us'))
    return CSS+"<div class='navbox'><input type='checkbox' id='mn' class='mnc' aria-label='menu'><label for='mn' class='bar'>%s</label><label for='mn' class='ov'></label><div class='nav' dir='%s'>%s%s%s%s%s%s%s%s%s</div></div>"%('\u2630 القائمة' if ar else '\u2630 Menu','rtl' if ar else 'ltr',home,m,tr,cl,co,vn,op,lr,nw)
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
        s=s[:r[0]]+build(lang,out)+s[r[1]:]
        open(p,'w',encoding='utf8').write(s)
