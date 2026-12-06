# -*- coding: utf-8 -*-
"""PREVIEW ONLY: team pages (one per team per tournament) from the central DB, in the live site's page template."""
import re,html,sqlite3,os,json,datetime as dt
from urllib.parse import urljoin
H='/tmp/central'; O=os.environ.get('TEAM_OUT') or H+'/team_out'; os.makedirs(O,exist_ok=True)
E=html.escape; db=sqlite3.connect('file:'+H+'/multi_v3.db?mode=ro',uri=True)
TPL=open('/tmp/gm/p/t-gz-zamalek.html',encoding='utf8').read()
BASE='https://egybasketball.com/p/t-gz-zamalek.html'
A='<div dir="rtl" style="text-align:right"><h1 class="pt">'; i0=TPL.find(A); i1=TPL.find("</div></div>\n<!--SHR-->",i0)
assert i0>0 and i1>i0
CS='border:1px solid #bbb;padding:4px;background:#FFF3EA'; HS='border:1px solid #bbb;padding:4px;background:#eee'; HL='border:1px solid #bbb;padding:4px;background:#FFD9BF;font-weight:800'
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def dfmt(i): 
    if not i: return 'التاريخ غير محدد'
    d=dt.date.fromisoformat(i); return '%s %02d/%02d'%(WD[d.weekday()],d.day,d.month)
def dfull(i):
    if not i: return 'التاريخ غير محدد'
    d=dt.date.fromisoformat(i); return '%s %02d/%02d/%d'%(WD[d.weekday()],d.day,d.month,d.year)
import sys
sys.path.insert(0,'/tmp/central')
import match_card as MC
MC.load_coaches();MC.load_stages()
import comp_link as CL
PLACE={}
for _v,_mu in db.execute("select va.venue_id,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where va.venue_id is not null and vp.map_url is not null and vp.map_url!=''"): PLACE.setdefault(_v,_mu)
CLUBSLUG=None; CLUBNAME=None; PAGEFN=None; TOURN=None; V2=True
BACK=['z-gz-u16-boys.html','مباريات منطقة الجيزة ناشئين تحت 16 سنة']
tid=db.execute("select t.id from tournaments t join age_groups a on a.id=t.age_group_id where t.region_id=4 and a.code='u16-boys'").fetchone()[0]
age=db.execute("select max_age,name_ar from age_groups where code='u16-boys'").fetchone()
REGION='منطقة الجيزة'
SAMPLES=['الزمالك (أ)','أبو الهول','حدائق الأهرام']
tid_of={n:i for i,n in db.execute('select id,name_ar from teams')}
LINKMAP=None; TEAMID=None; LIVE=False; STMODE='db'; SHOWUP=True
def slug(n): return LINKMAP[n] if LINKMAP is not None else 'giza-u16-boys-team-%d.html'%tid_of[n]
def tl(n):
    if LINKMAP is not None: return '<a class="tl" href="%s">%s</a>'%(LINKMAP[n],E(n)) if n in LINKMAP else E(n)
    return '<a class="tl" href="%s">%s</a>'%(slug(n),E(n)) if n in SAMPLES else E(n)
def table(head,rows): return '<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(''.join('<th style="%s">%s</th>'%(HS,h) for h in head),''.join(rows))
def page(name):
    t=TEAMID if TEAMID else tid_of[name]
    comp=CL.get('/tmp/gm',tid)
    ms=db.execute("select m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,ta.name_ar,tb.name_ar,v.name_ar,m.team_a_id,s.name_ar,m.id,m.venue_id,v.map_url,m.team_b_id,m.stage_id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?) order by m.match_date is null,m.match_date,m.id",(tid,t,t)).fetchall()
    past=[];up=[];W=L=0;pts=0
    for d,tm,st,wo,sa,sb,na,nb,v,ta_,stg,mid_,vid_,vmu_,tb_,sid_ in ms:
        home=(ta_==t); opp=nb if home else na; us,them=(sa,sb) if home else (sb,sa)
        ven=E(v or 'يُعلن لاحقاً')
        if st=='finished':
            win=us>them
            sc='<span style="font-size:16px"><b style="color:%s">%d</b> - <b style="color:%s">%d</b></span>'%('#E8590C' if sa>sb else '#555',sa,'#E8590C' if sb>sa else '#555',sb)
            badge='<span style="display:inline-block;background:%s;color:#fff;border-radius:10px;padding:1px 8px;font-weight:800;font-size:12px">%s</span>'%('#2E8B57' if win else '#B03A2E','فوز (+2)' if win else ('انسحاب (0)' if wo else 'خسارة (+1)'))
            if wo: badge+='<br><small>%s</small>'%('فوز بالانسحاب' if win else 'انسحاب')
            W+=win; L+=(not win)
            def tn(n,w): return tl(n) if False else (('<a class="tl" href="%s"><b>%s</b></a>'%(LINKMAP[n],E(n)) if w else tl(n)) if (LINKMAP is not None and n in LINKMAP) else ('<b>%s</b>'%E(n) if w else E(n)))
            past.append(MC.card(MC.label_for(tid,sid_),d,tm,na,(LINKMAP or {}).get(na),nb,(LINKMAP or {}).get(nb),v,vmu_ or PLACE.get(vid_),False,'',href='m-%d.html'%mid_,score=(sa,sb,bool(wo)),mid=mid_,comp_href=comp,tids=(ta_,tb_)))
        else:
            up.append(MC.card(MC.label_for(tid,sid_),d,tm,na,(LINKMAP or {}).get(na),nb,(LINKMAP or {}).get(nb),v,vmu_ or PLACE.get(vid_),st=='postponed','',href='m-%d.html'%mid_,mid=mid_,comp_href=comp,tids=(ta_,tb_)))
    g=None if STMODE!='db' else db.execute('select g.id,g.ordinal from group_teams gt join groups g on g.id=gt.group_id where gt.team_id=?  and g.stage_id in (select id from stages where tournament_id=?)',(t,tid)).fetchone()
    srows=[] if g is None else db.execute("select s.rank,tm.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join teams tm on tm.id=s.team_id where s.group_id=? order by s.rank",(g[0],)).fetchall()
    me=[r for r in srows if r[1]==name][0] if srows else None
    sr=[]
    for r in srows:
        st=HL if r[1]==name else CS
        c=[str(r[0]),tl(r[1]),str(r[2]),str(r[3]),str(r[4]),str(r[5]),str(r[6]),('<span dir="ltr">%+d</span>'%r[7]) if r[7] else '0','<b>%d</b>'%r[8]]
        sr.append('<tr>'+''.join('<td style="%s">%s</td>'%(st,x) for x in c)+'</tr>')
    impb=''
    if STMODE=='imported':
        ir=db.execute('select rank,team_name,played,wins,losses,pf,pa,diff,pts from imported_standings where tournament_id=? order by rank',(tid,)).fetchall()
        rows=[]
        for r in ir:
            stl=HL if r[1]==name else CS
            c=[str(r[0]),E(r[1]),str(r[2]),str(r[3]),str(r[4]),str(r[5]),str(r[6]),('<span dir="ltr">%+d</span>'%r[7]) if r[7] else '0','<b>%d</b>'%r[8]]
            rows.append('<tr>'+''.join('<td style="%s">%s</td>'%(stl,x) for x in c)+'</tr>')
        if ir and any(r[1]==name for r in ir): impb='<h2>جدول الترتيب</h2>'+table(['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'],rows)+'<p><small>الفوز نقطتان والخسارة نقطة.</small></p>'
    sub='%s · %s'%(REGION,age[1])
    import urllib.parse as ulp
    lastm=db.execute("select max(match_date) from matches where tournament_id=? and status='finished'",(tid,)).fetchone()[0]
    ld=dt.date.fromisoformat(lastm) if lastm else None
    LASTU=('<p style="margin:4px 0"><small>آخر تحديث للبيانات (آخر نتيجة مسجلة في البطولة): <b>%02d/%02d/%d</b></small></p>'%(ld.day,ld.month,ld.year)) if ld else ''
    purl='https://egybasketball.com/p/'+PAGEFN if PAGEFN else ''
    SHARE=('<p style="margin:8px 0"><a href="https://wa.me/?text=%s" target="_blank" rel="noopener" style="display:inline-block;background:#25D366;color:#fff;border-radius:8px;padding:7px 14px;font-weight:700;text-decoration:none">مشاركة واتساب</a> '%ulp.quote(name+' - نتائج ومباريات '+age[1]+'\n'+purl)
      +'<button type="button" onclick="if(navigator.share){navigator.share({title:document.title,url:\'%s\'})}else{navigator.clipboard&&navigator.clipboard.writeText(\'%s\');this.textContent=\'تم نسخ الرابط\'}" style="background:#1B2A41;color:#fff;border:0;border-radius:8px;padding:7px 14px;font-weight:700;font-family:inherit;cursor:pointer">مشاركة / نسخ الرابط</button></p>'%(purl,purl)) if purl else ''
    gen_ar='ناشئات (بنات)' if age[1].startswith('ناشئات') else ('ناشئين (أولاد)' if age[1].startswith('ناشئين') else ('شابات' if age[1].startswith('شابات') else ('شباب' if age[1].startswith('شباب') else ('سيدات' if age[1].startswith('سيدات') else ('رجال' if age[1].startswith('رجال') else age[1])))))
    rows_b=[('اسم الفريق',E(name))]
    if CLUBSLUG and os.path.exists('/tmp/gm/p/'+CLUBSLUG+'.html'): rows_b.append(('النادي','<a href="https://egybasketball.com/p/%s.html">%s</a>'%(CLUBSLUG,E(CLUBNAME))))
    rows_b+=[('المنطقة',E(REGION)),('الفئة',E(age[1])),('النوع',gen_ar),('الموسم','2026/2027'),('البطولة','مباريات %s %s'%(E(REGION),E(age[1])))]
    BT=table(['البيانات الأساسية',''],['<tr><td style="%s;font-weight:700;width:38%%">%s</td><td style="%s">%s</td></tr>'%(CS,k,CS,v) for k,v in rows_b])
    body=('<div dir="rtl" style="text-align:right"><h1 class="pt">%s</h1><p><small>%s</small></p>'%(E(name),sub)+SHARE+LASTU+BT
     +(('<h2>الترتيب الاسترشادي للفرق وفق نتائج المباريات المتاحة</h2><p>المركز <b>%d</b> من %d في مجموعة استرشادية %d: لعب %d، فوز %d، خسارة %d، له %d، عليه %d، النقاط <b>%d</b>.</p>'%(me[0],len(srows),g[1],me[2],me[3],me[4],me[5],me[6],me[8])
     +table(['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'],sr)
     +('<p style="background:#FFF4E8;border:1px dashed #E8590C;border-radius:8px;padding:8px 10px">هذا ترتيب <b>استرشادي</b> محسوب من نتائج المباريات المتاحة فقط، وليس جدولاً رسمياً. تم تجميع الفرق التي لعبت مع بعضها في مجموعات استرشادية، وليس تقسيماً رسمياً. الفوز نقطتان والخسارة نقطة، والانسحاب صفر.</p>' if not db.execute('select is_official from groups where id=?',(g[0],)).fetchone()[0] else '<p><small>الفوز نقطتان والخسارة نقطة، والانسحاب صفر.</small></p>')) if srows else '')
     +impb
     +('<h2>النتائج السابقة (%d فوز، %d خسارة)</h2>'%(W,L)+MC.CSS+''.join(past) if past else '')
     +(('<h2>المباريات القادمة</h2>'+MC.CSS+''.join(up) if up else '<h2>المباريات القادمة</h2><p>لا توجد مباريات قادمة مسجلة حالياً.</p>') if SHOWUP else '')
     +'<p><a href="%s">← %s</a></p>'%(BACK[0],BACK[1]))
    def fix(m):
        v=m.group(2)
        if v.startswith(('http','#','mailto:','tel:','data:','javascript:','//')) or not v or v.startswith(('giza-u16-boys-team-','t-')): return m.group(0)
        return '%s="%s"'%(m.group(1),urljoin(BASE,v))
    # existing live page: replace ONLY the body block, keep its head (SEO/canonical/breadcrumb) and tail untouched
    ex='/tmp/gm/p/'+slug(name)
    if LIVE and os.path.exists(ex):
        s0=open(ex,encoding='utf8').read(); a=s0.find(A); b=s0.find("</div></div>\n<!--SHR-->",a)
        if a>0 and b>a:
            b2=re.sub(r'\b(href|src)="([^"]*)"',fix,body)
            hd=s0[:a]
            tt=re.search(r'<title>(.*?)(?: \| Egy Basketball)?</title>',hd,re.S)
            if tt and '<!--seo-custom-->' not in hd:
                nm=tt.group(1).replace('\\','').replace('"','')
                hd=re.sub(r'("@type":"ListItem","position":3,"name":")[^"]*(","item":")[^"]*(")',lambda m:m.group(1)+nm+m.group(2)+'https://egybasketball.com/p/'+slug(name)+m.group(3),hd,count=1)
            open(O+'/'+slug(name),'w',encoding='utf8').write(hd+b2+s0[b:])
            return dict(team=name,played=len(past),upcoming=len(up),rank=me[0] if me else None,pts=me[8] if me else None)
    if LIVE:
        print('NEWPAGE-SKIPPED (template head would be wrong):',slug(name)); return dict(team=name,skipped=1)
    h=TPL[:i0]+body+TPL[i1:]
    h=re.sub(r'\b(href|src)="([^"]*)"',fix,h)
    h=re.sub(r'<title>.*?</title>',('<title>%s - %s</title>' if LIVE else '<title>%s - %s (معاينة)</title>')%(E(name),E(age[1])),h,count=1,flags=re.S)
    h=re.sub(r'<link[^>]*rel="canonical"[^>]*>|<link[^>]*hreflang[^>]*>','',h)
    h=h.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
    k=h.find('>',h.find('<body'))+1
    if not LIVE: h=h[:k]+'<div style="background:#E8590C;color:#fff;padding:6px 10px;font:700 13px Tahoma,Arial;text-align:center;direction:rtl">معاينة: صفحة فريق من قاعدة البيانات الجديدة، وليست الموقع المنشور</div>'+h[k:]
    open(O+'/'+slug(name),'w',encoding='utf8').write(h); return dict(team=name,played=len(past),upcoming=len(up),rank=me[0] if me else None,pts=me[8] if me else None)
if __name__=='__main__':
    res=[page(n) for n in SAMPLES]; print(res)
    # list page: same as AFTER preview, names of the 3 sample teams link to the preview team pages
    a=open('/tmp/central/preview_out/pv_after.html',encoding='utf8').read()
    def relink(m):
        n=html.unescape(m.group(2))
        return '<a class="tl" href="%s">%s</a>'%(slug(n),m.group(2)) if n in SAMPLES else m.group(0)
    a2=re.sub(r'<a class="tl" href="([^"]*)">([^<]*)</a>',relink,a)
    open(O+'/giza-u16-boys-linked.html','w',encoding='utf8').write(a2)
    print('linked names:',len(re.findall(r'href="giza-u16-boys-team-',a2)))
