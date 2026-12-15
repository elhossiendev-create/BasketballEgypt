"""Update the existing Premier B women pages with the official return-leg week 11 fixtures."""
import datetime, html, re, sqlite3, sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm')
db=sqlite3.connect('file:/tmp/central/multi_v3.db?mode=ro',uri=True); db.row_factory=sqlite3.Row
rows=db.execute('''SELECT m.*,a.name_ar AS an,b.name_ar AS bn FROM matches m JOIN teams a ON a.id=m.team_a_id JOIN teams b ON b.id=m.team_b_id WHERE m.tournament_id=52 AND m.stage_id=122 AND m.round_no=11 ORDER BY m.group_id,m.poster_order,m.id''').fetchall()
assert len(rows)==8
E=html.escape
english={17:'Misr Petroleum',316:'Wadi Degla',13:'El Qahera',55:'El Ghaba',323:'El Qanah',42:'El Tram',318:'Ashab El Giad',207:'6th of October',327:'Smouha Youth Center',8:'El Tayaran',331:'Sheikh Zayed',188:'El Obour',226:'El Rowad',19:'El Maadi',249:'Remo',324:'Raya'}
marker='<!--PBW11-->'; end='<!--/PBW11-->'
def update(path,rr,en=False):
 p=root/path; h=p.read_text(); ident='week-11-fixtures'; title='Week 11 fixtures (return leg)' if en else 'مباريات الأسبوع 11 (إياب): الممتاز (ب) سيدات'; notice='Home teams are listed first. Dates and times were not listed in the schedule.' if en else 'صاحب الملعب في العمود الأول. التاريخ والساعة واسم الصالة مش مذكورين في الجدول المرسل.'
 buf=[f'<section id="{ident}" dir="{"ltr" if en else "rtl"}" style="padding:12px 0"><h2>{title}</h2><p>{notice}</p>']
 if 'c-premier-b-women' not in path: buf.append('<p><a href="/p/c-premier-b-women.html#week-11-fixtures">جدول الأسبوع للمجموعتين</a></p>')
 for g in (221,222):
  rr2=[r for r in rr if r['group_id']==g]
  if not rr2: continue
  group=('Group A' if g==221 else 'Group B') if en else ('المجموعة الأولى' if g==221 else 'المجموعة الثانية')
  labels=('Home','Away','Date') if en else ('صاحب الملعب','الضيف','الموعد')
  buf.append(f'<h3>{group}</h3><div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:start"><thead><tr>'+''.join(f'<th scope="col" style="background:#fff2e5;padding:7px;text-align:start">{label}</th>' for label in labels)+'</tr></thead><tbody>')
  for r in rr2:
   team_names=[english[r[t]] if en else r[n] for t,n in [('team_a_id','an'),('team_b_id','bn')]]
   date=r['match_date'] or ('TBD' if en else 'لم يُعلن')
   buf.append(f'<tr data-match-id="{r["id"]}">'+''.join(f'<td style="padding:7px;border-bottom:1px solid #ddd">{E(value)}</td>' for value in [*team_names,date])+'</tr>')
  buf.append('</tbody></table></div>')
 buf.append('</section>'); block=marker+''.join(buf)+end
 h=re.sub(r'<!--PBW11-->.*?<!--/PBW11-->','',h,count=1,flags=re.S)
 m=re.search(r'</h1\s*>',h,re.I)
 assert m,path
 h=h[:m.end()]+block+h[m.end():]
 p.write_text(h)
for path,g,en in [('p/c-premier-b-women.html',None,False),('en/p/c-premier-b-women.html',None,True),('p/st-122.html',None,False),('p/g-221.html',221,False),('p/g-222.html',222,False)]:
 update(path,[r for r in rows if not g or r['group_id']==g],en)
for r in rows:
 for t in ('team_a_id','team_b_id'):
  dest='p/t-tm-%05d.html'%r[t]
  if (root/dest).is_file() and not re.search(r'http-equiv=[\'\"]refresh', (root/dest).read_text(),re.I): update(dest,[r])
