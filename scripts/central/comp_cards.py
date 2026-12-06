# -*- coding: utf-8 -*-
"""Replace the legacy match tables on competition pages (p/c-*.html) with the shared match card (match_card.card), per row, matched to the DB.
Rows that cannot be matched uniquely stay in a small table (no data lost). Idempotent."""
import re,sqlite3,sys,os,html
sys.path.insert(0,'/tmp/central')
import match_card as MC
MC.load_coaches();MC.load_stages()
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
import sys;sys.path.insert(0,"/tmp/central")
import team_link as TL
slug={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if sl and tid not in slug and os.path.exists(ROOT+'/p/'+sl): slug[tid]=sl
page2t={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar'"):
    if sl: page2t.setdefault(sl,set()).add(tid)
PLACE={}
for vid,mu in c.execute("select va.venue_id,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where va.venue_id is not null and vp.map_url is not null and vp.map_url!=''"): PLACE.setdefault(vid,mu)
name2t={}
for tid,n in c.execute("select id,name_ar from teams"): name2t.setdefault(n.strip(),set()).add(tid)
TRE=re.compile(r'<div class="tw"><table[^>]*>(?:(?!</table>).)*?الفريق الأول.*?</table></div>',re.S)
TRRE=re.compile(r'<tr(?: class="dr"[^>]*)?>.*?</tr>',re.S)
def txt(s): return html.unescape(re.sub(r'<[^>]+>','',s)).strip()
def tids(cell):
    m=re.search(r'href="(t-[^"]+)"',cell)
    if m and m.group(1) in page2t: return page2t[m.group(1)]
    return name2t.get(txt(cell),set())
n_rep=n_left=n_tab=0
for p in sorted(os.listdir(ROOT+'/p')):
    mm=re.match(r'c-(u\d+-(?:boys|girls))\.html$',p)
    if not mm: continue
    code=mm.group(1)
    tour=c.execute("select t.id,t.name_ar,s.label,ag.results_allowed from tournaments t join seasons s on s.id=t.season_id join age_groups ag on ag.id=t.age_group_id where t.region_id=2 and ag.code=?",(code,)).fetchone()
    if not tour: continue
    tid,tn,sea,ra=tour; label=(tn+' '+sea).strip()
    f=ROOT+'/p/'+p; s=open(f,encoding='utf8').read(); o=s
    def repl(m):
        global n_rep,n_left,n_tab
        blk=m.group(0);n_tab+=1
        date=None;cards=[];left=[];drow=''
        for r in TRRE.findall(blk):
            if 'class="dr"' in r.split('>')[0]:
                d=re.search(r'(\d{1,2})/(\d{1,2})',txt(r)); date=(int(d.group(2)),int(d.group(1))) if d else None; drow=r; continue
            tds=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)
            if not tds: continue
            if len(tds)<5:
                left.append(r);continue
            DBG=os.environ.get('DBG')
            A=tids(tds[0]);Bt=tids(tds[2]);sc=re.findall(r'(\d+)\s*-\s*(\d+)',txt(tds[1]))
            q=c.execute("select m.id,m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,m.team_a_id,ta.name_ar,m.team_b_id,tb.name_ar,m.venue_id,v.name_ar,v.map_url,m.stage_id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.tournament_id=? and m.match_date is not null and m.status in('scheduled','finished','postponed') and (? is null or (cast(substr(m.match_date,6,2) as int)=? and cast(substr(m.match_date,9,2) as int)=?))",(tid,date[0] if date else None,date[0] if date else 0,date[1] if date else 0)).fetchall()
            cand=[x for x in q if (x[7] in A and x[9] in Bt) or (x[7] in Bt and x[9] in A)]
            if (len(cand)>1 or not date) and sc:
                a,b=int(sc[0][0]),int(sc[0][1]); cand=[x for x in cand if (x[5],x[6]) in((a,b),(b,a))] or cand
            if len(cand)!=1:
                left.append(r)
                if DBG: print('UNMATCHED',p,date,txt(tds[0]),txt(tds[2]),len(cand),len(q),A,Bt)
                continue
            (mid,d_,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,sid_)=cand[0]
            fin=(stt=='finished' and sa is not None and sb is not None)
            scr=((None,None,False) if not ra else (sa,sb,bool(wo))) if fin else None
            _lb=MC.label_for(tid,sid_);_lb=(_lb if _lb!=tn else label)
            cards.append(MC.card(_lb,d_,tm,na,TL.get(ROOT,tid,ia,slug.get(ia)),nb,TL.get(ROOT,tid,ib,slug.get(ib)),vn,vmu or PLACE.get(vid),stt=='postponed',pref='',href='m-%d.html'%mid,score=scr,mid=mid,tids=(ia,ib)));n_rep+=1
        out='<div class="mcl">'+''.join(cards)+'</div>' if cards else ''
        if left:
            n_left+=len(left)
            hd=re.search(r'<thead>.*?</thead>',blk,re.S).group(0)
            tbl=re.search(r'<table[^>]*>',blk).group(0)
            out+='<div class="tw">'+tbl+hd+'<tbody>'+(drow+''.join(left))+'</tbody></table></div>'
        return out
    s=TRE.sub(repl,s)
    if s!=o and 'data-mcss="1"' not in s:
        s=s.replace('</head>',MC.CSS.replace('<style>','<style data-mcss="1">',1)+'</head>',1)
    if s!=o: open(f,'w',encoding='utf8').write(s)
print('comp_cards tables',n_tab,'rows->cards',n_rep,'left',n_left)
