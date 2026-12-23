# -*- coding: utf-8 -*-
"""English names for venues (owner approved the pattern 19 Dec 2026).
Structural words are translated, place names come from a curated dictionary, the rest is
transliterated by translit_ar. Usage: venue_names_en.py [--write] [--sample N]
"""
import re,sqlite3,sys
sys.path.insert(0,'/tmp/gm/scripts/central')
import translit_ar as T
DB='/tmp/central/multi_v3.db'
WRITE='--write' in sys.argv
N=int(sys.argv[sys.argv.index('--sample')+1]) if '--sample' in sys.argv else 10
STRUCT={'ملعب كرة سلة':'Basketball Court','ملعب':'Court','صالة ألعاب':'Sports Hall','صالة':'Hall',
 'باستاد':'Stadium','ستاد':'Stadium','استاد':'Stadium','م.ش.':'Youth Centre','م.ش':'Youth Centre',
 'م ش':'Youth Centre','مركز شباب':'Youth Centre','نادي':'Club','جامعة':'University','للإيجار':'for Rent',
 'المغطاة':'Indoor','الفرعية':'Secondary','دار ضباط':'Officers Club'}
EXTRA={'التجمع':'El Tagamoa','القطامية':'El Katameya','الاول':'El Awal','الأول':'El Awal','الزهور':'El Zohour',
 'الجزيرة':'Gezira','الدقي':'El Dokki','الصيد':'Seid','نيو جيزة':'New Giza','نيوجيزة':'New Giza',
 'السكة الحديد':'El Sekka El Hadid','الطيران':'El Tayaran','الشرطة':'Police','المصرية للاتصالات':'Telecom Egypt',
 'المنصورة':'Mansoura','دمياط':'Damietta','السويس':'Suez','كفر الزيات':'Kafr El Zayat','غزل المحلة':'Ghazl El Mahalla',
 'هليوبوليس':'Heliopolis','المحور المركزي':'El Mehwar El Markazy','مدينة نصر':'Nasr City','عين شمس':'Ain Shams',
 'برج العرب':'Borg El Arab','الأوليمبي':'Olympic','الاوليمبي':'Olympic','الإمارات':'Emirates','الامارات':'Emirates',
 'يناير':'January','أكتوبر':'October','اكتوبر':'October','مايو':'May','يوليو':'July','الشعب':'El Shaab',
 'الألومنيوم':'Aluminium','الالومنيوم':'Aluminium','التربية والتعليم':'Education','بالمثلث':'El Mothallath',
 'امبروزو':'Ambrazo','النصر':'El Nasr','ماتريكس':'Matrix','القاهرة الدولي':'Cairo International',
 'المركز الأوليمبي بالمعادي':'El Maadi Olympic Centre','المركز الاوليمبي بالمعادي':'El Maadi Olympic Centre',
 'الأمير عبد الله الفيصل':'Prince Abdallah Al Faisal','الامير عبد الله الفيصل':'Prince Abdallah Al Faisal',
 'حسن مصطفى':'Hassan Moustafa','البنك الأهلي':'National Bank of Egypt','البنك الاهلي':'National Bank of Egypt',
 'مصر للتأمين':'Misr Insurance','مصر للتأمين':'Misr Insurance','قناة السويس':'Suez Canal','القناة':'Canal',
 'الأهلي':'Al Ahly','الاهلي':'Al Ahly','الزمالك':'Zamalek','سبورتنج':'Sporting','سموحة':'Smouha',
 'الاتحاد':'El Ittihad','الشمس':'El Shams','الطيران':'El Tayaran','وادي دجلة':'Wadi Degla','شيراتون':'Sheraton',
 'بتروسبورت':'Petro Sport','ريباوند':'Rebound','كلوب وان':'Club One','المشروع القومي للبطل الاولمبي':'National Project for the Olympic Champion',
 'الطلائع':'Talaea','طلائع الجيش':'Talaea El Gaish','الجيش':'El Gaish','القديمة':'Old','المدينة الجامعية':'University City',
 'العمال':'El Ommal','الوقف':'El Waqf','المحلة':'El Mahalla','العبور':'El Obour','العباسية':'El Abbassia'}
T.OFFICIAL.update(EXTRA)
ALL={}
ALL.update(EXTRA); ALL.update(STRUCT)
KEYS=sorted(ALL,key=lambda k:-len(k.split()))
AR=re.compile('[\u0600-\u06FF]')
def en(name):
    s=(name or '').strip()
    if not s: return s
    for k in KEYS:
        s=re.sub('(?<![\u0600-\u06FF])'+re.escape(k)+'(?![\u0600-\u06FF])',' '+ALL[k]+' ',s)
    s=re.sub('[\u0600-\u06FF]+',lambda m:T.translit(m.group(0)),s)
    s=re.sub(r'\s+',' ',s).strip()
    s=re.sub(r'\s+([\)\.\,\-])',r'\1',s)
    s=re.sub(r'\(\s+','(',s)
    s=s.replace("'","")
    for a,b in (('Court Court','Court'),('Hall Hall','Hall'),('Youth Centre Centre','Youth Centre')):
        s=s.replace(a,b)
    return s.strip(' -')
c=sqlite3.connect(DB)
rows=c.execute("select id,name_ar,name_en from venues order by id").fetchall()
chg=[(i,ar,cur,en(ar)) for i,ar,cur in rows if en(ar)!=cur]
print('venues:',len(rows),'changed:',len(chg))
for x in chg[:N]: print(' ',x[0],'|',x[1],'|',x[2],'->',x[3])
if WRITE:
    for i,ar,cur,new in chg:
        c.execute("update venues set name_en=? where id=?",(new,i))
        c.execute("update names_en set name_en=? where name_ar=? and kind='venue'",(new,ar))
    c.commit(); print('written')
