import sqlite3,datetime,glob,subprocess
db=sqlite3.connect('/tmp/central/multi_v3.db')
q=lambda s:db.execute(s).fetchone()[0]
st=dict(db.execute("select status,count(*) from matches group by 1").fetchall())
today=datetime.date.today().isoformat()
d=dict(pages=len(glob.glob('/tmp/gm/p/*.html')),matches=q("select count(*) from matches"),teams=q("select count(*) from teams"),clubs=q("select count(*) from clubs"),news=q("select count(*) from news where status='published'"),news7=q("select count(*) from news where published_on>=date('now','-7 day')"),tours=q("select count(*) from tournaments"),coaches=q("select count(*) from coaches"),officials=q("select count(*) from officials"),venues=q("select count(*) from venues"))
miss=[("مباريات منتهية بدون نتيجة",q("select count(*) from matches where status='finished' and (score_a is null or score_b is null)")),
("مباريات مجدولة تاريخها فات",q("select count(*) from matches where status='scheduled' and match_date<date('now')")),
("مباريات بدون ملعب",q("select count(*) from matches where venue_id is null")),
("مباريات ملغاة (مخفية)",st.get('cancelled',0)),("مباريات مؤجلة",st.get('postponed',0))]
top=db.execute("select t.name_ar,count(*) c from matches m join tournaments t on t.id=m.tournament_id group by 1 order by c desc limit 8").fetchall()
card=lambda n,l:f'<div class=c><b>{n:,}</b><span>{l}</span></div>'
L=[('pages','صفحة منشورة'),('matches','مباراة'),('teams','فريق'),('clubs','نادي'),('news','خبر'),('news7','أخبار آخر 7 أيام'),('tours','بطولة'),('coaches','مدرب'),('officials','حكم/إداري'),('venues','ملعب')]
h=f'''<!doctype html><html dir=rtl lang=ar><meta charset=utf-8><meta name=robots content="noindex,nofollow"><title>لوحة Egy Basketball</title>
<style>body{{font-family:system-ui,Tahoma;background:#FFF4E8;color:#1B2A41;margin:0;padding:16px}}h2{{border-right:6px solid #E8590C;padding-right:8px}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}}.c{{background:#fff;border:1px solid #E8590C;border-radius:12px;padding:12px;text-align:center}}.c b{{display:block;font-size:26px;color:#E8590C}}table{{width:100%;border-collapse:collapse;background:#fff}}td{{padding:8px;border-bottom:1px solid #eee}}.w{{background:#1B2A41;color:#fff;border-radius:12px;padding:12px}}</style>
<h1>لوحة الموقع</h1><small>{datetime.datetime.now():%Y-%m-%d %H:%M} (القاهرة)</small>
<h2>حالة المحتوى</h2><div class=g>{''.join(card(d[k],l) for k,l in L)}</div>
<h2>المباريات حسب الحالة</h2><div class=g>{card(st.get('finished',0),'منتهية')}{card(st.get('scheduled',0),'قادمة')}{card(st.get('postponed',0),'مؤجلة')}{card(st.get('cancelled',0),'ملغاة')}</div>
<h2>الناقص</h2><table>{''.join(f'<tr><td>{a}</td><td><b>{n:,}</b></td></tr>' for a,n in miss)}</table>
<h2>أكثر البطولات مباريات</h2><table>{''.join(f'<tr><td>{a}</td><td>{n}</td></tr>' for a,n in top)}</table>
<h2>الزوار</h2><div class=w>العداد الجديد (Google Analytics، الموقع egybasketball.com فقط) شغال من 4 ديسمبر 2026 مساءً، والأرقام بتتجمع من الصفر. أول زيارة ظهرت في Realtime. للسجل التاريخي: العداد القديم سجّل 716 مستخدم نشط في آخر 7 أيام قبل الفصل (مش مقياس دقيق لزوار الموقع الجديد).</div></html>'''
open('/tmp/dash.html','w',encoding='utf8').write(h)
out=f'/downloads/egy-dashboard-{today}.pdf'
subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--no-pdf-header-footer','--print-to-pdf='+out,'file:///tmp/dash.html'],check=True,capture_output=True)
print(out)
