# Server-rendered fallback for the venues / opportunities directories (readable without JS). Real approved items only.
import re,json,sys,html,urllib.request
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
def api(base,path):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(base+path,headers={'User-Agent':'Mozilla/5.0'}),timeout=15)).get('items',[])
    except Exception as e: print('dir_ssr api fail',path,e); return None
TP={'court':'ملعب','academy':'أكاديمية','freeplay':'لعب حر','amateur':'دوري هواة','veterans':'فريق مخضرمين'}
def card(e,ar):
    def r(k,v,ltr=False):
        return '<div><b>%s: </b><span%s>%s</span></div>'%(k,' dir="ltr"' if ltr else '',E(str(v))) if v else ''
    h='<div class="card"><span class="t">%s</span><h3>%s</h3>'%(E(TP.get(e.get('type'),e.get('kind','')) if ar else e.get('type','')),E(e.get('name') or e.get('title') or ''))
    h+=r('العنوان' if ar else 'Address',' - '.join(x for x in [e.get('gov'),e.get('city'),e.get('address')] if x))
    for k,ka,ke in (('sports','الرياضات','Sports'),('ages','الأعمار','Ages'),('schedule','المواعيد','Schedule'),('prices','الأسعار','Prices')): h+=r(ka if ar else ke,e.get(k))
    h+=r('للتواصل' if ar else 'Contact',' | '.join(x for x in [e.get('phone'),e.get('email')] if x),True)
    if e.get('desc'): h+='<div>%s</div>'%E(e['desc'])
    return h+'</div>'
jobs=[('p/venues.html','vl',True,'/api/approved','register-venue.html','لم تضف أي ملاعب أو أكاديميات بعد. سجّل ملعبك أو أكاديميتك مجاناً.'),
      ('en/p/en-venues.html','vl',False,'/api/approved','en-register-venue.html','No venues or academies listed yet. Register yours for free.'),
      ('p/opportunities.html','ol',True,'/api/opp/approved','post-opportunity.html','لا توجد فرص منشورة حالياً. الأندية تقدر تنشر فرصتها مجاناً.'),
      ('en/p/en-opportunities.html','ol',False,'/api/opp/approved','en-post-opportunity.html','No opportunities posted yet. Clubs can post for free.')]
BASE='https://basket-dir.basket-egypt.workers.dev'
n=0
for f,i,ar,path,link,empty in jobs:
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except: continue
    items=api(BASE,path) if path else []
    if items is None: continue
    body=''.join(card(e,ar) for e in items) if items else '<p>%s <a href="%s">%s</a></p>'%(E(empty),link,'سجّل' if ar else 'Register')
    new='<div id="%s"><!--ssr-->%s<!--/ssr-->'%(i,body)
    t=re.sub(r'<div id="%s">(<!--ssr-->.*?<!--/ssr-->|<p>[^<]*</p>)'%i,lambda m:new,s,count=1,flags=re.S)
    if t!=s: open(p,'w',encoding='utf8').write(t);n+=1
print('dir_ssr files',n)
