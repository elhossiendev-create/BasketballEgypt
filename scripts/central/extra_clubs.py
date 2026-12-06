# -*- coding: utf-8 -*-
"""New club pages (t-<slug>.html) for DB clubs that had no page on the live site. NEW FILES ONLY, noindex.
Results summary comes from finished matches (win 2 / loss 1 / walkover loss 0). No standings, no players, no coaches/referees."""
import os,sys,re,html,json
sys.argv=[sys.argv[0],'2']+sys.argv[1:]; DRY='--dry' in sys.argv
OUT='/tmp/gm/p' if not DRY else '/tmp/central/team_live_dry'
sys.path.insert(0,'/tmp/central')
import importlib.util
os.environ['TEAM_OUT']=OUT
import team_pages as tp
E=html.escape; db=tp.db; CS=tp.CS
CLUBS=[('المصرية الاتصالات','t-telecom-egypt-2'),('دجلة المعادي','t-degla-maadi'),('سيتي كلوب','t-city-club')]
MAN='/tmp/central/team_manifest_club_extra.json'; man=json.load(open(MAN)) if os.path.exists(MAN) else {}
SQ={'أ':'a','ب':'b','ج':'c'}
for cname,slug in CLUBS:
    ents=db.execute("select tr.id,a.code,a.max_age,a.name_ar,t.id,t.name_ar,t.squad_label from tournament_teams tt join teams t on t.id=tt.team_id join clubs c on c.id=t.club_id join tournaments tr on tr.id=tt.tournament_id join age_groups a on a.id=tr.age_group_id where tr.region_id=2 and c.name_ar=? and a.max_age>13 order by a.max_age,a.code,t.id",(cname,)).fetchall()
    rows=[];W=L=PF=PA=0
    for tid,code,mx,an,team,tn,sq in ents:
        w=l=pts=0
        for ta,sa,sb,wo in db.execute("select team_a_id,score_a,score_b,is_walkover from matches where tournament_id=? and status='finished' and (team_a_id=? or team_b_id=?)",(tid,team,team)):
            us,them=(sa,sb) if ta==team else (sb,sa)
            if us>them: w+=1; pts+=2
            else: l+=1; pts+=0 if wo else 1
            PF+=us; PA+=them
        W+=w;L+=l
        href='%s-%s%s.html'%(slug,code,('-'+SQ[sq]) if sq else '')
        rows.append('<tr><td style="%s">%s</td><td style="%s"><a class="tl" href="%s">%s</a></td><td style="%s">%d</td><td style="%s">%d</td><td style="%s"><b>%d</b></td></tr>'%(CS,E(an),CS,href,E(tn),CS,w,CS,l,CS,pts))
        assert os.path.exists(OUT+'/'+href) or DRY, href
    EMPTY='<span style="color:#888;font-style:italic">لم تُضف بعد</span>'
    info=[('المنطقة','منطقة القاهرة'),('عدد الفرق المسجلة (فريق × بطولة)',str(len(ents))),('سنة التأسيس',EMPTY),('الشعار',EMPTY),('الملعب الرئيسي',EMPTY),('التواصل (هاتف / بريد / موقع)',EMPTY),('الإداريون',EMPTY),('المدربون',EMPTY)]
    body=('<div dir="rtl" style="text-align:right"><h1 class="pt">%s</h1><p><small>سجل النادي · منطقة القاهرة · موسم 2026/2027</small></p>'%E(cname)
     +'<h2>بيانات النادي</h2><div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><tbody>'+''.join('<tr><td style="%s;font-weight:700;width:42%%">%s</td><td style="%s">%s</td></tr>'%(CS,k,CS,v) for k,v in info)+'</tbody></table></div>'
     +'<h2>ملخص النتائج (كل الفرق، موسم 2026/2027)</h2><p>لعب <b>%d</b>، فوز <b>%d</b>، خسارة <b>%d</b>، له %d، عليه %d (الفوز نقطتان، الخسارة نقطة، الانسحاب صفر).</p>'%(W+L,W,L,PF,PA)
     +'<h2>الفرق والبطولات</h2>'+tp.table(['الفئة','الفريق','ف','خ','نقاط'],rows)
     +'<p><small>الفئات تحت 18 سنة: بيانات على مستوى الفريق فقط. اضغط اسم الفريق لصفحته.</small></p><h2>الحكام والمدربون</h2><p>تُضاف لاحقاً من مصادر رسمية أو منشورة فقط.</p></div>')
    h=tp.TPL[:tp.i0]+body+tp.TPL[tp.i1:]
    from urllib.parse import urljoin
    def fix(m):
        v=m.group(2)
        if v.startswith(('http','#','mailto:','tel:','data:','javascript:','//')) or not v or v.startswith('t-'): return m.group(0)
        return '%s="%s"'%(m.group(1),urljoin(tp.BASE,v))
    h=re.sub(r'\b(href|src)="([^"]*)"',fix,h)
    h=re.sub(r'<title>.*?</title>','<title>%s - سجل النادي</title>'%E(cname),h,count=1,flags=re.S)
    h=re.sub(r'<link[^>]*rel="canonical"[^>]*>|<link[^>]*hreflang[^>]*>','',h)
    h=h.replace('</head>','<meta name="robots" content="index,follow"></head>',1)
    fn=slug+'.html'; path=OUT+'/'+fn
    if os.path.exists(path) and fn not in man and not DRY: print('ALERT club page exists outside manifest, not touched:',fn); continue
    open(path,'w',encoding='utf8').write(h); man[fn]=1
    print('club page',fn,'teams',len(ents),'W/L',W,L)
if not DRY: json.dump(man,open(MAN,'w'))
