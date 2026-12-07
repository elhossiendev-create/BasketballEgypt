# -*- coding: utf-8 -*-
# 1) For every en/p/X.html with an Arabic counterpart p/X.html: make both heads
#    carry hreflang ar / en / x-default pointing at each other (idempotent).
# 2) Add eventAttendanceMode (OfflineEventAttendanceMode) to SportsEvent blocks
#    that lack it (Search Console recommendation, owner approved 2026-12-07).
import glob,os,re,json,sys
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
B='https://egybasketball.com'
def set_links(h,ar,en):
    want=[('ar',ar),('en',en),('x-default',ar)]
    for code,url in want:
        tag='<link rel="alternate" hreflang="%s" href="%s">'%(code,url)
        pat=r'<link[^>]*hreflang=["\']%s["\'][^>]*>'%code
        if re.search(pat,h): h=re.sub(pat,tag,h,count=1)
        else:
            m=re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*>',h)
            h=h[:m.end()]+tag+h[m.end():] if m else h
    return h
n=0
for f in glob.glob(ROOT+'/en/p/*.html'):
    base=os.path.basename(f); ar=ROOT+'/p/'+base
    if not os.path.exists(ar): continue
    en_url=B+'/en/p/'+base; ar_url=B+'/p/'+base
    eh=open(f,encoding='utf-8').read(); ah=open(ar,encoding='utf-8').read()
    eh2=set_links(eh,ar_url,en_url); ah2=set_links(ah,ar_url,en_url)
    if eh2!=eh: open(f,'w',encoding='utf-8').write(eh2)
    if ah2!=ah: open(ar,'w',encoding='utf-8').write(ah2)
    n+=1
print('pairs synced',n)
fixed=0
for f in glob.glob(ROOT+'/**/*.html',recursive=True):
    h=open(f,encoding='utf-8').read()
    if 'SportsEvent' not in h or 'eventAttendanceMode' in h: continue
    def rep(m):
        try: d=json.loads(m.group(2))
        except Exception: return m.group(0)
        def walk(o):
            if isinstance(o,dict):
                if o.get('@type') in ('SportsEvent','Event') and 'eventAttendanceMode' not in o:
                    o['eventAttendanceMode']='https://schema.org/OfflineEventAttendanceMode'
                for v in o.values(): walk(v)
            elif isinstance(o,list):
                for v in o: walk(v)
        walk(d)
        return m.group(1)+json.dumps(d,ensure_ascii=False)+m.group(3)
    h2=re.sub(r'(<script[^>]*application/ld\+json[^>]*>)(.*?)(</script>)',rep,h,flags=re.S)
    if h2!=h: open(f,'w',encoding='utf-8').write(h2); fixed+=1
print('pages with eventAttendanceMode added',fixed)
