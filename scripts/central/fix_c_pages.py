# -*- coding: utf-8 -*-
# Fix c-*.html: (1) correct stage anchors id="st<sid>" from the matches each accordion contains;
# (2) move finished matches out of the upcoming accordion into their stage results accordion.
import re,sqlite3,sys,glob,datetime
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
MINFO={}
for m in c.execute("""select m.id,m.status,m.score_a,m.score_b,m.stage_id,m.match_date,s.name_ar sn
 from matches m left join stages s on s.id=m.stage_id"""):
    MINFO[m['id']]=dict(m)
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
CARD=re.compile(r'<div class="mc(?: done)?" data-mu="m-(\d+)\.html"><small>.*?</small><div class="vs">.*?</div><small>.*?</small></div>',re.S)
def done_card(card,mid):
    mi=MINFO[mid]
    out=card.replace('class="mc"','class="mc done"',1)
    out=out.replace('</span> × <span class="tl">','</span> <span class="sc" dir="ltr">%d - %d</span> <span class="tl">'%(mi['score_a'],mi['score_b']),1)
    i=out.rfind('<small>')
    return out[:i]+'<small><span class="fin">انتهت</span> | '+out[i+7:]
def dlabel(iso):
    d=datetime.date.fromisoformat(iso)
    return '%s %02d/%02d'%(WD[d.weekday()],d.day,d.month)
def find_balanced(s,start):
    p=start;n=0
    while True:
        a=s.find('<details',p); b=s.find('</details>',p)
        if b<0: return -1
        if a>=0 and a<b: n+=1; p=a+8
        else: n-=1; p=b+10
        if n==0: return p
report={}
for f in sorted(glob.glob(R+'/p/c-*.html')):
    s=open(f,encoding='utf8').read()
    # --- pass 1: fix stage anchors from contained match ids
    out=[];pos=0
    for m in re.finditer(r'<details class="grp stg" id="st(\d+)"><summary><a class="shl" href="#st\d+">(.*?)</a></summary>',s):
        send=find_balanced(s,m.start())
        seg=s[m.start():send]
        cm=CARD.search(seg)
        sid=MINFO[int(cm.group(1))]['stage_id'] if cm and MINFO.get(int(cm.group(1))) else None
        if sid and sid!=int(m.group(1)):
            news=s[m.start():m.start()+200]
            new_open='<details class="grp stg" id="st%d"><summary><a class="shl" href="#st%d">'%(sid,sid)
            old_open=re.match(r'<details class="grp stg" id="st\d+"><summary><a class="shl" href="#st\d+">',s[m.start():]).group(0)
            s=s[:m.start()]+new_open+s[m.start()+len(old_open):]
            report.setdefault(f.split('/')[-1],[]).append('anchor st%s->st%s'%(m.group(1),sid))
            break  # positions shifted; restart loop below
    # loop until no more changes (simple iterative)
    for _ in range(12):
        mm=re.search(r'<details class="grp stg" id="st(\d+)"><summary><a class="shl" href="#st\d+">',s)
        changed=False
        for m in re.finditer(r'<details class="grp stg" id="st(\d+)"><summary><a class="shl" href="#st\d+">',s):
            send=find_balanced(s,m.start())
            cm=CARD.search(s[m.start():send])
            sid=MINFO[int(cm.group(1))]['stage_id'] if cm and MINFO.get(int(cm.group(1))) else None
            if sid and sid!=int(m.group(1)):
                old_open=m.group(0)
                new_open='<details class="grp stg" id="st%d"><summary><a class="shl" href="#st%d">'%(sid,sid)
                s=s[:m.start()]+new_open+s[m.start()+len(old_open):]
                report.setdefault(f.split('/')[-1],[]).append('anchor st%s->st%s'%(m.group(1),sid))
                changed=True; break
        if not changed: break
    # --- pass 2: move finished cards out of upcoming
    um=re.search(r'<details class="grp" open><summary>المباريات القادمة \(\d+\)</summary><div class="gin">',s)
    moved=0
    if um:
        uend=find_balanced(s,um.start())
        ublock=s[um.start():uend]
        keep=[]; move=[]
        for cm in CARD.finditer(ublock):
            mid=int(cm.group(1)); mi=MINFO.get(mid)
            if mi and mi['status']=='finished' and mi['score_a'] is not None and mi['sn']:
                move.append((mi['sn'],mi['match_date'],done_card(cm.group(0),mid),mid)); moved+=1
            else:
                # keep original date label from its group summary
                keep.append(cm.group(0))
        # rebuild keepers grouped by their original date-group summary
        keep_dates={}
        for dm in re.finditer(r'<details class="grp dt" open><summary>([^<]+) \(\d+\)</summary><div class="gin"><div class="mcl">(.*?)</div></div></details>',ublock,re.S):
            dl=dm.group(1)
            for cm in CARD.finditer(dm.group(2)):
                mid=int(cm.group(1)); mi=MINFO.get(mid)
                if not(mi and mi['status']=='finished' and mi['score_a'] is not None and mi['sn']):
                    keep_dates.setdefault(dl,[]).append(cm.group(0))
        if keep_dates:
            tot=sum(len(v) for v in keep_dates.values())
            nb='<details class="grp" open><summary>المباريات القادمة (%d)</summary><div class="gin">'%tot
            def _k(x):
                try:
                    d=x.rsplit(' ',1)[1].split('/'); return (int(d[1]),int(d[0]))
                except Exception: return (99,99)
            for dl in sorted(keep_dates.keys(),key=_k):
                nb+='<details class="grp dt" open><summary>%s (%d)</summary><div class="gin"><div class="mcl">%s</div></div></details>'%(dl,len(keep_dates[dl]),''.join(keep_dates[dl]))
            nb+='</div></details>'
            s=s[:um.start()]+nb+s[uend:]
        else:
            s=s[:um.start()]+s[uend:]
        # insert each moved card
        for sn,iso,card,mid in move:
            sm=re.search(r'<details class="grp stg" id="st\d+"><summary><a class="shl" href="#st\d+">%s \((\d+)\)</a></summary><div class="gin">'%re.escape(sn),s)
            if not sm:
                report.setdefault(f.split('/')[-1],[]).append('NOSTAGE %s m%d'%(sn,mid)); continue
            send=find_balanced(s,sm.start()); seg=s[sm.start():send]
            mm=re.search(r'<details class="grp"><summary>المباريات \((\d+)\)</summary><div class="gin">',seg)
            if not mm:
                report.setdefault(f.split('/')[-1],[]).append('NOMATCHBLK %s m%d'%(sn,mid)); continue
            mend=find_balanced(seg,mm.start()); mblk=seg[mm.start():mend]
            lab=dlabel(iso)
            ex=re.search(r'<details class="grp dt"><summary>%s \((\d+)\)</summary><div class="gin"><div class="mcl">(.*?)</div></div></details>'%re.escape(lab),mblk,re.S)
            if ex:
                nb='<details class="grp dt"><summary>%s (%d)</summary><div class="gin"><div class="mcl">%s%s</div></div></details>'%(lab,int(ex.group(1))+1,ex.group(2),card)
                mblk=mblk[:ex.start()]+nb+mblk[ex.end():]
            else:
                ng='<details class="grp dt"><summary>%s (1)</summary><div class="gin"><div class="mcl">%s</div></div></details>'%(lab,card)
                ins=mblk.rfind('</div></details>')
                mdy=iso[5:7]+iso[8:10]
                for g in re.finditer(r'<details class="grp dt"><summary>[^<]*(\d{2})/(\d{2}) \(\d+\)</summary>',mblk):
                    if (g.group(2)+g.group(1))>mdy: ins=g.start(); break
                mblk=mblk[:ins]+ng+mblk[ins:]
            mblk=re.sub(r'المباريات \(\d+\)</summary>',lambda x:'المباريات (%d)</summary>'%(int(mm.group(1))+1),mblk,1)
            seg=seg[:mm.start()]+mblk+seg[mend:]
            seg=re.sub(r'(%s) \(\d+\)(</a></summary>)'%re.escape(sn),lambda x:'%s (%d)%s'%(sn,int(sm.group(1))+1,x.group(2)),seg,1)
            s=s[:sm.start()]+seg+s[send:]
    # pass 3: tables visible - open stage accordions and standings blocks
    s=re.sub(r'<details class="grp stg"( id="st\d+")>','<details class="grp stg"\\1 open>',s)
    s=s.replace('<details class="grp"><summary>الترتيب</summary>','<details class="grp" open><summary>الترتيب</summary>')
    if moved: report.setdefault(f.split('/')[-1],[]).append('moved %d'%moved)
    open(f,'w',encoding='utf8').write(s)
import json; print(json.dumps(report,ensure_ascii=False,indent=1))
