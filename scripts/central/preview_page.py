# -*- coding: utf-8 -*-
"""Build BEFORE (frozen copy of live page) and AFTER (same page, data from multi_v3.db) for Giza U16 boys. Nothing is written to the live repo."""
import re,html,sqlite3,sys,os,json
H='/tmp/central'; O=os.environ.get('OUT_DIR') or H+'/preview_out'; os.makedirs(O,exist_ok=True)
fn=sys.argv[1] if len(sys.argv)>1 else 'z-gz-u16-boys.html'
code=re.search(r'u(\d+)-(boys|girls)',fn); age,g=int(code.group(1)),code.group(2)
SRCF=os.environ.get('SRC_FILE') or '/tmp/central/src_snapshot_regions/'+fn
live=open(SRCF,encoding='utf8').read()
open(O+'/before.html','w',encoding='utf8').write(live)
E=html.escape
db=sqlite3.connect('file:'+(os.environ.get('DB_FILE') or H+'/multi_v3.db')+'?mode=ro',uri=True)
href={}
for nm,hr in re.findall(r'<a class="tl" href="(?:\.\./)?([^"]*)">([^<]*)</a>',live)[::-1]: pass
for hr,nm in re.findall(r'<a class="tl" href="([^"]*)">([^<]*)</a>',live): href.setdefault(html.unescape(nm),hr)
CS='border:1px solid #bbb;padding:4px;background:#FFF3EA'; HS='border:1px solid #bbb;padding:4px;background:#eee'; DS='border:1px solid #bbb;padding:5px 8px;background:#FFD9BF;color:#1B2A41;font-weight:800'
def tl(n): return '<a class="tl" href="%s">%s</a>'%(href[n],E(n)) if n in href else E(n)
def table(head,rows): return '<table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'%(''.join('<th style="%s">%s</th>'%(HS,h) for h in head),''.join(rows))
WD=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
import datetime as dt
def dfmt(i): d=dt.date.fromisoformat(i); return '%s %02d/%02d'%(WD[d.weekday()],d.day,d.month)
tid=db.execute("select t.id from tournaments t join age_groups a on a.id=t.age_group_id where t.region_id=4 and a.code=?",('u%d-%s'%(age,g),)).fetchone()[0]
def match_rows(stage_id):
    rows=[];last='x'
    for m in db.execute("select m.match_date,ta.name_ar,tb.name_ar,m.score_a,m.score_b,m.status,m.is_walkover,v.name_ar,m.match_time,m.id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.stage_id=? order by m.match_date is null,m.match_date,m.id",(stage_id,)):
        d,a,b,sa,sb,st,wo,v,tm,_=m
        if d!=last: rows.append('<tr><td colspan="6" style="%s">%s</td></tr>'%(DS,dfmt(d) if d else 'التاريخ غير محدد')); last=d
        ven=E(v or 'يُعلن لاحقاً')
        if st=='postponed': rows.append('<tr><td style="%s">%s</td><td colspan="2" style="%s">مؤجلة</td><td style="%s">%s</td><td style="%s">%s</td></tr>'%(CS,tl(a),CS,CS,tl(b),CS,ven))
        elif st=='scheduled': rows.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s<br><small>لم تُضف النتيجة بعد</small></td><td style="%s">%s</td></tr>'%(CS,tl(a),CS,tm or '',CS,tl(b),CS,ven))
        else: rows.append('<tr><td style="%s">%s</td><td style="%s"><b>%d</b></td><td style="%s"><b>%d</b></td><td style="%s">%s%s</td><td style="%s">%s</td></tr>'%(CS,tl(a),CS,sa,CS,sb,CS,tl(b),'<br><small>(فوز بالانسحاب)</small>' if wo else '',CS,ven))
    return rows
def std_rows(gid):
    out=[]
    for r in db.execute("select s.rank,t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",(gid,)):
        c=[str(r[0]),tl(r[1]),str(r[2]),str(r[3]),str(r[4]),str(r[5]),str(r[6]),('%+d'%r[7]) if r[7] else '0','<b>%d</b>'%r[8]]
        out.append('<tr>'+''.join('<td style="%s">%s</td>'%(CS,x) for x in c)+'</tr>')
    return out
# walk the live page's details blocks, replacing its tables in order
HM=['الفريق الأول','نقاطه','نقاط الثاني','الفريق الثاني','الملعب']; HS_=['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']
stages=db.execute('select id,name_ar from stages where tournament_id=? order by ordinal',(tid,)).fetchall()
out=live; pos=out.find('<details class="grp"'); end=out.rfind('</details>')+10
seg=out[pos:end]; si=-1; stg=None; state={'gi':0}
tabs=list(re.finditer(r'<table.*?</table>',seg,re.S)); new=[];cur=0
sdet=[m for m in re.finditer(r'<details class="grp"[^>]*><summary>.*?</summary>',seg)]
def stage_of(idx):
    n=-1
    for i,m in enumerate(sdet):
        if m.start()<=tabs[idx].start(): n=i
    return n
res=[];gcount={}
for idx,t in enumerate(tabs):
    first=re.search(r'<th [^>]*>(.*?)</th>',t.group(0)).group(1)
    sidx=stage_of(idx); sid,sn=stages[sidx]
    if first=='#':
        k=gcount.get(sidx,0); gcount[sidx]=k+1
        gid=db.execute('select id from groups where stage_id=? order by ordinal limit 1 offset ?',(sid,k)).fetchone()[0]
        res.append(table(HS_,std_rows(gid)))
    else: res.append(table(HM,match_rows(sid)))
newseg=seg; 
for t,r in sorted(zip(tabs,res),key=lambda x:-x[0].start()): newseg=newseg[:t.start()]+r+newseg[t.end():]
after=out[:pos]+newseg+out[end:]
open(O+'/after_clean.html','w',encoding='utf8').write(after)
# preview banner (only on the AFTER copy, fixed top strip; page itself unchanged below it)
banner='<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة: هذه الصفحة بياناتها من قاعدة البيانات الجديدة، وليست الموقع المنشور</div>'
after=after.replace('<body',  '<body',1)
i=after.find('>',after.find('<body'))+1; after=after[:i]+banner+after[i:]
after=after.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
open(O+'/after.html','w',encoding='utf8').write(after)
# numbers diff
def cells(h):
    out=[]
    for tb in re.findall(r'<table.*?</table>',h,re.S):
        for r in re.findall(r'<tr>.*?</tr>',tb,re.S):
            if '<th' in r: continue
            out.append(re.sub(r'\s+',' ',html.unescape(' | '.join(re.sub(r'<[^>]+>','',c) for c in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)))))
    return out
b,a=cells(live[pos:end]),cells(after[pos:])
a=cells(after[after.find('<details class="grp"'):after.rfind('</details>')+10])
d=[(i,x,y) for i,(x,y) in enumerate(zip(b,a)) if x!=y]
print('rows before',len(b),'after',len(a),'differing',len(d),d[:10])
json.dump(dict(before=len(b),after=len(a),diff=d),open(O+'/diff.json','w'),ensure_ascii=False)
print('structure same:', re.sub(r'>[^<]*<','><',live[pos:end])==re.sub(r'>[^<]*<','><',after[after.find('<details class="grp"'):after.rfind('</details>')+10]))
