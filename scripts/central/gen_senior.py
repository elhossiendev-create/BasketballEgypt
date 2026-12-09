from match_state import state_label
# -*- coding: utf-8 -*-
"""Regenerate the senior-league blocks (Premier B women, First Division men) in the live pages FROM THE CENTRAL DB.
usage: gen_senior.py DBPATH ROOT [--before]   --before: ignore the matches added on 2026-11-29 (used to prove the generator reproduces the live pages).
Guard: only the <details id="d-premier-b-women"|"d-first-men"> blocks (and the women's day block in matches) are replaced; anything else is untouched."""
import sys,re,sqlite3,html,datetime as dt
DB,ROOT=sys.argv[1],sys.argv[2]; BEFORE='--before' in sys.argv
db=sqlite3.connect('file:%s?mode=ro'%DB,uri=True)
E=lambda s:html.escape(s,quote=False)
S3='style="border:1px solid #bbb;padding:3px"'; S4='style="border:1px solid #bbb;padding:4px"'
def rd(f): return open(ROOT+'/'+f,encoding='utf8').read()
def wr(f,s): open(ROOT+'/'+f,'w',encoding='utf8').write(s)
def blk(x,i): return re.search(r'<details class="grp" id="%s">.*?</details>'%i,x,re.S)
TID={n:i for i,n in db.execute("select id,name_ar from tournaments where region_id=8")}
TM=TID['الدرجة الأولى رجال']; TW=TID['الدوري الممتاز (ب) سيدات']
def link(t,lang,ctx,fallback='main'):
    r=db.execute("select name,page_slug from team_page_link where team_id=? and lang=? and ctx=?",(t,lang,ctx)).fetchone() or db.execute("select name,page_slug from team_page_link where team_id=? and lang=? limit 1",(t,lang)).fetchone()
    return r
def cell(t,lang,ctx):
    n,s=link(t,lang,ctx); return '<a class="tl" href="%s">%s</a>'%(s,E(n)) if s else E(n)
def stage_ids(tid): return [r[0] for r in db.execute("select id from stages where tournament_id=? order by ordinal",(tid,))]
def table_standings(tid):
    """-> {group_ordinal: (label_date, [rows])} rows=(rank,team_id,p,w,l,pf,pa,diff,pts)"""
    out={}
    s2=stage_ids(tid)[1]
    for g,go in db.execute("select g.id,g.ordinal from groups g join stages s on s.id=g.stage_id where s.tournament_id=? and s.ordinal=2 order by g.ordinal",(tid,)).fetchall():
        gl=db.execute("select name_ar from groups where id=?",(g,)).fetchone()[0]
        base={}
        for rk,nm,p,w,l,f,a,d,pt,note in db.execute("select rank,team_name,played,wins,losses,pf,pa,diff,pts,note from imported_standings where tournament_id=? and group_label=? order by rank",(tid,gl)):
            t=db.execute("select t.id from teams t join group_teams gt on gt.team_id=t.id where gt.group_id=? and t.name_ar=?",(g,nm)).fetchone()[0]
            base[t]=[rk,t,p,w,l,f,a,d,pt]; asof=re.search(r'as_of=([\d-]+)',note).group(1) if 'as_of=' in note else None
        ms=[] if BEFORE else db.execute("select team_a_id,team_b_id,score_a,score_b from matches where group_id=? and stage_id=? and status='finished'",(g,s2)).fetchall()
        for a,b,sa,sb in ms:
            for t,f,c in ((a,sa,sb),(b,sb,sa)):
                r=base[t]; r[2]+=1; r[3]+=(f>c); r[4]+=(f<c); r[5]+=f; r[6]+=c; r[7]=r[5]-r[6]; r[8]+=2 if f>c else 1
        rows=list(base.values())
        if ms:
            rows.sort(key=lambda r:(-r[8],-r[7],-r[5]))
            for i,r in enumerate(rows,1): r[0]=i
            if asof: asof='2026-11-28'
        else: rows.sort(key=lambda r:r[0])
        out[go]=(asof,[tuple(r) for r in rows])
    return out
def dmy(iso): d=dt.date.fromisoformat(iso); return '%02d-%02d-%d'%(d.day,d.month,d.year)
def rows_html(rows,lang,ctx,style):
    o=''
    for r in rows:
        o+='<tr><td %s>%d</td><td %s>%s</td>%s</tr>'%(style,r[0],style,cell(r[1],lang,ctx),''.join('<td %s>%s</td>'%(style,v) for v in r[2:]))
    return o
# ---------------- men standings: patch tbody rows + group date labels
def men_standings(lang):
    f='p/standings.html' if lang=='ar' else 'en/p/en-standings.html'; x=rd(f); m=blk(x,'d-first-men'); b=m.group(0)
    st=table_standings(TM)
    tbs=list(re.finditer(r'<tbody>.*?</tbody>',b,re.S)); assert len(tbs)==4
    nb=b
    for go in (4,3,2,1):
        asof,rows=st[go]; t=tbs[go-1]
        nb=nb[:t.start()]+'<tbody>'+rows_html(rows,lang,'standings',S3)+'</tbody>'+nb[t.end():]
    for go in (1,2,3,4):
        asof,_=st[go]; pat=(r'(المجموعة %s \(حتى )[\d-]+(\))'%['الأولى','الثانية','الثالثة','الرابعة'][go-1]) if lang=='ar' else (r'(Group %d \(as of )[\d-]+(\))'%go)
        nb,n=re.subn(pat,lambda mm:mm.group(1)+dmy(asof)+mm.group(2),nb); assert n==1
    wr(f,x[:m.start()]+nb+x[m.end():])
# ---------------- men results: rebuild day tables from DB
def men_results(lang):
    f='p/results.html' if lang=='ar' else 'en/p/en-results.html'; x=rd(f); m=blk(x,'d-first-men'); b=m.group(0)
    ms=db.execute("select m.id,m.match_date,m.team_a_id,m.team_b_id,m.score_a,m.score_b,m.status,m.notes from matches m where m.tournament_id=? order by m.id",(TM,)).fetchall()
    days={}
    for mid,d,a,bb,sa,sb,stt,notes in ms:
        pass
    for mid,d,a,bb,sa,sb,stt,notes in ms:
        new='new_' in (notes or '')
        sched=re.search(r'scheduled=([\d-]+)',notes or '')
        eff=d or (sched.group(1) if sched else None)
        postponed=(stt=='postponed') or (BEFORE and new)
        days.setdefault(eff,[]).append((a,bb,sa,sb,postponed,(d is None and sched is not None),mid))
    # keep the original header + table frame from the live block
    tb=re.search(r'<div class="tw"><table.*?<tbody>',b,re.S).group(0)
    tail='</tbody></table></div>'
    parts=[]
    first=True
    for d in sorted(days,reverse=True):
        rows=''
        for a,bb,sa,sb,post,late,mid in days[d]:
            if post: sc='مؤجلة' if lang=='ar' else 'Postponed'
            else:
                core=('<span dir="ltr" style="unicode-bidi:isolate">%d - %d</span>'%(sb,sa)) if lang=='ar' else '%d - %d'%(sa,sb)
                sc=core+(('<br><small>مؤجلة من %s</small>'%('26/11')) if (late and lang=='ar') else (('<br><small>Postponed from 26/11</small>') if late else ''))
            def sc_(side,t):
                r=db.execute("select name,page_slug from match_side_link where match_id=? and lang=? and side=?",(mid,lang,side)).fetchone()
                return ('<a class="tl" href="%s">%s</a>'%(r[1],E(r[0])) if r[1] else E(r[0])) if r else cell(t,lang,'results')
            rows+='<tr><td %s>%s</td><td %s>%s</td><td %s>%s</td></tr>'%(S4,sc_('a',a),S4,sc,S4,sc_('b',bb))
        parts.append((d,rows))
    # headings: copy the two live headings by date
    hs={}
    for hm in re.finditer(r'(?:<span id="day-(\d{4}-\d\d-\d\d)"></span>)?<h3 class="wp-block-heading">(<a class="dl" href="[^"]*#day-(\d{4}-\d\d-\d\d)">.*?</h3>)',b,re.S): hs[hm.group(3)]=(hm.group(1),hm.group(2))
    head=b[:b.index('<div class="gin">')+len('<div class="gin">')]
    body=''
    for d,rows in parts:
        sp,h=hs[d]; body+=('<span id="day-%s"></span>'%sp if sp else '')+'<h3 class="wp-block-heading">'+h+tb+rows+tail
    nb=head+body+'</div></details>'
    wr(f,x[:m.start()]+nb+x[m.end():])
# ---------------- women Premier B
def wq(lang,key): 
    return link(key,lang,'main')
def women_blocks(lang):
    ar=lang=='ar'
    TH3='style="border:1px solid #bbb;padding:3px;background:#eee"'
    st=table_standings(TW)
    sf='p/standings.html' if ar else 'en/p/en-standings.html'; rf='p/results.html' if ar else 'en/p/en-results.html'; mf='p/matches.html' if ar else 'en/p/en-matches.html'
    x=rd(sf); m=blk(x,'d-premier-b-women'); b=m.group(0)
    wk=7 if BEFORE else 8
    nb=b
    tbs=list(re.finditer(r'<tbody>.*?</tbody>',b,re.S)); assert len(tbs)==2
    for go in (2,1):
        t=tbs[go-1]; nb=nb[:t.start()]+'<tbody>'+rows_html(st[go][1],lang,'main',S3)+'</tbody>'+nb[t.end():]
    nb=nb.replace('after week 7','after week %d'%wk).replace('بعد الأسبوع 7','بعد الأسبوع %d'%wk)
    if not BEFORE:
        nb=nb.replace('والأرقام بعد الأسبوع 8.','والأرقام بعد الأسبوع 8 (إياب).').replace('the numbers are after week 8.','the numbers are after week 8 (return leg).')
        nb=nb.replace('نقاطه 8.','نقاطه 10.').replace('so it has 8 points','so it has 10 points')
    wr(sf,x[:m.start()]+nb+x[m.end():])
    # results
    x=rd(rf); m=blk(x,'d-premier-b-women'); b=m.group(0)
    head=b[:b.index('<div class="gin">')+len('<div class="gin">')]
    thead=re.search(r'<thead>.*?</thead>',b,re.S).group(0); tdir=re.search(r'<table dir="(\w+)"',b).group(1)
    body=''
    for go,gname,gen in ((1,'المجموعة الأولى','Group 1'),(2,'المجموعة الثانية','Group 2')):
        g=db.execute("select g.id from groups g join stages s on s.id=g.stage_id where s.tournament_id=? and g.ordinal=? and s.ordinal=2",(TW,go)).fetchone()[0]
        ms=db.execute("select team_a_id,team_b_id,score_a,score_b,notes from matches where group_id=? and status='finished' order by id",(g,)).fetchall()
        if BEFORE: ms=[r for r in ms if 'new_' not in (r[4] or '')]
        if not ms: continue
        rows=''
        for a,bb,sa,sb,_ in ms:
            sc='<span dir="ltr" style="unicode-bidi:isolate">%s</span>'%(('%d - %d'%(sb,sa)) if ar else ('%d - %d'%(sa,sb)))
            rows+='<tr><td>%s</td><td>%s</td><td>%s</td></tr>'%(cell(a,lang,'main'),sc,cell(bb,lang,'main'))
        h3=('السبت 28/11/2026 | الأسبوع 8 (إياب) | '+gname) if ar else ('Sat 28/11/2026 | Week 8 (return leg) | '+gen)
        body+='<h3>%s</h3><div class="tw"><table dir="%s">%s<tbody>%s</tbody></table></div>'%(h3,tdir,thead,rows)
    wr(rf,x[:m.start()]+head+body+'</div></details>'+x[m.end():])
    # matches: status cells
    x=rd(mf); mm=re.search(r'<div class="day" id="m-premier-b-women".*?</table></div></div>',x,re.S); blkm=mm.group(0); nbm=blkm
    for a,bb,sa,sb,notes in db.execute("select team_a_id,team_b_id,score_a,score_b,notes from matches where tournament_id=? and status='finished'",(TW,)).fetchall():
        isnew='new_' in (notes or '')
        (an,_),(bn,_)=link(a,lang,'main'),link(bb,lang,'main')
        if BEFORE and isnew: st_=state_label('scheduled','1970-01-01',False,not ar)
        else: st_=('انتهت: %s %d - %d %s'%(an,sa,sb,bn)) if ar else ('Finished: %s %d - %d %s'%(an,sa,sb,bn))
        pat=re.compile(r'(<td>'+re.escape(cell(a,lang,'main'))+r' × '+re.escape(cell(bb,lang,'main'))+r'</td><td>)[^<]*(</td>)')
        nbm,n=pat.subn(lambda q:q.group(1)+st_+q.group(2),nbm); assert n==1,(an,bn)
    wr(mf,x[:mm.start()]+nbm+x[mm.end():])
for lang in ('ar','en'):
    men_standings(lang); men_results(lang); women_blocks(lang)
print('gen_senior done','before' if BEFORE else 'after')
