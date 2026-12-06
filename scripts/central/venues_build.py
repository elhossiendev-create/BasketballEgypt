"""Build the unified venues list (venue_places + venue_alias) from DB venues + club location tables on club pages + Giza match pages.
Idempotent. Manual fields (area, map_url, rental, rental_source, notes) are only filled when empty, so later additions stay.
usage: venues_build.py ROOT"""
import re,glob,json,sqlite3,sys,collections,datetime
ROOT=sys.argv[1].rstrip('/')
DB='/tmp/central/multi_v3.db'
def strip_h(s):return re.sub(r'\s+',' ',re.sub('<[^>]+>','',s)).strip()
def norm(s,keep_paren=False):
    if 'كلوب وان' in s: keep_paren=True  # flagged candidate, not auto-merged with plain ريباوند
    s=s.replace('م.ش.','مركز شباب ').replace('م.ش ','مركز شباب ').replace('م ش ','مركز شباب ')
    s=re.sub(r'\s*-\s*ملعب\s*\d+','',s)
    if not keep_paren:s=re.sub(r'\(.*?\)',' ',s)
    s=re.sub(r'[()،,.]',' ',s)
    for a,b in(('أ','ا'),('إ','ا'),('ى','ي'),('ة','ه'),('ؤ','و'),('ئ','ي')):s=s.replace(a,b)
    s=re.sub(r'\bنادي\b|\bالنادي\b|\bالرياضي\b|\bالاجتماعي\b|\bالرياضيه\b','',s)
    return ' '.join(w[2:] if w.startswith('ال') and len(w)>3 else w for w in s.split())
GOVS=['القاهرة','الجيزة','القليوبية','الإسكندرية','الشرقية','البحيرة','بورسعيد']
def split_area(a):
    a=a.strip();parts=[p.strip() for p in a.split('،')]
    if parts[-1] in GOVS:
        return parts[-1],(parts[0] if len(parts)>1 else None)
    return None,a   # e.g. القاهرة الجديدة (no governorate in source)
c=sqlite3.connect(DB);c.row_factory=sqlite3.Row
c.executescript('''create table if not exists venue_places(id integer primary key,key text unique,name_ar text not null,gov text,area text,map_url text,location_source text,rental text,rental_source text,notes text,kind text,courts integer,updated_at text);
create table if not exists venue_alias(alias text,place_id integer,venue_id integer,source text,unique(alias,place_id,venue_id));''')
for col,ddl in (('rental_status',"text not null default 'unverified'"),('rental_verified_at','text'),('verified_at','text'),('address','text'),('address_source','text'),('area_source','text')):
    if col not in [r[1] for r in c.execute('pragma table_info(venue_places)')]:c.execute('alter table venue_places add column %s %s'%(col,ddl))
now=datetime.datetime.now().isoformat(timespec='seconds')
# club locations from club pages
L=[]
for f in sorted(glob.glob(ROOT+'/p/club-*.html')):
    s=open(f,encoding='utf8').read();pg=f.split('/')[-1]
    for t in re.findall(r'<table.*?</table>',s,re.S):
        rs=re.findall(r'<tr.*?</tr>',t,re.S)
        h=[strip_h(x) for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',rs[0],re.S)]
        if h[:3]==['الموقع','المنطقة','الخريطة']:
            for r in rs[1:]:
                cc=[strip_h(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
                mp=(re.findall(r'href="([^"]+)"',r) or [''])[0]
                g,a=split_area(cc[1]);L.append({'name':cc[0],'gov':g,'area':a,'map':mp,'src':'https://egybasketball.com/p/'+pg})
places={}  # key -> dict
def getp(key,name,gov,kind):
    if key not in places:places[key]={'name':name,'gov':gov,'kind':kind,'area':None,'map':None,'locsrc':None,'courts':0,'aliases':[], 'notes':[]}
    return places[key]
V=c.execute("select v.id,v.name_ar,r.name_ar gov,v.map_url from venues v join regions r on r.id=v.region_id where v.name_ar!='يُعلن لاحقاً' order by v.id").fetchall()
for v in V:
    n=v['name_ar'];mm=re.search(r'ملعب\s*(\d+)',n)
    base=re.sub(r'\s*-\s*ملعب\s*\d+','',n).strip()
    key=v['gov']+'|'+norm(base)
    p=getp(key,base,v['gov'],'venue')
    if mm:p['courts']=max(p['courts'],int(mm.group(1)))
    p['aliases'].append((n,v['id'],'DB venues'))
    if v['map_url'] and not p['map']:p['map']=v['map_url'];p['locsrc']='خريطة مسجلة في قاعدة البيانات للملعب'
# Giza academy courts map (source: Giza match pages)
GZ_MAP=None
for f in glob.glob(ROOT+'/p/matches-gz-*.html'):
    s=open(f,encoding='utf8').read()
    m=re.search(r'ملعب 1.*?href="(https://maps[^"]+)"',s,re.S)
    if m:GZ_MAP=(m.group(1),'https://egybasketball.com/p/'+f.split('/')[-1]);break
if GZ_MAP and 'الجيزة|'+norm('صيد الدقي') in places:
    p=places['الجيزة|'+norm('صيد الدقي')]
    if not p['map']:p['map']=GZ_MAP[0];p['locsrc']='صفحات مباريات الجيزة (ملاعب أكاديمية صيد الدقي)';p['notes'].append('الرابط من صفحات مباريات الجيزة؛ الاسم هناك "ملاعب أكاديمية صيد الدقي"')
# attach / add club locations
mapidx={p['map']:k for k,p in places.items() if p['map']}
unmatched=[]
for l in L:
    nk=norm(l['name']);nk2=nk;gov=l['gov']
    cands=[k for k,p in places.items() if p['kind']=='venue' and (gov is None or p['gov']==gov or True)]
    hit=None
    # exact name key within same governorate (gov from DB region; club source gov defaults to Cairo when missing)
    lg=gov or 'القاهرة'
    ex=[k for k,p in places.items() if p['kind']=='venue' and p['gov']==lg and k.split('|',1)[1] in (nk,nk2)]
    if not ex:
        ex=[k for k,p in places.items() if p['kind']=='venue' and p['gov']==lg and nk.endswith(k.split('|',1)[1]) and len(k.split('|',1)[1].split())==1 and len(nk.split())==2]
    if not ex and l['map'] in mapidx:ex=[mapidx[l['map']]]
    if len(ex)==1:hit=ex[0]
    if hit:
        p=places[hit]
        if not p['area'] and l['area']:p['area']=l['area']
        if l['gov'] and p['gov']!=l['gov']:p['notes'].append('محافظة المصدر: '+l['gov'])
        if not p['map'] and l['map']:p['map']=l['map'];p['locsrc']=l['src']+' (مطابقة اسم)'
        elif not p['locsrc'] and l['map']:p['locsrc']=l['src']
        if l['area'] and p['area']==l['area'] and 'area_src' not in p:p['area_src']=l['src']
        p['aliases'].append((l['name'],None,l['src']))
    else:unmatched.append(l)
# group by mapurl for venue places w/o area: take area from club having same map
for k,p in places.items():
    if p['kind']=='venue' and not p['area'] and p['map']:
        for l in L:
            if l['map']==p['map'] and l['area']:p['area']=l['area'];p['area_src']=l['src'];break
for l in unmatched:
    # same governorate-scoped key, one place per club location
    gov=l['gov'] or 'القاهرة';key=gov+'|club:'+norm(l['name'],True)
    p=getp(key,l['name'],gov,'club')
    p['area']=l['area'];p['map']=l['map'];p['locsrc']=l['src'];p['area_src']=l['src'];p['aliases'].append((l['name'],None,l['src']))
for k,p in places.items():
    if p['kind']=='venue' and p['area'] and 'area_src' not in p:p['area_src']=p['locsrc']
# manual merges decided by the user (from_key -> into_key); aliases kept, other location recorded in notes
MANUAL_MERGES=[('القاهرة|'+norm('ريباوند'),'القاهرة|'+norm('ريباوند (كلوب وان)'),'قرار المستخدم 2026-11-29: ريباوند (البساتين) وريباوند (كلوب وان، المعادي) نفس الملعب','ريباوند (كلوب وان)'),
 ('القاهرة|'+norm('بتروجيت'),'القاهرة|'+norm('بتروجيت بانوراما اكتوبر'),'قرار المستخدم 2026-11-29: بتروجيت نادي يستأجر ملعب بانوراما أكتوبر وتُكتب مبارياته باسم النادي؛ الاسم محفوظ كـ alias','بتروجيت بانوراما اكتوبر'),
 ('القاهرة|club:بانوراما','القاهرة|'+norm('بتروجيت بانوراما اكتوبر'),'قرار المستخدم 2026-11-29: لا يوجد نادي اسمه بانوراما، هو ملعب بانوراما أكتوبر نفسه؛ صفحة النادي القديمة club-panorama-club محفوظة حتى قراره','بتروجيت بانوراما اكتوبر')]
for fk,tk,why,nm in MANUAL_MERGES:
    if fk in places and tk in places:
        f,t=places[fk],places[tk]
        t['aliases']+=f['aliases']
        if f['map'] and f['map']!=t['map']:t['notes'].append('موقع آخر مسجل لنادي ريباوند (%s): %s'%(f['area'] or '',f['map']))
        t['notes'].append(why);t['name']=nm
        del places[fk]
        c.execute("delete from venue_places where key=?",(fk,))
# write (fill-if-empty for manual fields)
for k,p in places.items():
    row=c.execute("select * from venue_places where key=?",(k,)).fetchone()
    note='؛ '.join(dict.fromkeys(p['notes'])) or None
    if row is None:
        c.execute("insert into venue_places(key,name_ar,gov,area,map_url,location_source,rental,rental_source,notes,kind,courts,updated_at) values(?,?,?,?,?,?,?,?,?,?,?,?)",(k,p['name'],p['gov'],p['area'],p['map'],p['locsrc'] if p['map'] else None,None,None,note,p['kind'],p['courts'] or None,now))
    else:
        upd={}
        if not row['area'] and p['area']:upd['area']=p['area']
        if not row['map_url'] and p['map']:upd['map_url']=p['map'];upd['location_source']=p['locsrc']
        if not row['notes'] and note:upd['notes']=note
        upd['courts']=p['courts'] or row['courts']
        c.execute("update venue_places set "+','.join(k2+'=?' for k2 in upd)+" where id=?",(*upd.values(),row['id']))
    pid=c.execute("select id from venue_places where key=?",(k,)).fetchone()[0]
    for a,vid,src in p['aliases']:
        vid=vid or 0
        c.execute("insert or ignore into venue_alias(alias,place_id,venue_id,source) values(?,?,?,?)",(a,pid,vid,src))
c.commit()
print('places',c.execute("select count(*) from venue_places").fetchone()[0],'aliases',c.execute("select count(*) from venue_alias").fetchone()[0])
print(c.execute("select kind,count(*),sum(map_url is not null),sum(area is not null) from venue_places group by kind").fetchall().__repr__())
