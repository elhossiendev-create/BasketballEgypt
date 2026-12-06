# PENDING batch 2 (Beheira + Gharbia). NOT part of daily chain. Run only after the user's approval to publish.
# usage: venues_batch2.py [db]   (default live DB)
import sqlite3,sys
db=sys.argv[1] if len(sys.argv)>1 else '/tmp/central/multi_v3.db'
c=sqlite3.connect(db)
BATCH=[('البحيرة',['نادي رايه','نادي ألعاب دمنهور','مركز شباب الحرية','مركز شباب أبو حمص']),
       ('الغربية',['ملعب كفر الزيات','ملعب بلدية المحلة','ملعب سيتي كلوب المحلة','ملعب ماتريكس','ملعب نادي طنطا','ملعب سيتي كلوب طنطا'])]
for gov,names in BATCH:
    for nm in names:
        key='manual:%s:%s'%(gov,nm)
        if not c.execute("select 1 from venue_places where key=?",(key,)).fetchone():
            c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,updated_at) values(?,?,?,NULL,'venue',?,datetime('now'))",(key,nm,gov,'أضيف يدوياً بطلب المستخدم 2026-11-29؛ المحافظة %s (Elhossien Mohamed, told by him 2026-11-29)؛ المنطقة والخريطة غير متاحة'%gov))
c.commit()
# user 2026-11-29 21:45:05 "العربي دا فحلوان": Helwan is an area in Cairo governorate in the DB (#52 حلوان has gov القاهرة / area حلوان)
SRC='Elhossien Mohamed, told by him 2026-11-29'
if not c.execute("select 1 from venue_places where key='manual:العربي'").fetchone():
    c.execute("insert into venue_places(key,name_ar,gov,area,kind,notes,area_source,updated_at) values('manual:العربي','العربي','القاهرة','حلوان','venue','أضيف يدوياً بطلب المستخدم 2026-11-29؛ المنطقة حلوان كما قال المستخدم؛ المحافظة القاهرة حسب تصنيف قاعدة البيانات لحلوان؛ الخريطة غير متاحة',?,datetime('now'))",(SRC,))
c.commit()
# user 2026-11-29 21:45:22 "العربي بيتأجر"
c.execute("update venue_places set rental_status='available',rental_verified_at='2026-11-29',rental_source=? where key='manual:العربي'",(SRC,))
c.commit()
