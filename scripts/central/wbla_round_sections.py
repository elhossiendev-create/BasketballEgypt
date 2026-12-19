# Adds a «قبل النهائي» + «تصفية المراكز ٥–٨» block (cards, results/times) to the WBLA competition
# and results pages, driven by matches.round_ar. Idempotent via <!--WRS--> markers.
# Usage: wbla_round_sections.py [ROOT]
import sqlite3,sys,os,html,datetime
sys.path.insert(0,'/tmp/central')
from match_card import card,load_coaches,load_stages
load_coaches();load_stages()
import team_link as TL
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
slug={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if sl and tid not in slug and os.path.exists(ROOT+'/p/'+sl): slug[tid]=sl
T=[r[0] for r in c.execute("select id from tournaments where name_ar like '%WBLA%' or name_ar like '%إفريقيا للأندية%سيدات%'")] or [115]
TID=T[0]
SEC=[('قبل النهائي',('قبل النهائي',)),('تصفية المراكز ٥–٨',('تصفية المراكز ٥–٨',))]
def cards_for(rounds):
    out=''
    rows=c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,m.is_walkover,ta.name_ar,m.team_a_id,tb.name_ar,m.team_b_id,v.name_ar,m.venue_id
      from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
      where m.tournament_id=? and m.round_ar in (%s) order by m.match_date,m.match_time"""%','.join('?'*len(rounds)),(TID,)+rounds).fetchall()
    for mid,d,tm,st,sa,sb,wo,na,ia,nb,ib,vn,vid in rows:
        sc=((sa,sb,wo) if st=='finished' else None)
        lab='%s — %s'%('انتهت' if st=='finished' else '',d)
        href='m-%d.html'%mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None
        out+=card('', d, tm if tm and tm!='99:99' else None,
                  na or 'غير متاح', TL.get(ROOT,TID,ia,slug.get(ia)),
                  nb or 'غير متاح', TL.get(ROOT,TID,ib,slug.get(ib)),
                  vn, None, st=='postponed', 'p/', href, sc, mid)
    return out
blk='<!--WRS--><div class="wrs" dir="rtl">'
for title,rounds in SEC:
    cs=cards_for(rounds)
    if not cs: continue
    blk+='<h2 style="margin:18px 0 8px;font-size:20px;color:#1B2A41">%s</h2>%s'%(E(title),cs)
blk+='</div><!--/WRS-->'
import re
for p in ('p/wbla-2026-matches.html','p/wbla-2026-results.html'):
    fp=ROOT+'/'+p
    if not os.path.exists(fp): print('skip',p); continue
    s=open(fp,encoding='utf8').read()
    if '<!--WRS-->' in s:
        s=re.sub(r'<!--WRS-->.*?<!--/WRS-->',lambda m:blk,s,flags=re.S)
    else:
        i=s.find('<h2>النتائج') if p.endswith('results.html') else s.find('class="wm-bar')
        if i<0: print('no anchor',p); continue
        if p.endswith('results.html'):
            j=s.find('</h2>',i)+5
        else:
            j=s.rfind('<',0,i)
        s=s[:j]+blk+s[j:]
    open(fp,'w',encoding='utf8').write(s); print('blocked',p)
