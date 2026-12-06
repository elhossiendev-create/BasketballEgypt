# -*- coding: utf-8 -*-
# English names layer, DB-driven (owner approved 2026-12-01). Table names_en(kind,id,name_en,status,src). Idempotent: rebuilt each run, owner-confirmed rows (status 'confirmed') are never overwritten.
# status: real (name_en already in DB) | dict (en_names dictionary/pattern) | sure (en_names_ext.SURE) | translit (literal transliteration, needs review)
import sqlite3,re,en_names,en_names_ext,en_fix
N=en_names.N
db=sqlite3.connect('/tmp/central/multi_v3.db');c=db.cursor()
c.execute("create table if not exists names_en_v1 as select * from names_en") if c.execute("select 1 from sqlite_master where name='names_en'").fetchone() and not c.execute("select 1 from sqlite_master where name='names_en_v1'").fetchone() else None
c.execute("create table if not exists names_en(kind text,id integer,name_ar text,name_en text,status text,src text,primary key(kind,id))")
CH={'ا':'a','أ':'a','إ':'e','آ':'a','ب':'b','ت':'t','ث':'th','ج':'g','ح':'h','خ':'kh','د':'d','ذ':'z','ر':'r','ز':'z','س':'s','ش':'sh','ص':'s','ض':'d','ط':'t','ظ':'z','ع':'a','غ':'gh','ف':'f','ق':'q','ك':'k','ل':'l','م':'m','ن':'n','ه':'h','ة':'a','و':'o','ي':'i','ى':'a','ئ':'e','ؤ':'o','ء':''}
W={'نادي':'Club','مركز':'Center','شباب':'Youth','ش':'Youth Center','م':'','بنها':'Benha','المنصورة':'Mansoura','دمياط':'Damietta','السويس':'Suez','الإسماعيلية':'Ismailia','الاسماعيلية':'Ismailia','أسيوط':'Assiut','اسيوط':'Assiut','سوهاج':'Sohag','الغردقة':'Hurghada','الأقصر':'Luxor','قنا':'Qena','أسوان':'Aswan','المنيا':'Minya','بني':'Beni','سويف':'Suef','الشرقية':'Sharqia','الغربية':'Gharbia','البحيرة':'Beheira','الإسكندرية':'Alexandria','السكندري':'Alexandria','القاهرة':'Cairo','الجيزة':'Giza','بورسعيد':'Port Said','دسوق':'Desouk','طنطا':'Tanta','المحلة':'Mahalla','بلدية':'Baladeyet','الرياضات':'Sports','البحرية':'Marine','ترسانة':'Tersana','غزل':'Ghazl','هيئة':'Authority','قناة':'Canal','المدينة':'City','للتنمية':'for Development','الشبابية':'Youth','منتخب':'Select','الرياضي':'Sporting','الأهلي':'Ahly','المصري':'Masry','للتنس':'Tennis','اليخت':'Yacht','والمعادي':'and Maadi','قضاة':'Judges','مصر':'Egypt','حرس':'Guard','الحدود':'Border','الجونة':'El Gouna','بترول':'Petrol','ألومنيوم':'Aluminium','نجع':'Nag','حمادي':'Hammadi'}
def tl_word(w):
    w=re.sub(r'[\u064B-\u065F]','',w)
    if w in W: return W[w]
    pre=''
    if w.startswith('ال') and len(w)>3: pre='El '; w=w[2:]
    out='';prev=''
    for ch in w:
        l=CH.get(ch,ch)
        if prev and prev not in 'aeiou' and l and l[0] not in 'aeiou' and len(out)>0 and l not in ('h',) and False: out+='a'
        out+=l;prev=l[-1:] if l else prev
    # insert 'a' between consonant clusters (3+ consonants)
    out=re.sub(r'([^aeiou ]{3})',lambda m:m.group(1)[:2]+'a'+m.group(1)[2:],out)
    return pre+out.capitalize()
def translit(s):
    s=re.sub(r'\(.*?\)',lambda m:m.group(0),s)
    return re.sub(r'\s+',' ',' '.join(x for x in (tl_word(w) for w in s.split()) if x)).strip()
SURE=en_names_ext.SURE
def one(kind,ar,real):
    if real: return real,'real','db'
    n=N(ar)
    if ar in SURE: return SURE[ar],'sure','ext'
    f0={'club':en_names.team,'team':en_names.team,'venue':en_names.venue,'tournament':en_names.tournament}[kind]
    r0=f0(ar)
    if r0: return r0,'dict','en_names'
    fx=en_fix.fix(kind,ar)
    if fx: return fx[0],fx[1],'en_fix'
    if ar in en_names_ext.UNSURE: return re.sub(r'\s*\(\?\)','',en_names_ext.UNSURE[ar]).split('/')[-1].strip(),'translit','ext-unsure'
    f={'club':en_names.team,'team':en_names.team,'venue':en_names.venue,'tournament':en_names.tournament}[kind]
    r=f(ar)
    if r: return r,'dict','en_names'
    return translit(ar),'translit','literal'
def put(kind,i,ar,en,st,src):
    en=re.sub(r'\bOlympi\b','Olympic',re.sub(r'\s*\(([ABCD])\)\s*$',r' \1',en))
    r=c.execute("select status from names_en where kind=? and id=?",(kind,i)).fetchone()
    if r and r[0]=='confirmed': return
    c.execute("insert or replace into names_en values(?,?,?,?,?,?)",(kind,i,ar,en,st,src))
cnt={}
for i,ar,en in c.execute("select id,name_ar,name_en from clubs").fetchall():
    put('club',i,ar,*one('club',ar,en))
club_en={i:(e) for i,e in c.execute("select id,name_en from names_en where kind='club'")}
club_st={i:e for i,e in c.execute("select id,status from names_en where kind='club'")}
for i,cid,lab,ar,en in c.execute("select id,club_id,squad_label,name_ar,name_en from teams").fetchall():
    if en: put('team',i,ar,en,'real','db');continue
    b,st,src=one('team',ar,None)
    if st in ('dict','sure'): put('team',i,ar,b,st,src);continue
    b=club_en.get(cid) or b
    L=en_fix.label(lab) if lab else None
    if lab and not L:
        m=re.match(r'^(ناشئين|ناشئات) تحت (\d+)',lab)
        L=('U%s %s'%(m.group(2),'Boys' if m.group(1)=='ناشئين' else 'Girls')) if m else translit(lab)
    put('team',i,ar,(b+' '+L).strip() if L else b,(club_st.get(cid) if cid in club_st and cid else st),'club+label')
for i,ar in c.execute("select id,name_ar from venues").fetchall(): put('venue',i,ar,*one('venue',ar,None))
for i,ar,en in c.execute("select id,name_ar,name_en from tournaments").fetchall(): put('tournament',i,ar,*one('tournament',ar,en))
db.commit()
for k,st,n in c.execute("select kind,status,count(*) from names_en group by 1,2"): print(k,st,n)
rows=c.execute("select kind,id,name_ar,name_en from names_en where status='translit' order by kind,name_ar").fetchall()
open('/tmp/en-names-review.txt','w',encoding='utf8').write('أسماء ترجمتها حرفية وتحتاج مراجعة (النوع | العربي | الإنجليزي المقترح)\n'+'\n'.join('%s | %s | %s'%(k,a,e) for k,i,a,e in rows)+'\n')
print(len(rows))
