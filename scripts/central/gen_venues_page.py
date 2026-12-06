"""Generate p/match-venues.html from DB venue_places (run venues_build.py first). usage: gen_venues_page.py ROOT  (writes p/match-venues.html and en/p/en-match-venues.html)"""
import re,sqlite3,sys,html,collections
ROOT=sys.argv[1].rstrip('/')
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
rows=c.execute("select * from venue_places order by gov,area is null,area,name_ar").fetchall()
NA='غير متاح';E=html.escape
ORDER=['القاهرة','الجيزة','القليوبية','الإسكندرية','الشرقية','البحيرة','بورسعيد']
g=collections.defaultdict(lambda:collections.defaultdict(list))
for r in rows:g[r['gov'] or NA][r['area'] or NA].append(r)
tot=len(rows);withmap=sum(1 for r in rows if r['map_url'])

GEN={'القاهرة':'Cairo','الجيزة':'Giza','القليوبية':'Qalyubia','الإسكندرية':'Alexandria','الشرقية':'Sharqia','البحيرة':'Beheira','بورسعيد':'Port Said'}
def build(lang):
    en=lang=='en'
    NAx='N/A' if en else NA
    def row(r):
        n=E(r['name_ar'])
        if r['courts'] and r['courts']>1:n+=f" <small>({r['courts']} courts)</small>" if en else f" <small>({r['courts']} ملاعب)</small>"
        loc=f'<a href="{E(r["map_url"])}" target="_blank" rel="noopener" style="color:#E8590C!important;font-weight:800">📍 {"Map" if en else "الخريطة"}</a>' if r['map_url'] else NAx
        rent=E(r['rental']) if r['rental'] else NAx
        return f'<tr><td>{n}</td><td>{loc}</td><td>{rent}</td></tr>'
    def area_block(a,rs):
        t=''.join(row(r) for r in rs)
        h=('<th>Venue</th><th>Location</th><th>Rental available</th>' if en else '<th>الملعب</th><th>الموقع</th><th>إمكانية الإيجار</th>')
        return f'<details class="grp dt"><summary><span>{E(NAx if a==NA else a)}</span><span>{len(rs)}</span></summary><div class="gin"><div class="tw"><table class="vn"><tr>{h}</tr>{t}</table></div></div></details>'
    out=''
    for gv in sorted(g,key=lambda x:(ORDER.index(x) if x in ORDER else 99,x)):
        areas=g[gv];n=sum(len(v) for v in areas.values())
        inner=''.join(area_block(a,areas[a]) for a in sorted(areas,key=lambda a:(a==NA,a)))
        out+=f'<details class="grp"><summary><span>{E(GEN.get(gv,gv) if en else gv)}</span><span>{n}</span></summary><div class="gin">{inner}</div></details>'
    if en:
        body=('<div dir="ltr" style="text-align:left"><p><a href="../../p/match-venues.html">🌐 Arabic</a></p><div style="border-radius:16px;background:#FFF4E8;padding:20px 18px"><h2 style="color:#1B2A41;font-size:26px;line-height:1.4">📍 Match venues</h2>'
        f'<p style="font-size:17px;line-height:1.9">Every venue where matches on this site were played, grouped by governorate and then area. Venues: {tot}, of which {withmap} have a map location. Anything not recorded shows "N/A". Venue and area names are shown as recorded in Arabic.</p></div>')
        tail='<p style="text-align:center;color:#1B2A41;margin-top:14px">Know a venue location or rental details? <a href="en-contact.html" style="color:#E8590C!important;font-weight:800">Contact us</a></p></div>'
        src,self_,oth='en/p/en-courts.html','/en/p/en-match-venues.html','/p/match-venues.html'
        T=('Basketball courts in Egypt and where to find them','Match venues in Egypt','Basketball courts in Egypt: locations and map','Match venues in Egypt: locations and map')
        D=('Locations of basketball courts and halls in Egypt on the map, with the venue name and city.','Venues of basketball matches in Egypt by governorate and area, with map location and rental availability.')
    else:
        body=('<div dir="rtl" style="text-align:right"><p><a href="../en/p/en-match-venues.html">🌐 الإنجليزية</a></p><div style="border-radius:16px;background:#FFF4E8;padding:20px 18px"><h2 style="color:#1B2A41;font-size:26px;line-height:1.4">📍 ملاعب المباريات</h2>'
        f'<p style="font-size:17px;line-height:1.9">كل الملاعب اللي اتلعب فيها مباريات على الموقع، مرتبة بالمحافظة ثم المنطقة. عدد الملاعب: {tot}، ومنها {withmap} ليها موقع على الخريطة. أي معلومة مش مسجلة بتظهر "{NA}".</p></div>')
        tail='<p style="text-align:center;color:#1B2A41;margin-top:14px">عندك معلومة عن ملعب (موقع أو إيجار)؟ <a href="contact.html" style="color:#E8590C!important;font-weight:800">كلمنا</a></p></div>'
        src,self_,oth='p/courts.html','/p/match-venues.html','/en/p/en-match-venues.html'
        T=('ملاعب كرة السلة في مصر وأماكنها','ملاعب المباريات في مصر','ملاعب كرة السلة في مصر: المواقع والخريطة','ملاعب المباريات في مصر: المواقع والخريطة')
        D=('مواقع ملاعب وصالات كرة السلة في مصر على الخريطة، مع اسم الملعب والمدينة.','ملاعب مباريات كرة السلة في مصر حسب المحافظة والمنطقة، مع الموقع على الخريطة وإمكانية الإيجار.')
    body+='<style>table.vn td,table.vn th{white-space:normal!important}table.vn{width:100%}</style>'+out+tail
    s=open(ROOT+'/'+src,encoding='utf8').read()
    a=s.index('<div dir="'+('ltr' if en else 'rtl')+'" style=')
    b=s.index("<div class='post-bottom'>");b=s.rindex('</div>',0,b)
    s=s[:a]+body+'\n'+s[b:]
    for x,y in zip(T[:1]+T[2:3]+D[:1],T[1:2]+T[3:4]+D[1:]):s=s.replace(x,y)
    old='/en/p/en-courts.html' if en else '/p/courts.html'
    s=s.replace('https://egybasketball.com'+old,'https://egybasketball.com'+self_)
    s=s.replace('https://egybasketball.com'+('/p/courts.html' if en else '/en/p/en-courts.html'),'https://egybasketball.com'+oth)
    cs=open(ROOT+'/p/c-u16-boys.html',encoding='utf8').read()
    m=re.search(r"<style data-acc='1'>.*?</style>",cs,re.S)
    if m:s=s.replace('</head>',m.group(0)+'</head>',1)
    open(ROOT+('/en/p/en-match-venues.html' if en else '/p/match-venues.html'),'w',encoding='utf8').write(s)
build('ar');build('en');print('ok',tot,withmap)
