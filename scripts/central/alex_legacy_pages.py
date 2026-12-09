from match_state import state_label
# -*- coding: utf-8 -*-
"""Rebuild the body of the legacy Alexandria youth results+standings pages (alex/p/<N>_<k>.html) from the DB so they never go stale.
Keeps the page shell, CSS and the final note. Per stage: group standings + results tables (upcoming stage open first). Idempotent. Usage: alex_legacy_pages.py ROOT"""
import sqlite3,re,sys,os,html,datetime
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=lambda s:html.escape(str(s),quote=True)
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
PAGES={'14_3':2,'14_4':4,'16_31':6,'16_53':8,'18_7':10,'18_9':12,'20_6':14,'20_3':16}
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
PAL=[('#CFDCF0','#EEF3FA'),('#FFEAB3','#FFF8E1'),('#CFEACB','#EFF8ED')]
slug={}
for r in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if r[1] and r[0] not in slug and os.path.exists(ROOT+'/p/'+r[1]): slug[r[0]]=r[1]
TD='border:1px solid #bbb;padding:4px'
def tl(i,n): return '<a class="tl" href="../../p/%s">%s</a>'%(slug[i],E(n)) if i in slug else E(n)
def results(ms):
    h='<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'+''.join('<th style="%s;background:#eee">%s</th>'%(TD,t) for t in ('الفريق الأول','النتيجة','الفريق الثاني'))+'</tr></thead><tbody>'
    last=None;k=-1
    for m in sorted(ms,key=lambda m:(m['match_date'] or '9999',m['match_time'] or '',m['id'])):
        d=m['match_date']
        if d!=last:
            last=d;k+=1
            if d:
                x=datetime.date.fromisoformat(d); lab='%s %d/%d'%(WD[x.weekday()],x.day,x.month)
            else: lab='موعد غير محدد'
            h+='<tr><td colspan="3" style="%s;padding:5px 8px;background:%s;color:#1B2A41;font-weight:800">%s</td></tr>'%(TD,PAL[k%3][0],lab)
        bg=PAL[k%3][1]
        if m['status']=='finished' and m['score_a'] is not None:
            lbl='%d - %d'%(m['score_a'],m['score_b'])+(' (انسحاب)' if m['is_walkover'] else '')
            sc='<a class="tl" href="../../p/m-%d.html">%s</a>'%(m['id'],lbl) if os.path.exists(ROOT+'/p/m-%d.html'%m['id']) else lbl
        elif m['status']=='postponed': sc='مؤجلة'
        else:
            _lbl=state_label(m['status'], m['match_date'] if 'match_date' in m.keys() else None, m['score_a'] is not None, False)
            sc=('<a class="tl" href="../../p/m-%d.html">%s</a>'%(m['id'],_lbl)) if os.path.exists(ROOT+'/p/m-%d.html'%m['id']) else _lbl
        h+='<tr><td style="%s;background:%s">%s</td><td style="%s;background:%s;text-align:center">%s</td><td style="%s;background:%s">%s</td></tr>'%(TD,bg,tl(m['team_a_id'],m['an']),TD,bg,sc,TD,bg,tl(m['team_b_id'],m['bn']))
    return h+'</tbody></table></div>'
def standing(gid):
    rows=c.execute("select s.team_id,t.name_ar,s.played,s.wins,s.losses,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",(gid,)).fetchall()
    if not rows: return ''
    h='<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'+''.join('<th style="%s;background:#eee">%s</th>'%(TD,t) for t in ('#','الفريق','لعب','فوز','خسارة','نقاط'))+'</tr></thead><tbody>'
    for i,r in enumerate(rows,1):
        h+='<tr><td style="%s">%d</td><td style="%s">%s</td>'%(TD,i,TD,tl(r[0],r[1]))+''.join('<td style="%s">%s</td>'%(TD,r[k] or 0) for k in (2,3,4,5))+'</tr>'
    return h+'</tbody></table></div>'
n=0
for pg,tid in PAGES.items():
    f=ROOT+'/alex/p/%s.html'%pg
    if not os.path.exists(f): continue
    s=open(f,encoding='utf8').read()
    i=s.find('<div dir="rtl" style="text-align:right">'); k=s.find("<div class='post-bottom'>")
    if i<0 or k<0: continue
    old=s[i:k]
    note=re.findall(r'<p style="[^"]*">ملحوظة: كل البيانات[^<]*</p>',old)
    note=note[-1] if note else ''
    t=c.execute("select name_ar from tournaments where id=?",(tid,)).fetchone()[0]
    ms=c.execute("select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.tournament_id=? and m.status!='cancelled'",(tid,)).fetchall()
    bystage={}
    for m in ms: bystage.setdefault(m['stage_id'],[]).append(m)
    sts=c.execute("select id,coalesce(display_ar,name_ar) nm from stages where tournament_id=?",(tid,)).fetchall()
    sts=[x for x in sts if x['id'] in bystage]
    up=lambda x:any(m['status'] in ('scheduled','postponed') for m in bystage[x['id']])
    sts.sort(key=lambda x:(0 if up(x) else 1, min((m['match_date'] or '9999') for m in bystage[x['id']]) if up(x) else '', -x['id']))
    last=max([m['match_date'] for m in ms if m['status']=='finished' and m['match_date']] or [''])
    body='<div dir="rtl" style="text-align:right"><span id="results"></span><p>نتائج وترتيب %s، موسم 2026/2027. البيانات على مستوى الفرق بس. الفوز نقطتين والخسارة نقطة.</p>'%E(t)
    body+='<p class="lu" style="font-size:13px;color:#555;margin:4px 0 10px">آخر تحديث: %s</p>'%datetime.date.today().strftime('%d/%m/%Y')
    first=True
    for x in sts:
        sid=x['id']; groups=c.execute("select id,name_ar from groups where stage_id=? order by ordinal,id",(sid,)).fetchall()
        inner=''; used=set()
        for g in groups:
            gm=[m for m in bystage[sid] if m['group_id']==g['id']]
            if not gm and not standing(g['id']): continue
            used.update(m['id'] for m in gm)
            inner+='<h3 style="margin:10px 0 4px;font-size:16px;color:#E8590C">%s</h3>'%E(g['name_ar'])+standing(g['id'])+(results(gm) if gm else '')
        rest=[m for m in bystage[sid] if m['id'] not in used]
        if rest: inner+=results(rest)
        cnt=sum(1 for m in bystage[sid] if m['status'] in ('scheduled','postponed'))
        title=E(x['nm'])+(' (%d)'%cnt if cnt else '')
        body+='<details class="grp"%s id="st%d"><summary><a class="shl" href="#st%d" style="color:inherit;text-decoration:none">%s</a> <a href="../../p/st-%d.html" style="font-size:12px;font-weight:600;color:#E8590C">صفحة المرحلة</a></summary><div class="gin">%s</div></details>'%(' open' if first else '',sid,sid,title,sid,inner) if os.path.exists(ROOT+'/p/st-%d.html'%sid) else '<details class="grp"%s id="st%d"><summary><a class="shl" href="#st%d" style="color:inherit;text-decoration:none">%s</a></summary><div class="gin">%s</div></details>'%(' open' if first else '',sid,sid,title,inner)
        first=False
    body+=note+'</div></div>\n'
    new=s[:i]+body+s[k:]
    if new!=s: open(f,'w',encoding='utf8').write(new); n+=1
print('alexandria legacy pages rebuilt',n)
