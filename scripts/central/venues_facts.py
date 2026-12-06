"""Manual venue facts told by the user (idempotent). Each: name_ar key part, field values, source."""
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
FACTS=[('القاهرة|مركز شباب صقر قريش','available','2026-11-29','Elhossien Mohamed, told by him 2026-11-29'),('القاهرة|كلوب وان','available','2026-11-29','Elhossien Mohamed, told by him 2026-11-29'),('القاهرة|ريباوند كلوب وان','available','2026-11-29','Elhossien Mohamed, told by him 2026-11-29'),('القاهرة|'+'بتروجيت بانوراما اكتوبر','available','2026-11-29','Elhossien Mohamed, told by him 2026-11-29')]
for key,st,dt,src in FACTS:
    r=c.execute("select id,name_ar from venue_places where key like ?",(key.replace('بانوراما اكتوبر','%بانوراما%'),)).fetchall()
    print(key,r)
    if len(r)==1:c.execute("update venue_places set rental_status=?,rental_verified_at=?,rental_source=? where id=?",(st,dt,src,r[0][0]))
c.commit()
# area/address from public sources (only filled when empty)
SAQR=c.execute("select id,area,address from venue_places where name_ar like '%صقر قريش%' and kind='venue'").fetchall()
if len(SAQR)==1 and not SAQR[0][1]:
    c.execute("update venue_places set area='المعادي الجديدة',address='عمارات صقر قريش أمام مكتب بريد صقر قريش (24 صقر قريش)',area_source='https://www.cairo.gov.eg/ar/more/sports/youth-centers/south-youth-centers/?page=2 ; https://www.cairo24.com/1843401',address_source='https://www.cairo.gov.eg/ar/more/sports/youth-centers/south-youth-centers/?page=2 ; https://www.cairo24.com/1843401' where id=?",(SAQR[0][0],))
    print('saqr area/address set')
# venues told by the user that are not in the DB yet; unknown fields stay null -> "غير متاح"
SRC='Elhossien Mohamed, told by him 2026-11-29'
NEW=[
 ('manual:مركز شباب الحلمية','مركز شباب الحلمية',None,None),
 ('manual:المركز الرياضي بالعباسية ميدان عبده باشا','المركز الرياضي بالعباسية (ميدان عبده باشا)','القاهرة','العباسية'),
]
for key,name,gv,ar in NEW:
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        note='أضيف يدوياً بطلب المستخدم 2026-11-29؛ '+('المحافظة والمنطقة كما ذكرها المستخدم، الخريطة غير متاحة' if gv else 'المحافظة والمنطقة والخريطة غير متاحة بعد')
        c.execute("insert into venue_places(key,name_ar,gov,area,rental_status,rental_verified_at,rental_source,kind,notes,updated_at) values(?,?,?,?,'available','2026-11-29',?,'venue',?,datetime('now'))",(key,name,gv,ar,SRC,note))
        print('added',name)
c.commit()
# areas told by the user
for nm in ('وادي دجلة النخيل','وادي دجلة لوتس'):
    c.execute("update venue_places set area='القاهرة الجديدة',area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and name_ar=? and kind='venue' and (area is null or area!='القاهرة الجديدة')",(nm,))
c.commit()
# areas told by the user (2026-11-29 21:17): Wadi Degla Maadi, Club One (both entries), Saqr Quraish -> المعادي. Saqr's address and its sources stay.
for nm in ('وادي دجلة المعادي','كلوب وان','ريباوند (كلوب وان)','م.ش.صقر قريش'):
    c.execute("update venue_places set area='المعادي',area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar=? and (area is null or area!='المعادي' or area_source is null)",(nm,))
c.commit()
# areas told by the user (2026-11-29 21:18): venue القاهرة الجديدة and الزهور التجمع -> القاهرة الجديدة
for nm in ('القاهرة الجديدة','الزهور التجمع'):
    c.execute("update venue_places set area='القاهرة الجديدة',area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar=? and (area is null or area!='القاهرة الجديدة' or area_source is null)",(nm,))
c.commit()
# areas told by the user (2026-11-29 21:19): Green Hills and Heliopolis Shorouk -> مدينة الشروق
for nm in ('جرين هيلز','هليوبوليس الشروق'):
    c.execute("update venue_places set area='مدينة الشروق',area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar=? and (area is null or area!='مدينة الشروق' or area_source is null)",(nm,))
c.commit()
# user 2026-11-29 21:19: "نادي الزهور في مدينة نصر" -> الزهور (التجمع) stays Nasr City; الزهور التجمع (New Cairo) is a separate venue, not merged
c.execute("update venue_places set area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar='الزهور (التجمع)' and area='مدينة نصر'")
c.commit()
# user 2026-11-29 21:19: Zohour Tagamoa is in التجمع الخامس، القاهرة الجديدة (area stays القاهرة الجديدة; detail goes to address)
c.execute("update venue_places set address='التجمع الخامس',address_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar='الزهور التجمع' and address is null")
c.commit()
# user 2026-11-29 21:20: دار ضباط الوقود -> القاهرة الجديدة. Address found in public directories kept with its own sources.
c.execute("update venue_places set area='القاهرة الجديدة',area_source='Elhossien Mohamed, told by him 2026-11-29' where gov='القاهرة' and kind='venue' and name_ar like 'دار ضباط الوقود%' and (area is null or area!='القاهرة الجديدة')")
c.execute("update venue_places set address='طريق المشير طنطاوي',address_source='https://cne-eg.com ; https://qa3at.com ; https://mkaneg.com ; https://maps.apple.com' where gov='القاهرة' and kind='venue' and name_ar like 'دار ضباط الوقود%' and address is null")
c.commit()
# user 2026-11-29 21:21: Heliopolis (مصر الجديدة). #13 هليوبوليس left as is (ambiguous vs Shorouk), asked.
c.execute("update venue_places set area='مصر الجديدة',area_source='Elhossien Mohamed, told by him 2026-11-29' where id in (1,9,12,17,26,32) and kind='venue'")
c.commit()
c.execute("update venue_places set area='مصر الجديدة',area_source='Elhossien Mohamed, told by him 2026-11-29',notes=coalesce(notes||' | ','')||'المنطقة السابقة: مدينة الشروق (من صفحات الأندية)' where id=13 and area!='مصر الجديدة'")
c.commit()
# user 2026-11-29 21:22: Nasr City areas; rental only for the 3 he marked
for nm,key in (('مركز شباب مدينة نصر (الحي السادس)','manual:مركز شباب مدينة نصر الحي السادس'),('الوفاء','manual:الوفاء مدينة نصر'),('الأمل','manual:الأمل مدينة نصر')):
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        c.execute("insert into venue_places(key,name_ar,gov,area,rental_status,rental_verified_at,rental_source,kind,notes,area_source,updated_at) values(?,?,'القاهرة','مدينة نصر','available','2026-11-29',?,'venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ الخريطة غير متاحة',?,datetime('now'))",(key,nm,SRC,SRC))
c.execute("update venue_places set area='مدينة نصر',area_source=? where id in (4,10,20) and kind='venue'",(SRC,))
c.commit()
if not c.execute("select 1 from venue_places where key='manual:نادي شركة مدينة نصر'").fetchone():
    c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,area_source,updated_at) values('manual:نادي شركة مدينة نصر','نادي شركة مدينة نصر','القاهرة','مدينة نصر','venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ الخريطة غير متاحة',?,datetime('now'))",(SRC,))
c.commit()
# user 2026-11-29 21:24: Abbasia, rentable. #92 نادي المياه (الدراسة) untouched.
for nm,key in (('نادي مياه القاهرة','manual:نادي مياه القاهرة'),('مركز شباب الوايلي','manual:مركز شباب الوايلي'),('مركز شباب باب الشعرية','manual:مركز شباب باب الشعرية')):
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        c.execute("insert into venue_places(key,name_ar,gov,area,rental_status,rental_verified_at,rental_source,kind,notes,area_source,updated_at) values(?,?,'القاهرة','العباسية','available','2026-11-29',?,'venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ الخريطة غير متاحة',?,datetime('now'))",(key,nm,SRC,SRC))
c.execute("update venue_places set area_source=? where id=91 and area_source is null",(SRC,))
c.commit()
c.execute("update venue_places set area='الدراسة',area_source=?,notes=coalesce(notes||' | ','')||'المنطقة السابقة: الظاهر (من صفحات الأندية)' where id=3 and kind='venue' and area!='الدراسة'",(SRC,))
c.commit()
# user 2026-11-29 21:24: نادي المياه (الدراسة) and نادي مياه القاهرة are the same club -> one venue #97 (area العباسية = latest statement; الدراسة kept in notes)
c.execute("delete from venue_places where key='manual:نادي المياه الدراسة'")
c.execute("insert into venue_alias(alias,place_id,venue_id,source) select 'نادي المياه',id,NULL,? from venue_places where key='manual:نادي مياه القاهرة' and not exists(select 1 from venue_alias where alias='نادي المياه' and place_id=venue_places.id)",(SRC+' (قال إنهما نفس النادي)',))
c.execute("update venue_places set notes=notes||' | دُمج معه نادي المياه (الدراسة) بقرار المستخدم 2026-11-29؛ المنطقة السابقة: الدراسة (قيد التأكيد)' where key='manual:نادي مياه القاهرة' and notes not like '%دُمج%'")
c.commit()
c.execute("update venue_places set area='مدينة نصر',area_source=? where id=48 and kind='venue'",(SRC,))
c.commit()
c.execute("delete from venue_alias where place_id not in (select id from venue_places)")
c.commit()
c.execute("delete from venue_alias where place_id not in (select id from venue_places)")
c.commit()
c.execute("update venue_places set notes=notes||' | دُمج معه سجل \"نادي بانوراما\" بقرار المستخدم 2026-11-29 (لا يوجد نادي بهذا الاسم)؛ رابط خريطة كان على صفحة النادي القديمة (غير مُتحقق منه كموقع الملعب): https://maps.app.goo.gl/KutSxD8SWdPFNkLw5' where id=48 and notes not like '%نادي بانوراما%'")
c.commit()
# user 2026-11-29 21:28: Petrosport, Banque Misr, Royal -> القاهرة الجديدة
c.execute("update venue_places set area='القاهرة الجديدة',area_source=? where id in (6,38) and kind='venue'",(SRC,))
if not c.execute("select 1 from venue_places where key='manual:بنك مصر'").fetchone():
    c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,area_source,updated_at) values('manual:بنك مصر','بنك مصر','القاهرة','القاهرة الجديدة','venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ الخريطة غير متاحة',?,datetime('now'))",(SRC,))
c.commit()
if not c.execute("select 1 from venue_places where key='manual:مركز شباب روض الفرج'").fetchone():
    c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,area_source,updated_at) values('manual:مركز شباب روض الفرج','مركز شباب روض الفرج','القاهرة','شبرا','venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ الخريطة غير متاحة',?,datetime('now'))",(SRC,))
c.commit()
c.execute("update venue_places set area='ميت عقبة',area_source=? where id in (61,62) and kind='venue'",(SRC,))
c.commit()
c.execute("update venue_places set area='حدائق الأهرام',area_source=? where id=72 and kind='venue'",(SRC,))
c.commit()
c.execute("update venue_places set area='الدقي',area_source=? where id=68 and kind='venue'",(SRC,))
c.commit()
# user 2026-11-29 21:32: Misr Insurance (Giza #58), Sayd October #69, 6 October #60 -> 6 أكتوبر (same spelling as #63's existing area so filters group). #5 مصر للتامين (Cairo) untouched: ambiguous.
c.execute("update venue_places set area='6 أكتوبر',area_source=? where id in (58,60,69) and kind='venue'",(SRC,))
c.commit()
c.execute("update venue_places set area='كومبوند نيو جيزة',area_source=? where id=66 and kind='venue'",(SRC,))
c.commit()
c.execute("update venue_places set notes=coalesce(notes||' | ','')||'المحافظة الجيزة كما قال المستخدم (Elhossien Mohamed, told by him 2026-11-29)؛ المنطقة غير متاحة' where id=71 and coalesce(notes,'') not like '%told by him%'")
c.commit()
# user 2026-11-29 21:35 (list) + yes 21:35:51: nine Alexandria venues, as new; other fields N/A, rental unverified
for nm in ('نادي الاتحاد','سبورتنج','سموحة','الترام','الأوليمبي','الجيش','المنتصر','الجياد','اليخت'):
    key='manual:alex:'+nm
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,updated_at) values(?,?,'الإسكندرية',NULL,'venue',?,datetime('now'))",(key,nm,'أضيف يدوياً بطلب المستخدم 2026-11-29؛ المحافظة الإسكندرية (Elhossien Mohamed, told by him 2026-11-29)؛ المنطقة والخريطة غير متاحة'))
c.commit()
# user 2026-11-29 21:37:24 "كلهم اسكندرية": six more Alexandria venues
for nm in ('ملعب كلية فيكتوريا','ملعب المراكانا','مركز شباب النصر','مركز شباب الشلالات','مركز شباب الأنفوشي','سان مارك'):
    key='manual:alex:'+nm
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,updated_at) values(?,?,'الإسكندرية',NULL,'venue',?,datetime('now'))",(key,nm,'أضيف يدوياً بطلب المستخدم 2026-11-29؛ المحافظة الإسكندرية (Elhossien Mohamed, told by him 2026-11-29)؛ المنطقة والخريطة غير متاحة'))
c.commit()
for nm in ('نادي المحافظة',):
    key='manual:alex:'+nm
    if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
        c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,updated_at) values(?,?,'الإسكندرية',NULL,'venue',?,datetime('now'))",(key,nm,'أضيف يدوياً بطلب المستخدم 2026-11-29؛ المحافظة الإسكندرية (Elhossien Mohamed, told by him 2026-11-29)؛ المنطقة والخريطة غير متاحة'))
c.commit()
