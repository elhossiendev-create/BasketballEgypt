"""User decision 2026-11-29: area 'التجمع' is merged into 'القاهرة الجديدة'. Original name kept as alias in DB table area_alias.
Rewrites only the area cell text in club location tables. Idempotent. usage: area_merge.py ROOT"""
import sys,glob,sqlite3
ROOT=sys.argv[1].rstrip('/')
c=sqlite3.connect('/tmp/central/multi_v3.db')
c.execute("create table if not exists area_alias(raw text primary key,canonical text not null,note text)")
c.execute("insert or ignore into area_alias values('التجمع','القاهرة الجديدة','قرار المستخدم 2026-11-29')")
c.execute("update venue_places set area='القاهرة الجديدة' where area='التجمع'")
c.execute("insert or ignore into area_alias values('الشروق','مدينة الشروق','قرار المستخدم 2026-11-29: توحيد الاسم')")
c.execute("update venue_places set area='مدينة الشروق' where area='الشروق'")
c.commit()
R=[('<td>التجمع، القاهرة</td>','<td>القاهرة الجديدة، القاهرة</td>'),('<td>Tagamoa, Cairo</td>','<td>New Cairo, Cairo</td>'),('<td>الشروق، القاهرة</td>','<td>مدينة الشروق، القاهرة</td>'),('<td>Shorouk, Cairo</td>','<td>Shorouk City, Cairo</td>')]
n=0
for f in glob.glob(ROOT+'/p/*.html')+glob.glob(ROOT+'/en/p/*.html'):
    s=open(f,encoding='utf8').read();t=s
    for a,b in R:t=t.replace(a,b)
    if t!=s:open(f,'w',encoding='utf8').write(t);n+=1;print('edited',f.replace(ROOT,''))
print('pages',n)
