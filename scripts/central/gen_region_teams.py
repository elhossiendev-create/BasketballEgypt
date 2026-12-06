# -*- coding: utf-8 -*-
"""Team pages (t-team-<id>.html) for teams of regions 10 (Kafr El Sheikh), 11 (Assiut), 12 (Qena/Luxor/Red Sea) and the Elite-B men's clubs (slug r8:*).
Fills team_page_link so every comp page / match card links the team name; adds marker blocks to teams.html and clubs.html. Idempotent. Usage: ROOT"""
import sqlite3,sys,os,html,re,importlib.util
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
MC=ld('match_card'); CL=ld('comp_link'); MC.load_coaches(); MC.load_stages()
c=sqlite3.connect('/tmp/central/multi_v3.db')
shell=open(ROOT+'/p/coach-ali-samir.html',encoding='utf8').read()
i=shell.find("<div class='post-body"); j=shell.find("<div class='post-bottom'")
OLDT='كابتن علي سمير علي مرسي: مدرب كرة سلة'
TH='border:1px solid #bbb;padding:4px;background:#eee'; TD='border:1px solid #bbb;padding:4px'
RN={r:n for r,n in c.execute('select id,name_ar from regions')}
teams=c.execute("""select t.id,t.name_ar,t.squad_label,cl.id,cl.name_ar,cl.region_id,cl.slug from teams t join clubs cl on cl.id=t.club_id
  where cl.region_id in (10,11,12,13) or cl.slug like 'r8:%' order by cl.region_id,t.name_ar""").fetchall()
def regname(r,slug):
    return {10:'منطقة كفرالشيخ',11:'منطقة أسيوط',12:'منطقة قنا والأقصر والبحر الأحمر'}.get(r,'الدوريات الوطنية (كبار)')
slugs={}
for tid,nm,sq,cid,cn,reg,cs in teams: slugs[tid]='t-team-%d.html'%tid
# 1) team_page_link first (so comp-page cards resolve links on the next build)
for tid,nm,sq,cid,cn,reg,cs in teams:
    c.execute("insert or replace into team_page_link(team_id,lang,ctx,name,page_slug) values(?,?,?,?,?)",(tid,'ar','main',nm,slugs[tid]))
c.commit()
CL._C.clear()
def comp_fn(tid_):
    return CL.get(ROOT,tid_)
built=0
for tid,nm,sq,cid,cn,reg,cs in teams:
    body=['<div class="nw"><p>%s: %s. كل النتائج والمباريات والترتيب من قاعدة بيانات الموقع.</p>'%(E(nm),E(regname(reg,cs)))]
    ents=c.execute("select tr.id,tr.name_ar,a.results_allowed from tournament_teams tt join tournaments tr on tr.id=tt.tournament_id join age_groups a on a.id=tr.age_group_id where tt.team_id=? and tr.status='active' order by tr.id",(tid,)).fetchall()
    for trid,trn,ra in ents:
        cf=comp_fn(trid); body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">%s</h3>'%('<a class="tl" href="%s">%s</a>'%(cf,E(trn)) if cf else E(trn)))
        st=c.execute("select g.name_ar,s.rank,s.played,s.wins,s.losses,s.pts from standings s join groups g on g.id=s.group_id join stages sg on sg.id=g.stage_id where sg.tournament_id=? and s.team_id=?",(trid,tid)).fetchall() if ra else []
        imp=c.execute("select rank,played,wins,losses,pts from imported_standings where tournament_id=? and team_name=?",(trid,nm)).fetchall()
        if st or imp:
            body.append('<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr><th style="%s">المجموعة</th><th style="%s">المركز</th><th style="%s">لعب</th><th style="%s">فوز</th><th style="%s">خسارة</th><th style="%s">النقاط</th></tr></thead><tbody>'%((TH,)*6))
            for g,rk,p,w,l,pts in st: body.append('<tr>'+''.join('<td style="%s">%s</td>'%(TD,E(str(v))) for v in (g,rk,p,w,l,pts))+'</tr>')
            for rk,p,w,l,pts in imp: body.append('<tr>'+''.join('<td style="%s">%s</td>'%(TD,E(str(v))) for v in ('-',rk,p,w,l,pts))+'</tr>')
            body.append('</tbody></table></div>')
        ms=c.execute("""select m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,coalesce(ta.name_ar,m.slot_a),coalesce(tb.name_ar,m.slot_b),ta.id,tb.id,v.name_ar,m.venue_id,v.map_url,m.id,m.stage_id
          from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
          where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?) order by m.match_date is null,m.match_date,m.match_time,m.id""",(trid,tid,tid)).fetchall()
        for d,tm,stt,wo,sa,sb,na,nb,ia,ib,vn,vid,vmu,mid,sid in ms:
            if not ra and stt=='finished': continue
            def lk(x):
                return ('../p/'+slugs[x]) if False else (slugs.get(x))
            pa=slugs.get(ia); pb=slugs.get(ib)
            mh='m-%d.html'%mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None
            body.append(MC.card(MC.label_for(trid,sid),d,tm,na,pa,nb,pb,vn or None,vmu or None,stt=='postponed',pref='',href=mh,score=(sa,sb,bool(wo)) if (stt=='finished' and ra) else None,mid=mid if mh else None,tids=(ia,ib)))
    body.append('</div>')
    h=shell[:i].replace('og-coach-ali-samir.jpg','og-default-ar.jpg').replace(OLDT,E(nm))
    h=re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)",lambda m:m.group(1)+E(nm)+m.group(3),h,flags=re.S)
    h=re.sub(r'(<title>)[^<]*(</title>)',lambda m:m.group(1)+E(nm)+': نتائج ومباريات وترتيب كرة السلة | Egy Basketball'+m.group(2),h)
    h=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E('نتائج ومباريات وترتيب %s (%s) على Egy Basketball.'%(nm,regname(reg,cs))),h)
    h=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">','',h)
    h=h.replace('coach-ali-samir.html',slugs[tid])
    open(ROOT+'/p/'+slugs[tid],'w',encoding='utf8').write(h+"<div class='post-body entry-content float-container'>"+MC.CSS+''.join(body)+"</div>"+shell[j:]); built+=1
# 2) directories
def put(fn,tag,block):
    p=ROOT+'/p/'+fn; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--%s-->.*?<!--/%s-->'%(tag,tag),'',s,flags=re.S)
    k=s.rfind('</div>\n<!--SHR-->')
    if k<0: print('no anchor',fn); return
    s=s[:k]+'<!--%s-->%s<!--/%s-->'%(tag,block,tag)+s[k:]; open(p,'w',encoding='utf8').write(s)
byreg={}
for tid,nm,sq,cid,cn,reg,cs in teams: byreg.setdefault(reg,[]).append((tid,nm,sq,cid,cn))
tb=''; cb=''
for reg in sorted(byreg):
    rn=regname(reg,'r8:' if reg==8 else '')
    tb+='<h2>%s</h2>'%E(rn)
    cb+='<h2>%s (%d)</h2><div class="tw"><table><thead><tr><th>النادي</th><th>المنطقة</th><th>الفرق</th></tr></thead><tbody>'%(E(rn),len({x[3] for x in byreg[reg]}))
    seen={}
    for tid,nm,sq,cid,cn in byreg[reg]:
        tb+='<h3 class="wp-block-heading" id="team-r%d-%d"><a class="tl" href="%s">%s</a></h3>'%(reg,tid,slugs[tid],E(nm))
        seen.setdefault(cid,[cn,slugs[tid],0]); seen[cid][2]+=1
    for cid,(cn,sl,k) in seen.items(): cb+='<tr><td><a href="%s">%s</a></td><td>%s</td><td>%d</td></tr>'%(sl,E(cn),E(rn),k)
    cb+='</tbody></table></div>'
put('teams.html','RT',tb); put('clubs.html','RT',cb)
print('team pages',built)
