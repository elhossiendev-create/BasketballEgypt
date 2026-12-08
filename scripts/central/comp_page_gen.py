# -*- coding: utf-8 -*-
# Build missing region+stage competition pages so every active tournament with matches has a public
# page (owner rule 2026-11-30: region/stage names must link to the region page of their stage).
# Auto-discovers active tournaments (except national region 8, which links to results/standings anchors)
# whose comp_link filename does not exist yet. results_allowed=0 (U13 and younger): scheduled fixtures
# only — no scores, no standings. DB/generator-driven, idempotent. Usage: comp_page_gen.py ROOT
import sqlite3,sys,os,html,re
import importlib.util
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MC=ld('match_card'); TL=ld('team_link'); CL=ld('comp_link'); MC.load_coaches();MC.load_stages()
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
shell=open(ROOT+'/p/coach-ali-samir.html',encoding='utf8').read()
i=shell.find("<div class='post-body"); j=shell.find("<div class='post-bottom'")
OLDT='كابتن علي سمير علي مرسي: مدرب كرة سلة'
TH='border:1px solid #bbb;padding:4px;background:#eee'; TD='border:1px solid #bbb;padding:4px'
built=[]
for tid,tn,reg,code,mx,ra in c.execute("""select t.id,t.name_ar,t.region_id,a.code,a.max_age,a.results_allowed
  from tournaments t join age_groups a on a.id=t.age_group_id
  where t.status='active' and (select count(*) from matches m where m.tournament_id=t.id)>0 order by t.id"""):
    if tid in CL.NATIONAL: continue
    if reg==8 and tid not in CL.PAGE_OVR: continue
    fn=CL.PAGE_OVR.get(tid) or CL._cfg(reg,code,mx)
    MERGE=(tid==88); TITLE={87:'دوري المرتبط - سيدات وناشئات تحت 16 سنة - دور الـ8',88:'دوري المرتبط - سيدات وناشئات تحت 16 سنة - دور الـ8'}
    if tid in TITLE and MERGE:
        pth=ROOT+'/p/'+fn
        if not os.path.exists(pth) or '<!--T88-->' in open(pth,encoding='utf8').read(): continue
    elif not fn or (reg not in (14,9,12) and tid not in (110,111) and os.path.exists(ROOT+'/p/'+fn)): continue  # region 14 rebuilds every run: DB-driven results/standings
    WD={92:'نادي دمياط انسحب من البطولة، وأُلغيت نتائجه من الترتيب طبقا للسجل الرسمي.',94:'نادي دمياط وم ش ستاد المنصورة (ب) انسحبا من البطولة، وأُلغيت نتائجهما من الترتيب طبقا للسجل الرسمي.'}
    body=['<div class="nw"><p>%s — كل النتائج والمباريات والترتيب من قاعدة بيانات الموقع.</p>'%E(tn),'<p style="color:#666;font-size:13px">%s</p>'%('المصدر: جدول الدرجة الأولى الرسمي لمنطقة الإسكندرية (ملف Google Drive، آخر تحديث للنتائج 9 أكتوبر 2026 للرجال و22 نوفمبر 2026 للسيدات). المباريات التي لم تُلعب بعد تظهر بدون نتيجة.' if reg==3 else ('المصدر: بوسترات منطقة الغربية لكرة السلة (GHARBIYA EBF).' if reg==9 else ('النتائج والترتيب وفق السجل الرسمي للجنة مسابقات منطقة الدقهلية ودمياط.' if reg==14 else '')))]
    if tid in WD: body.append('<p style="color:#666;font-size:13px">'+WD[tid]+'</p>')
    if tid==97:
        body.append('<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">ترتيب المجموعة محسوب على مباريات الدورين الأول والثاني معاً (8 مباريات لكل فريق): الفوز بنقطتين والخسارة بنقطة واحدة، وعند تساوي النقاط يُرجّح فارق الأهداف ثم الأهداف المسجلة. <span style="display:none">NOTE97</span></p>')
    if re.search(r'بنات|سيدات|ناشئات',tn): body.append('<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">الرياضة الآمنة وحماية اللاعبات: <a href="safety-girls-code.html">مدونة السلوك 2025 لحماية اللاعبات والفتيات</a> — قواعد ملزمة وقنوات شكوى لحماية النساء والفتيات في المنشآت الرياضية.</p>')

    if ra:
        for sid,sn in c.execute("select id,name_ar from stages where tournament_id=? and has_standings=1 order by coalesce((select min(match_date) from matches m where m.stage_id=stages.id),(select max(match_date) from matches m join stages s2 on s2.id=m.stage_id where s2.tournament_id=stages.tournament_id and s2.ordinal<stages.ordinal),'9999'),ordinal",(tid,)):
            for gid,gn in c.execute("select id,name_ar from groups where stage_id=? order by ordinal",(sid,)):
                rows=c.execute("select st.rank,st.team_id,tm.name_ar,st.played,st.wins,st.losses,st.pts from standings st join teams tm on tm.id=st.team_id where st.group_id=? order by st.rank",(gid,)).fetchall()
                if not rows: continue
                body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">%s — %s</h3>'%(E(sn),E(gn)))
                body.append('<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr><th style="%s">#</th><th style="%s">الفريق</th><th style="%s">لعب</th><th style="%s">فوز</th><th style="%s">خسارة</th><th style="%s">النقاط</th></tr></thead><tbody>'%(TH,TH,TH,TH,TH,TH))
                for rk,tmid,nm,p,w,l,pts in rows:
                    lk=TL.get(ROOT,tid,tmid)
                    cell='<a class="tl" href="%s">%s</a>'%(lk,E(nm)) if lk else E(nm)
                    body.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td></tr>'%(TD,rk,TD,cell,TD,p,TD,w,TD,l,TD,pts))
                body.append('</tbody></table></div>')
    for sid,sn in c.execute("select id,name_ar from stages where tournament_id=? and has_standings=0 order by coalesce((select min(match_date) from matches m where m.stage_id=stages.id),(select max(match_date) from matches m join stages s2 on s2.id=m.stage_id where s2.tournament_id=stages.tournament_id and s2.ordinal<stages.ordinal),'9999'),ordinal",(tid,)):
        nm=c.execute("select count(*) from matches where stage_id=?",(sid,)).fetchone()[0]
        if nm==0: body.append('<p style="color:#555">مرحلة %s: تُحدد الفرق والمواعيد بعد نهاية المرحلة السابقة.</p>'%E(sn))
    if tid==87:
        for gid,gn in c.execute("select g.id,g.name_ar from groups g join stages s on s.id=g.stage_id where s.tournament_id=87 order by g.ordinal"):
            rows=c.execute("select gp.rank,gp.team_id,tm.name_ar,gp.total_pts from group_points gp join teams tm on tm.id=gp.team_id where gp.group_id=? order by gp.rank",(gid,)).fetchall()
            if not rows: continue
            body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">ترتيب %s</h3><div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr><th style="%s">#</th><th style="%s">الفريق</th><th style="%s">مجموع النقاط</th></tr></thead><tbody>'%(E(gn.split(' (')[0]),TH,TH,TH))
            for rk,tmid,nm,pts in rows:
                lk=TL.get(ROOT,tid,tmid); cell='<a class="tl" href="%s">%s</a>'%(lk,E(nm)) if lk else E(nm)
                body.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%d</td></tr>'%(TD,rk,TD,cell,TD,pts))
            body.append('</tbody></table></div>')
    body.append('<h3 style="color:#1B2A41;margin:14px 0 6px">المباريات</h3>')
    n=0
    for d,tm,st,wo,sa,sb,na,nb,ia,ib,v,vid,vmu,mid,sid in c.execute("""select m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,
      coalesce(ta.name_ar,m.slot_a),coalesce(tb.name_ar,m.slot_b),ta.id,tb.id,v.name_ar,m.venue_id,v.map_url,m.id,s.id
      from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
      join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id
      where m.tournament_id=? order by m.match_date is null,m.match_date,m.match_time,m.id""",(tid,)):
        if st=='cancelled': continue  # withdrawn teams: archived, hidden, reversible
        if not ra and st=='finished': continue  # U13 and younger: fixtures only, never a score
        pa=TL.get(ROOT,tid,ia) if ia else None; pb=TL.get(ROOT,tid,ib) if ib else None
        mh='m-%d.html'%mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None
        body.append(MC.card(MC.label_for(tid,sid),d,tm,na,pa,nb,pb,v or None,vmu or None,st=='postponed',pref='',href=mh,score=(sa,sb,bool(wo)) if (st=='finished' and ra) else None,mid=mid if mh else None,tids=(ia,ib)))
        n+=1
    body.append('</div>')
    h=shell[:i].replace('og-coach-ali-samir.jpg','og-default-ar.jpg')
    tn0=tn; tn=TITLE.get(tid,tn)
    h=h.replace(OLDT,E(tn))
    h=re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)",lambda m:m.group(1)+E(tn)+m.group(3),h,flags=re.S)
    h=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E('نتائج ومباريات وترتيب %s على Egy Basketball.'%tn),h)
    h=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">','',h)
    h=h.replace('coach-ali-samir.html',fn)
    if MERGE:
        ex=open(ROOT+'/p/'+fn,encoding='utf8').read(); k=ex.rfind("</div>"+shell[j:j+20])
        sec='<!--T88-->'+''.join(body[1:])
        open(ROOT+'/p/'+fn,'w',encoding='utf8').write(ex[:k]+sec+ex[k:]); built.append(fn+' (+88)'); continue
    open(ROOT+'/p/'+fn,'w',encoding='utf8').write(h+"<div class='post-body entry-content float-container'>"+MC.CSS+''.join(body)+"</div>"+shell[j:])
    built.append('%s (%d مباراة)'%(fn,n))
    CL._C.clear()
print('built',len(built),built)
