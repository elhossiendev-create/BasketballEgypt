# One page per federation-registered coach, from the central DB (real data only). Usage: coach_profiles.py SRC_ROOT OUT_ROOT
import re,sqlite3,sys,html,os
SRC=sys.argv[1];OUT=sys.argv[2]
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
shell=open(SRC+'/p/coach-month-mohamed-ragab.html',encoding='utf8').read()
i=shell.find('<div class="hn">');j=shell.find('</script></div></div>',i)+len('</script></div></div>')
style_end=shell.rfind('<style',0,i)
pre,post=shell[:i],shell[j:]
pre=re.sub(r'<script type="application/ld\+json">.*?</script>','',pre,flags=re.S)
os.makedirs(OUT+'/p',exist_ok=True)
rows=c.execute("select id,name,honorific,federation_code,grade,branch,gender_inferred,source_url,fetched_at from coaches where source_kind='federation_list' and federation_code is not null").fetchall()
teams={}
for cid,club,ct,tid,tour,role,cur,sl,tn,tnm in c.execute("select a.coach_id,a.club_id,a.club_text,a.team_id,a.tournament_id,a.role,a.is_current,(select page_slug from team_page_link l where l.team_id=a.team_id and l.lang='ar' limit 1),t.name_ar,tt.name_ar from coach_assignments a left join teams t on t.id=a.team_id left join tournaments tt on tt.id=a.tournament_id"):
    teams.setdefault(cid,[]).append((ct,tn,tnm,role,cur,sl))
n=0
for cid,name,hon,code,grade,branch,g,src,fetched in rows:
    nm='%s %s'%(hon or 'كابتن',name)
    slug='coach-f%s.html'%re.sub(r'\W','',code)
    a=teams.get(cid)
    asg='<h2>الفرق التي يدربها</h2>'+('<ul>'+''.join('<li>%s%s</li>'%(E(t[1] or t[0] or ''),(' | '+E(t[2])) if t[2] else '') for t in a)+'</ul>' if a else '<p>غير مسجل بعد.</p>')
    body=('<div class="hn"><small style="color:#E8590C;font-weight:800">مدرب مسجل بالاتحاد</small><h1 class="pt">%s</h1><h2>بيانات المدرب</h2><ul><li>الدرجة: %s</li><li>الفرع: %s</li><li>كود الاتحاد: %s</li></ul>%s'
      '<p style="font-size:13px;color:#777">البيانات من قائمة المدربين المسجلين بالاتحاد المصري لكرة السلة. أي بيان غير منشور يظهر "غير متاح".</p>'
      '<p><a href="coaches.html">كل المدربين</a> | <a href="../index.html">الرئيسية</a></p></div>')%(E(nm),E(grade or 'غير متاح'),E(branch or 'غير متاح'),E(code),asg)
    t='%s: مدرب كرة سلة مسجل بالاتحاد | Egy Basketball'%nm
    d='%s، مدرب كرة سلة مسجل بالاتحاد المصري، الدرجة %s، فرع %s.'%(nm,grade or 'غير متاح',branch or 'غير متاح')
    h=pre
    h=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%E(t),h,count=1)
    h=re.sub(r'(name="description" content=")[^"]*','\\g<1>'+E(d,quote=True),h,count=1)
    h=re.sub(r'(property="og:title" content=")[^"]*','\\g<1>'+E(t,quote=True),h,count=1)
    h=re.sub(r'(property="og:description" content=")[^"]*','\\g<1>'+E(d,quote=True),h,count=1)
    u='https://egybasketball.com/p/'+slug
    h=h.replace('https://egybasketball.com/p/coach-month-mohamed-ragab.html',u)
    h=re.sub(r"<meta content='https://egybasketball.com/img/coach-team.jpg' property='og:image'/>","<meta content='https://egybasketball.com/img/og-cover.webp' property='og:image'/>",h)
    h=h.replace('</head>','<meta name="robots" content="index,follow"/></head>',1) if '</head>' in h else h
    open(OUT+'/p/'+slug,'w',encoding='utf8').write(h+body+post)
    n+=1
print('coach profiles',n)
