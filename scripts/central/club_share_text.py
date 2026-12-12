# -*- coding: utf-8 -*-
"""Club pages: the WhatsApp share text said "الاهلي - منطقة القاهرة" on every page. Rebuild it from
the page's own club name and its region. Idempotent. Usage: club_share_text.py ROOT"""
import glob, os, re, sqlite3, sys, html, urllib.parse
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
RN={r[0]:r[1] for r in db.execute("select id,name_ar from regions")}
def norm(x):
    x=re.sub(r'\(.*?\)','',x or '')
    x=x.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    return re.sub(r'\s+',' ',x).strip()
by_name={}
for c in db.execute("select name_ar,region_id from clubs"):
    by_name.setdefault(norm(c['name_ar']), c['region_id'])
fixed=0
for f in glob.glob(ROOT+'/p/club-*.html')+glob.glob(ROOT+'/en/p/club-*.html'):
    base=os.path.basename(f)
    s=open(f,encoding='utf-8').read()
    m=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S)
    if not m: continue
    name=re.sub('<[^>]+>','',m.group(1)).strip()
    rid=None
    mm=re.match(r'club-c(\d+)\.html$',base)
    if mm:
        r=db.execute("select region_id from clubs where id=?",(int(mm.group(1)),)).fetchone()
        rid=r[0] if r else None
    else:
        rid=by_name.get(norm(name))
    region=RN.get(rid) if rid else None
    txt=('%s — %s'%(name,region)) if region else name
    if '/en/p/' in f:
        txt=name
    cm=re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)',s)
    url=cm.group(1) if cm else ('https://egybasketball.com/p/'+base)
    new='wa.me/?text='+urllib.parse.quote(txt+'\n'+url, safe='')
    s2=re.sub(r'wa\.me/\?text=[^"\']*', new, s)
    if s2!=s:
        open(f,'w',encoding='utf-8').write(s2); fixed+=1
print('club share text rebuilt on',fixed,'pages')
