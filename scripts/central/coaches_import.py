# coaches + coach_assignments in the central DB. Idempotent. Sources: federation coaches page snapshot (/tmp/coach_src.html), coach profile pages on the site.
import re,html,sqlite3,datetime
c=sqlite3.connect('/tmp/central/multi_v3.db')
TODAY=datetime.date.today().isoformat()
SRC='https://egypt.basketball/%d8%a7%d9%84%d9%85%d8%af%d8%b1%d8%a8%d9%8a%d9%86/'
c.executescript('''
create table if not exists coaches(id integer primary key autoincrement,name text not null,honorific text default 'كابتن',federation_code text,grade text,branch text,region_id integer references regions(id),gender_inferred text,profile_slug text,source_url text not null,source_kind text not null,source_page_modified text,fetched_at text not null,note text);
create table if not exists coach_assignments(id integer primary key autoincrement,coach_id integer not null references coaches(id),club_id integer references clubs(id),club_text text,team_id integer references teams(id),role text,season_id integer references seasons(id),start_date text,end_date text,is_current integer,source_url text not null,source_kind text not null,fetched_at text not null,note text);
create index if not exists ix_ca_coach on coach_assignments(coach_id);create index if not exists ix_ca_team on coach_assignments(team_id);create index if not exists ix_ca_club on coach_assignments(club_id);
''')
def norm(s): return re.sub(r'\s+',' ',s.replace('إ','ا').replace('أ','ا').replace('آ','ا')).strip()
reg={norm(n):i for i,n in c.execute('select id,name_ar from regions')}
# gender carried from the live coaches page (inferred, not published by the source)
g={}
try:
    live=open('/tmp/gm/p/coaches.html',encoding='utf8').read()
    for l in re.search(r'id="coachdata"[^>]*>\n?(.*?)</script>',live,re.S).group(1).strip().split('\n'):
        p=l.split('|');g[norm(p[1])]=p[3]
except Exception as e: print('no gender',e)
h=open('/tmp/coach_src.html',encoding='utf8',errors='replace').read()
c.execute('delete from coach_assignments');c.execute('delete from coaches')
n=0
for x in re.findall(r'<div class="modal-lanah.*?</table>',h,re.S):
    nm=norm(html.unescape(re.search(r'<h5[^>]*>(.*?)</h5>',x,re.S).group(1)).replace('\ufeff',''))
    t=[html.unescape(re.sub(r'<[^>]+>','',y)).replace('\ufeff','').strip() for y in re.findall(r'<td[^>]*>(.*?)</td>',x,re.S)]
    if not nm or not any(t): continue
    code,grade,br=t[:3]
    c.execute('insert into coaches(name,federation_code,grade,branch,region_id,gender_inferred,source_url,source_kind,source_page_modified,fetched_at) values(?,?,?,?,?,?,?,?,?,?)',(nm,code,grade,br,reg.get(norm(br)),g.get(nm),SRC,'federation_list','2026-02-05',TODAY)); n+=1
# Ali Samir: profile page on our site (not in the federation list)
c.execute('insert into coaches(name,grade,branch,region_id,gender_inferred,profile_slug,source_url,source_kind,fetched_at,note) values(?,?,?,?,?,?,?,?,?,?)',('علي سمير علي مرسي','D','الجيزة',reg.get('الجيزة'),g.get('علي سمير علي مرسي'),'coach-ali-samir.html','https://egybasketball.com/p/coach-ali-samir.html','site_profile',TODAY,'not in the federation list snapshot'))
aid=c.execute("select id from coaches where profile_slug='coach-ali-samir.html'").fetchone()[0]
clubs={norm(nm):i for i,nm in c.execute('select id,name_ar from clubs')}
for txt in ['النادي الأهلي','الزهور','السكة الحديد','15 مايو','النصر','التعاون','الطلبية','مصر للتأمين','الشيخ زايد','مركز شباب كفر نصار','مركز شباب السلام','حدائق الأهرام']:
    cid=clubs.get(norm(txt)) if txt!='النادي الأهلي' else None
    c.execute('insert into coach_assignments(coach_id,club_id,club_text,role,source_url,source_kind,fetched_at,note) values(?,?,?,?,?,?,?,?)',(aid,cid,txt,'مدرب كرة سلة (عمل حر)','https://egybasketball.com/p/coach-ali-samir.html','site_profile',TODAY,'period not published; club_id only on exact name match'))
# Mohamed Ragab: coach of the month page (Al Sekka Al Hadid (A), U16 boys, 2026-27)
c.execute('insert into coaches(name,grade,profile_slug,source_url,source_kind,fetched_at,note) values(?,?,?,?,?,?,?)',('محمد رجب','E','coach-month-mohamed-ragab.html','https://egybasketball.com/p/coach-month-mohamed-ragab.html','site_page','%s'%TODAY,'grade E stated by the user on 2026-11-30 (WhatsApp 00:59); not matched to a federation-list entry (full name not published)'))
rid=c.execute("select id from coaches where profile_slug='coach-month-mohamed-ragab.html'").fetchone()[0]
c.execute('insert into coach_assignments(coach_id,club_id,club_text,team_id,role,season_id,is_current,source_url,source_kind,fetched_at,note) values(?,?,?,?,?,?,?,?,?,?,?)',(rid,10,'السكة الحديد',94,'مدرب',1,1,'https://egybasketball.com/p/coach-month-mohamed-ragab.html','site_page',TODAY,'U16 boys, Super league; start date not published'))
try: c.execute('alter table coaches add column highlight_me integer default 0')
except Exception: pass
c.execute("update coaches set highlight_me=1 where name=?",('الحسين محمود عبد السيد محمد',))  # flag carried from the previous coaches page ('me' marker)
c.commit()
print('coaches',c.execute('select count(*) from coaches').fetchone()[0],'federation',n,'assignments',c.execute('select count(*) from coach_assignments').fetchone()[0],'with club_id',c.execute('select count(*) from coach_assignments where club_id is not null').fetchone()[0],'with region',c.execute('select count(*) from coaches where region_id is not null').fetchone()[0])
