# -*- coding: utf-8 -*-
"""PREVIEW ONLY. Enhanced Giza U16 boys matches page: team links to team pages, clearer headings/statuses, summary box, years on dates."""
import re,html,sqlite3,glob,os,sys
H='/tmp/central'; OUT=H+'/enh_out'; os.makedirs(OUT,exist_ok=True)
db=sqlite3.connect('file:'+H+'/multi_v3.db?mode=ro',uri=True); E=html.escape
s=open(H+'/preview_out/after_clean.html',encoding='utf8').read()   # DB-generated page, identical to live today
TID=30
# 1) team links -> team pages that exist (name -> file by h1 of t-gz-*-u16-boys*.html)
team={}
for f in glob.glob('/tmp/gm/p/t-gz-*-u16-boys*.html'):
    b=os.path.basename(f); x=open(f,encoding='utf8').read(); m=re.search(r'<h1 class="pt">([^<]*)</h1>',x)
    if m: team[html.unescape(m.group(1)).strip()]=b
names=[r[0] for r in db.execute('select t.name_ar from tournament_teams tt join teams t on t.id=tt.team_id where tt.tournament_id=?',(TID,))]
missing=[n for n in names if n not in team]; print('teams',len(names),'without page',missing)
ABS='https://egybasketball.com/p/'   # preview only: absolute so links work from the preview host
n_link=0
def relink(m):
    global n_link
    nm=html.unescape(m.group(2))
    if nm in team and os.path.exists('/tmp/gm/p/'+team[nm]): n_link+=1; return '<a class="tl" href="%s%s">%s</a>'%(ABS,team[nm],m.group(2))
    return m.group(0)
i0=s.find('<details class="grp"'); i1=s.rfind('</details>')+10
body=re.sub(r'<a class="tl" href="([^"]*)">([^<]*)</a>',relink,s[i0:i1])
# 2) header count
tot,post=db.execute("select count(*),sum(status='postponed') from matches where tournament_id=?",(TID,)).fetchone()
body=body.replace('الدور التمهيدي (%d)'%tot,'الدور التمهيدي (%d مباراة، منها %s)'%(tot,'مباراة مؤجلة واحدة' if post==1 else '%d مؤجلة'%post),1)
# 3) year on dates
yr=db.execute("select min(substr(match_date,1,4)),max(substr(match_date,1,4)) from matches where tournament_id=?",(TID,)).fetchone(); assert yr[0]==yr[1]
body=re.sub(r'(>(?:الإثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|السبت|الأحد) \d\d/\d\d)(</td>)',r'\1/%s\2'%yr[0],body)
# 4) postponed badge
body=re.sub(r'<td colspan="2" style="([^"]*)">مؤجلة</td>',r'<td colspan="2" style="\1"><span style="display:inline-block;background:#FFE3CC;color:#9A3B00;border:1px solid #E8590C;border-radius:10px;padding:2px 8px;font-weight:800">⏸ مؤجلة</span><br><small>الموعد الجديد يُعلن لاحقاً</small></td>',body)
# 5) walkover status: the team with 0 withdrew (national rule: 20-0)
def wo(m):
    row=m.group(0)
    cells=re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)
    sa=int(re.sub(r'<[^>]+>','',cells[1])); sb=int(re.sub(r'<[^>]+>','',cells[2]))
    loser=re.sub(r'<[^>]+>','',cells[3 if sb==0 else 0]); loser=re.sub(r'\(فوز بالانسحاب\)','',loser).strip() if sb==0 else re.sub(r'<[^>]+>','',cells[0]).strip()
    badge='<br><span style="display:inline-block;margin-top:3px;background:#E8F0FF;color:#1B2A41;border:1px solid #1B2A41;border-radius:10px;padding:2px 8px;font-weight:800;font-size:12px">فوز بالانسحاب</span><br><small>انسحب %s (النتيجة 20-0 تُسجَّل رسمياً، وللمنسحب 0 نقطة)</small>'%E(loser)
    return row.replace('<br><small>(فوز بالانسحاب)</small>',badge)
body=re.sub(r'<tr>(?:(?!</tr>).)*فوز بالانسحاب(?:(?!</tr>).)*</tr>',wo,body,flags=re.S)
# 6) indicative standings wording
s2=s[:i0]+body+s[i1:]
s2=s2.replace('الترتيب حسب المجموعات (تقديرية)','الترتيب الاسترشادي للفرق وفق نتائج المباريات المتاحة')
s2=re.sub(r'<(?:p|small)[^>]*>المجموعات تقديرية:[^<]*</(?:p|small)>','<p style="background:#FFF4E8;border:1px dashed #E8590C;border-radius:8px;padding:8px 10px">هذا ترتيب <b>استرشادي</b> محسوب من نتائج المباريات المتاحة فقط، وليس جدولاً رسمياً. تم تجميع الفرق التي لعبت مع بعضها في الدور التمهيدي في مجموعات استرشادية، وهذا ليس التقسيم الرسمي للمجموعات. الفوز نقطتان والخسارة نقطة، والانسحاب صفر.</p>',s2,count=1)
s2=re.sub(r'المجموعة (\d) \(تقديرية\)',r'مجموعة استرشادية \1',s2)
# 7) summary box (all numbers computed from the DB)
fin,wos=db.execute("select sum(status='finished'),sum(is_walkover=1) from matches where tournament_id=?",(TID,)).fetchone()
ng=db.execute('select count(*) from groups g join stages s on s.id=g.stage_id where s.tournament_id=?',(TID,)).fetchone()[0]
box=('<div dir="rtl" style="display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px">'+''.join('<div style="flex:1 1 90px;background:#FFF4E8;border:2px solid #E8590C;border-radius:10px;padding:6px 8px;text-align:center"><div style="font-size:22px;font-weight:800;color:#1B2A41">%s</div><div style="font-size:12px;color:#555">%s</div></div>'%(a,b) for a,b in
  [(tot,'مباراة مجدولة'),(fin,'مباراة بنتيجة'),(post,'مؤجلة'),(wos,'فوز بالانسحاب'),(len(names),'فريق'),(ng,'مجموعات استرشادية')])+'</div>')
k=s2.find('<p>مباريات منطقة الجيزة لموسم 2026/2027'); k=s2.find('</p>',k)+4
s2=s2[:k]+box+s2[k:]
# preview banner + noindex
s2=s2.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
j=s2.find('>',s2.find('<body'))+1
s2=s2[:j]+'<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة: صفحة المباريات بعد التحسينات (لم تُنشر)</div>'+s2[j:]
open(OUT+'/z-gz-u16-boys-enhanced.html','w',encoding='utf8').write(s2)
print('links to team pages:',n_link,'summary',tot,fin,post,wos,len(names),ng)
