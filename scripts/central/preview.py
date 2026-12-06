# -*- coding: utf-8 -*-
"""Generate a static PREVIEW site of the Giza zone from central.db only (no live pages are read or written)."""
import sqlite3,os,html,shutil,datetime as dt,collections
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/preview_site'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/exports')
for f in os.listdir(HERE+'/exports'):
    if f.startswith('giza-2026-27'): shutil.copy(HERE+'/exports/'+f,OUT+'/exports/'+f)
db=sqlite3.connect(HERE+'/central.db'); E=html.escape
WD=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def dfmt(i): d=dt.date.fromisoformat(i); return '%s %02d/%02d'%(WD[d.weekday()],d.day,d.month)
CSS='''body{margin:0;font-family:Tahoma,Arial,sans-serif;background:#FFF4E8;color:#1B2A41;line-height:1.7}
header{background:#1B2A41;color:#fff;padding:10px 14px;position:sticky;top:0;z-index:5}header a{color:#fff;margin-left:14px;font-weight:700;text-decoration:none}
.banner{background:#E8590C;color:#fff;padding:6px 14px;font-size:14px}main{padding:12px;max-width:980px;margin:auto}
h1{color:#E8590C;font-size:24px}h2{color:#1B2A41;border-bottom:3px solid #E8590C;padding-bottom:4px}
.chip{display:inline-block;background:#E8590C;color:#fff;padding:6px 12px;border-radius:18px;margin:3px;text-decoration:none;font-weight:700}
.tw{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px;background:#fff;margin:8px 0}
th{background:#1B2A41;color:#fff;padding:5px;border:1px solid #bbb}td{border:1px solid #bbb;padding:4px;text-align:center}
tr.d td{background:#ffd9bf;font-weight:700}a{color:#1B2A41}small{color:#555}'''
def page(name,title,body):
    open(OUT+'/'+name,'w',encoding='utf8').write('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="index,follow"><title>%s (معاينة)</title><style>%s</style></head><body><header><a href="index.html">الرئيسية</a><a href="index.html#clubs">الفرق</a><a href="index.html#export">التصدير</a></header><div class="banner">معاينة من قاعدة البيانات الجديدة، ليست الموقع المنشور</div><main>%s</main></body></html>'%(E(title),CSS,body))
age=dict((r[0],r[1:]) for r in db.execute('select id,age,gender,label_ar,results_allowed from age_groups'))
comps=[r for r in db.execute('select c.id,c.age_group_id,c.win_pts,c.loss_pts,c.walkover_loser_pts from competitions c join age_groups a on a.id=c.age_group_id order by a.age,a.gender')]
teamname=dict(db.execute('select id,name_ar from teams')); teamclub=dict(db.execute('select id,club_id from teams')); clubname=dict(db.execute('select id,name_ar from clubs')); clubslug=dict(db.execute('select id,page_slug from clubs'))
def cslug(c): return 'club-'+str(abs(hash(c))%10**8 if (clubslug.get(c) or c).startswith('gz:') or not clubslug.get(c) else clubslug.get(c)).replace('/','-')+'.html'
def tbl(H,rows): return '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(''.join('<th>%s</th>'%h for h in H),rows)
def tlink(t,l): return '<a href="%s">%s</a>'%(cslug(teamclub[t]),E(l)) if t in teamclub else E(l)
def standings(ms,wp):
    par={}
    def f(x):
        while par.setdefault(x,x)!=x: x=par[x]
        return x
    for m in ms: par[f(m[0])]=f(m[1])
    comps_={}
    for t in list(par): comps_.setdefault(f(t),[]).append(t)
    out=[]
    for g in sorted(comps_.values(),key=lambda v:(-len(v),v[0])):
        T={}
        for a,b,la,lb,pa,pb,wo in ms:
            if f(a)!=f(g[0]): continue
            for t,l,x,y in ((a,la,pa,pb),(b,lb,pb,pa)):
                r=T.setdefault(t,[l,0,0,0,0,0,0]); r[1]+=1; r[4]+=x; r[5]+=y
                if x>y: r[2]+=1; r[6]+=2
                else: r[3]+=1; r[6]+=(wp if wo else 1)
        out.append(sorted(T.items(),key=lambda kv:(-kv[1][6],-(kv[1][4]-kv[1][5]),-kv[1][4])))
    return out
idx='<h1>منطقة الجيزة 2026/2027</h1><p>الفوز نقطتان والخسارة نقطة. الانسحاب (20-0): المنسحب صفر نقطة. 13 سنة وأصغر: مواعيد فقط.</p><h2>الفئات</h2>'
clubs_cats=collections.defaultdict(set); clubs_m=collections.defaultdict(list)
for cid,ag,wp_,lp_,wop in comps:
    a,g,lab,ra=age[ag]; fn='cat-%s.html'%ag; idx+='<a class="chip" href="%s">%s</a>'%(fn,E(lab))
    body='<h1>%s</h1>'%E(lab)
    for sid,sn in db.execute('select id,name_ar from stages where competition_id=? order by ordinal',(cid,)):
        rows=list(db.execute('select match_date,match_time,court,venue,team_a,team_b,team_a_label,team_b_label,score_a,score_b,status,result_missing,walkover from matches where stage_id=? order by match_date,match_time,court,id',(sid,)))
        if not rows: continue
        body+='<h2>%s (%d)</h2>'%(E(sn),len(rows)); tr='';last=None
        for d,tm,court,ven,a,b,la,lb,sa,sb,st,rm,wo in rows:
            clubs_cats[teamclub.get(a)].add((ag,lab)); clubs_cats[teamclub.get(b)].add((ag,lab))
            clubs_m[teamclub.get(a)].append((d,lab,la,lb,sa,sb,st,wo)); clubs_m[teamclub.get(b)].append((d,lab,lb,la,sb,sa,st,wo))
            if d!=last: tr+='<tr class="d"><td colspan="6">%s</td></tr>'%dfmt(d); last=d
            lab_wo=' <small>(فوز بالانسحاب)</small>' if wo else ''
            if ra:
                mid='<td><b>%s</b></td><td><b>%s</b></td>'%(sa,sb) if st=='finished' else '<td colspan="2">%s</td>'%('مؤجلة' if st=='postponed' else ((tm or '')+('<br><small>لم تُضف النتيجة بعد</small>' if rm else '')))
                tr+='<tr><td>%s</td>%s<td>%s%s</td><td>%s</td></tr>'%(tlink(a,la),mid,tlink(b,lb),lab_wo,E(ven or 'يُعلن لاحقاً'))
            else:
                tr+='<tr><td>%s</td><td>%s</td><td>%s × %s</td><td>%s</td></tr>'%(E(court or ''),E(tm or ''),tlink(a,la),tlink(b,lb),E(ven or 'يُعلن لاحقاً'))
        body+=tbl(['الفريق الأول','نقاطه','نقاط الثاني','الفريق الثاني','الملعب'] if ra else ['الملعب','الوقت','المباراة','المكان'],tr)
        if ra and sn!='الدور قبل النهائي':
            ms=[(a,b,la,lb,sa,sb,wo) for (d,tm,court,ven,a,b,la,lb,sa,sb,st,rm,wo) in rows if st=='finished']
            for i,g_ in enumerate(standings(ms,wop)):
                srows=''.join('<tr><td>%d</td><td>%s</td>%s<td>%+d</td><td><b>%d</b></td></tr>'%(k+1,tlink(t,r[0]),''.join('<td>%d</td>'%x for x in r[1:6]),r[4]-r[5],r[6]) for k,(t,r) in enumerate(g_))
                body+='<h3>الترتيب - مجموعة %d (تقديرية)</h3>'%(i+1)+tbl(['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'],srows)
    page(fn,lab,body)
idx+='<h2 id="clubs">الفرق</h2><ul>'
for c in sorted(clubname,key=lambda c:clubname[c]):
    if c not in clubs_cats: continue
    idx+='<li><a href="%s">%s</a></li>'%(cslug(c),E(clubname[c]))
    b='<h1>%s</h1><p>منطقة الجيزة. المشاركات: %s</p>'%(E(clubname[c]),'، '.join(E(l) for _,l in sorted(clubs_cats[c])))
    tr=''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(dfmt(d),E(l),E(me),E(op)+(' <small>(%d / %d)</small>'%(x,y) if st=='finished' else '')) for d,l,me,op,x,y,st,wo in sorted(clubs_m[c]))
    page(cslug(c),clubname[c],b+tbl(['الموعد','الفئة','فريقنا','الخصم'],tr))
idx+='</ul><h2 id="export">التصدير (Excel / CSV)</h2><p><a href="exports/giza-2026-27-sample.xlsx">ملف Excel (مباريات وترتيب)</a> | <a href="exports/giza-2026-27-matches.csv">CSV المباريات</a> | <a href="exports/giza-2026-27-standings.csv">CSV الترتيب</a></p>'
page('index.html','منطقة الجيزة',idx)
open(OUT+'/robots.txt','w').write('User-agent: *\nDisallow: /\n')
print(len(os.listdir(OUT)),'files')
