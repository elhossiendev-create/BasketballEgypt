# -*- coding: utf-8 -*-
"""Kafr El Sheikh region pages (standings only, published tables). Clones z-ps-* shell. Run from daily.sh."""
import sqlite3,re,sys,html,urllib.parse as up
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'; E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db')
rid=db.execute("select id from regions where name_ar='كفر الشيخ'").fetchone()[0]
T=db.execute("select t.id,a.code,coalesce(nullif(replace(t.name_ar,'منطقة كفر الشيخ ',''),''),a.name_ar) from tournaments t join age_groups a on a.id=t.age_group_id where t.region_id=? and t.season_id=1",(rid,)).fetchall()
ORDER=['u14-boys','u14-girls','u16-boys','u16-girls','u18-boys','u18-girls','u20-boys','u20-girls']
T=sorted(T,key=lambda x:ORDER.index(x[1]))
tpl=open(R+'p/z-ps-u14-boys.html',encoding='utf8').read()
hub=open(R+'p/z-portsaid.html',encoding='utf8').read()
CS='border:1px solid #bbb;padding:4px'
def sgn(d): return ('+%d'%d) if d>0 else str(d)
def fname(code): return 'z-kfs-%s.html'%code
LEXTRA={
 'u20-boys':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الشباب تحت 20 سنة — موسم 2026/2027</p><p style="font-size:14px;color:#C24608;font-weight:700;margin:0 0 8px">حصاد الموسم: البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ.</p>',
 'u18-boys':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الشباب تحت 18 سنة — موسم 2026/2027</p><p style="font-size:14px;color:#C24608;font-weight:700;margin:0 0 8px">حصاد الموسم: البطل نادي كفر الشيخ، والوصيف نادي ميت علوان.</p>',
 'u16-boys':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الأولاد تحت 16 سنة — موسم 2026/2027</p><p style="font-size:14px;color:#C24608;font-weight:700;margin:0 0 8px">حصاد الموسم: البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ.</p>',
 'u14-boys':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الأولاد تحت 14 سنة — موسم 2026/2027</p><p style="font-size:14px;color:#C24608;font-weight:700;margin:0 0 8px">حصاد الموسم: البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ.</p>',
 'u14-girls':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الناشئات تحت 14 سنة — موسم 2026/2027</p>',
 'u18-girls':'<p style="font-size:15px;font-weight:800;color:#1B2A41;margin:12px 0 6px">دوري الناشئات تحت 18 سنة — موسم 2026/2027</p>',
}
def chips(cur):
    return ''.join('<a class="chip" href="%s"%s>%s</a>'%(fname(c),' style="outline:3px solid #1B2A41"' if c==cur else '',E(n)) for _,c,n in T)
def body_start(s): return s.find('<div dir="rtl" style="text-align:right">')
def body_end(s): return s.find('</div></div></div>\n<!--SHR-->')
def sub_common(s,old_file,new_file,old_ar,new_ar):
    s=s.replace(old_file,new_file).replace(old_ar,new_ar)
    s=s.replace('بورسعيد','كفر الشيخ')
    s=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',s)
    s=re.sub(r"<link[^>]*hreflang='en'[^>]*>\n?",'',s)
    s=s.replace('/en/p/en-'+new_file,'/en/p/en-'+new_file)
    return s
rows_out=[]
TLK={}
for tn,sl in db.execute("select t.name_ar,l.page_slug from team_page_link l join teams t on t.id=l.team_id join clubs c on c.id=t.club_id where c.region_id=? and l.lang='ar' and l.page_slug is not null",(rid,)): TLK[tn]=sl
def tcell(n): return '<a class="tl" href="%s">%s</a>'%(TLK[n],E(n)) if n in TLK else E(n)
for tid,code,agn in T:
    ttl='ترتيب منطقة كفر الشيخ '+agn
    rows=db.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank',(tid,)).fetchall()
    tb='<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>'+''.join('<th style="%s;background:#eee">%s</th>'%(CS,h) for h in ['#','الفريق','لعب','فوز','خسارة','الفارق','النقاط'])+'</tr></thead><tbody>'
    for r in rows:
        tb+='<tr>'+''.join('<td style="%s;background:#FFF3EA">%s</td>'%(CS,v) for v in [r[0],tcell(r[1]),r[2],r[3],r[4],sgn(r[5]) if r[5] is not None else '-','<b>%s</b>'%r[6]])+'</tr>'
    tb+='</tbody></table></div>'
    ext=LEXTRA.get(code,'')
    body=('<div dir="rtl" style="text-align:right"><h2 class="pt">%s</h2><p>الفوز نقطتان والخسارة نقطة. البيانات على مستوى الفرق فقط.</p><p>%s</p><h2>%s</h2>%s%s'
          '<p style="font-size:13px;color:#555">الجدول بحسب آخر ترتيب منشور للمنطقة. النقاط كما نُشرت رسمياً.</p></div>')%(E(ttl),chips(code),E(agn),ext,tb)
    s=tpl; a,b=body_start(s),body_end(s); s=s[:a]+body+s[b:]
    s=s.replace('ترتيب منطقة بورسعيد ناشئين تحت 14 سنة',ttl).replace('z-ps-u14-boys.html',fname(code))
    s=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',s)
    s=s.replace('بورسعيد','كفر الشيخ')
    # share links carry the old title url-encoded
    s=s.replace(up.quote('ترتيب منطقة بورسعيد ناشئين تحت 14 سنة'),up.quote(ttl)).replace('z-ps-u14-boys',fname(code)[:-5])
    if rows:
        top=rows[0]
        dsc='ترتيب منطقة كفر الشيخ %s 2026/2027: %d فرق، %s في المقدمة بـ%s %s. الجدول الكامل والنتائج على Egy Basketball.'%(agn,len(rows),top[1],top[6],'نقاط' if 3<=int(top[6])<=10 else 'نقطة')
    else:
        dsc='ترتيب منطقة كفر الشيخ %s 2026/2027 على Egy Basketball.'%agn
    s=re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*(")',lambda m:m.group(1)+E(dsc)+m.group(2),s,count=1)
    s=re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',lambda m:m.group(1)+E(dsc)+m.group(2),s,count=1)
    s=re.sub(r'(<meta[^>]*property="og:description" content=")[^"]*(")',lambda m:m.group(1)+E(dsc)+m.group(2),s,count=1)
    if 'hreflang="en"' not in s:
        s=s.replace('<link rel="alternate" hreflang="x-default"','<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-%s">\n<link rel="alternate" hreflang="x-default"'%fname(code),1)
    open(R+'p/'+fname(code),'w',encoding='utf8').write(s); rows_out.append(code)
# hub
TPLK={r[0]:r[1] for r in db.execute("""select t.name_ar,l.page_slug from team_page_link l join teams t on t.id=l.team_id
  where l.lang='ar' and l.page_slug is not null and t.club_id in (select id from clubs where region_id=?)""",(rid,)).fetchall()}
CHAMP={'u18-girls':('نادي سيتي','نادي دسوق'),'u16-girls':('نادي دسوق','مركز التنمية الشبابية بدسوق'),
 'u14-girls':('مركز شباب الشمارقة','نادي سيتي'),'u16-boys':('مركز التنمية الشبابية بدسوق','نادي كفر الشيخ'),
 'u20-boys':('مركز التنمية الشبابية بدسوق','نادي كفر الشيخ'),'u18-boys':('نادي كفر الشيخ','نادي ميت علوان'),
 'u14-boys':('مركز التنمية الشبابية بدسوق','نادي كفر الشيخ')}
hb=body=('<div dir="rtl" style="text-align:right"><h2 class="pt">منطقة كفر الشيخ</h2><p>دوري منطقة كفر الشيخ لكرة السلة، موسم 2026/2027: ترتيب الفرق في كل فئة سنية، والجداول الرسمية المنشورة.</p><p>%s</p>'%chips(''))
for tid,code,agn in T:
    rr=db.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank',(tid,)).fetchall()
    hb+='<h3 id="%s"><a class="tl" href="%s">%s</a></h3>'%(code,fname(code),E(agn))
    ch=CHAMP.get(code)
    if ch:
        hb+=('<div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:8px 0;font-weight:800;color:#1B2A41">'
             '🏆 حصاد الموسم: البطل %s · الوصيف %s</div>')%(E(ch[0]),E(ch[1]))
    if rr:
        hb+=('<div style="overflow-x:auto"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>'
             +''.join('<th style="%s;background:#eee">%s</th>'%(CS,h) for h in ('#','الفريق','لعب','فوز','خسارة','الفارق','النقاط'))
             +'</tr></thead><tbody>'
             +''.join('<tr><td style="%s">%d</td><td style="%s"><a class="tl" href="%s">%s</a></td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%s</td><td style="%s"><b>%d</b></td></tr>'
                      %(CS,r[0],CS,TPLK.get(r[1]) or fname(code),E(r[1]),CS,r[2],CS,r[3],CS,r[4],CS,sgn(r[5] or 0),CS,r[6]) for r in rr)
             +'</tbody></table></div>')
    hb+='<p style="margin:6px 0 14px"><a class="tl" href="%s">الجدول الكامل والتفاصيل — %s</a></p>'%(fname(code),E(agn))
hb+='</div>'
s=hub; a,b=body_start(s),body_end(s); s=s[:a]+hb+s[b:]
s=s.replace('z-portsaid','z-kfs').replace('بورسعيد','كفر الشيخ'); s=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',s)
open(R+'p/z-kfs.html','w',encoding='utf8').write(s)
# regions page block
r=open(R+'p/regions.html',encoding='utf8').read()
blk='<!--KFS--><h2><a class="tl" href="z-kfs.html">منطقة كفر الشيخ</a></h2><p>%s</p><!--/KFS-->'%' | '.join('<a class="tl" href="%s">%s</a>'%(fname(c),E(n)) for _,c,n in T)
r=re.sub(r'<!--KFS-->.*?<!--/KFS-->','',r,flags=re.S)
m=re.search(r'(<h2><a class="tl" href="z-portsaid.html">.*?</p>)',r,re.S)
r=r[:m.end()]+blk+r[m.end():]
open(R+'p/regions.html','w',encoding='utf8').write(r)
print('kfs ok',len(rows_out))
