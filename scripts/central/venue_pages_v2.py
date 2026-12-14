# -*- coding: utf-8 -*-
"""صفحات الملاعب: مكان ومنطقة + أرقام من الداتا + البطولات + جدول الماتشات + قسم تاريخ النادي (لو عندنا مصدر).
usage: venue_pages_v2.py ROOT [--apply] [--limit N] [--ids 1,2,3]
بيشتغل بعد gen_venue_pages_p1.py في البيلد الليلي."""
import re,sqlite3,sys,html,json,os,datetime
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); APPLY='--apply' in sys.argv
LIMIT=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else None
ONLY=set(int(x) for x in sys.argv[sys.argv.index('--ids')+1].split(',')) if '--ids' in sys.argv else None
HIST={}
hp=ROOT+'/data/club_history.json'
if os.path.exists(hp):
    HIST=json.load(open(hp,encoding='utf8'))
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
E=lambda s:html.escape(str(s),quote=False)
def dmy(d):
    try: return datetime.date.fromisoformat(d).strftime('%d/%m/%Y')
    except: return d or '—'
rows=c.execute("""select a.place_id pid,p.name_ar vname,p.gov,p.area,p.map_url,p.courts,
 m.id mid,m.match_date d,m.match_time tm,m.status st,m.score_a sa,m.score_b sb,m.is_walkover wo,
 ta.name_ar a,tb.name_ar b,t.name_ar tour,m.stage_id
 from matches m join venue_alias a on a.venue_id=m.venue_id and a.venue_id>0
 join venue_places p on p.id=a.place_id
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
 join tournaments t on t.id=m.tournament_id order by m.match_date,m.match_time""").fetchall()
V={}
for r in rows: V.setdefault(r['pid'],[]).append(r)
def score(r):
    if r['st']=='postponed': return 'مؤجل'
    if r['st']=='cancelled': return 'ألغيت'
    if r['sa'] is None: return 'لم تُلعب'
    return '%d - %d'%(r['sa'],r['sb'])
TD='<td style="border:1px solid #ddd;padding:6px">%s</td>'
def table(head,body):
    return ('<div style="overflow-x:auto"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
            '<thead><tr style="background:#1B2A41;color:#fff">'+''.join('<th style="padding:6px">%s</th>'%h for h in head)+
            '</tr></thead><tbody>'+body+'</tbody></table></div>')
def build(pid,ms):
    r0=ms[0]; vn=r0['vname']
    teams={}
    for m in ms:
        for t in (m['a'],m['b']): teams[t]=teams.get(t,0)+1
    top=sorted(teams.items(),key=lambda x:(-x[1],x[0]))[:1]
    topname,topn=top[0] if top else ('',0)
    tours={}
    for m in ms: tours[m['tour']]=tours.get(m['tour'],0)+1
    played=[m for m in ms if m['sa'] is not None]
    loc=[]
    if r0['area']: loc.append('منطقة %s'%E(r0['area']))
    if r0['gov']: loc.append('محافظة %s'%E(r0['gov']))
    locs='، '.join(loc) if loc else 'الموقع مش مسجل في الداتا'
    maplink=(' — <a href="%s" target="_blank" rel="noopener">📍 الخريطة</a>'%E(r0['map_url'])) if r0['map_url'] else ''
    b='<h2>المكان والمنطقة</h2><p>ملعب <b>%s</b> في %s%s.</p>'%(E(vn),locs,maplink)
    dated=[m for m in ms if m['d']]
    undated=len(ms)-len(dated)
    first=dated[0] if dated else ms[0]; last=dated[-1] if dated else ms[-1]
    b+='<h2>أرقام من الداتا</h2><ul>'
    b+='<li>عدد الماتشات المسجلة على الملعب: <b>%d</b>%s.</li>'%(len(ms),(' (منها %d منتهية)'%len(played)) if played else '')
    b+='<li>أول ماتش مسجل: <b>%s</b> — %s × %s.</li>'%(dmy(first['d']) if first['d'] else 'التاريخ غير معلن',E(first['a']),E(first['b']))
    b+='<li>آخر ماتش مسجل: <b>%s</b> — %s × %s.</li>'%(dmy(last['d']) if last['d'] else 'التاريخ غير معلن',E(last['a']),E(last['b']))
    if undated: b+='<li>وفيه <b>%d</b> ماتش على الملعب بتاريخ غير معلن لحد دلوقتي.</li>'%undated
    b+='<li>عدد الفرق المختلفة اللي لعبت عليه: <b>%d</b>.</li>'%len(teams)
    if topname: b+='<li>أكتر فريق لعب عليه: <b>%s</b> بـ<b>%d</b> ماتش.</li>'%(E(topname),topn)
    b+='</ul>'
    b+='<h2>البطولات اللي بتتلعب عليه</h2>'+table(['البطولة','عدد الماتشات'],
        ''.join('<tr>'+TD%E(k)+TD%n+'</tr>' for k,n in sorted(tours.items(),key=lambda x:-x[1])))
    b+='<h2>الماتشات على الملعب</h2>'+table(['التاريخ','الفريقين','النتيجة','البطولة'],
        ''.join('<tr>'+TD%dmy(m['d'])+TD%('<a href="m-%d.html">%s × %s</a>'%(m['mid'],E(m['a']),E(m['b'])))+TD%score(m)+TD%E(m['tour'])+'</tr>' for m in ms))
    h=HIST.get(topname)
    if h:
        b+='<h2>النادي الأساسي: %s</h2>'%E(topname)
        b+='<p>%s</p>'%h['text']
        b+='<p style="font-size:13px;color:#6b7280">المصدر: '+' · '.join('<a href="%s" target="_blank" rel="noopener">%s</a>'%(E(s['url']),E(s['label'])) for s in h['sources'])+'</p>'
    b+='<p style="font-size:14px"><a href="match-venues.html">كل الملاعب</a> · <a href="standings.html">جداول الترتيب</a> · <a href="matches.html">كل المباريات</a></p>'
    ld={"@context":"https://schema.org","@type":"SportsActivityLocation","name":vn,
        "address":{"@type":"PostalAddress","addressLocality":r0['area'] or r0['gov'] or '',"addressRegion":r0['gov'] or '',"addressCountry":"EG"}}
    if r0['map_url']: ld["hasMap"]=r0['map_url']
    b+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>'
    return b,topname,topn,len(ms)


def build_en(pid, ms):
    r0=ms[0]; vn=r0['vname']
    teams={}
    for m in ms:
        for t in (m['a'],m['b']): teams[t]=teams.get(t,0)+1
    top=sorted(teams.items(),key=lambda x:(-x[1],x[0]))[:1]
    topname,topn=top[0] if top else ('',0)
    tours={}
    for m in ms: tours[m['tour']]=tours.get(m['tour'],0)+1
    dated=[m for m in ms if m['d']]; undated=len(ms)-len(dated)
    first=dated[0] if dated else ms[0]; last=dated[-1] if dated else ms[-1]
    loc=[]
    if r0['area']: loc.append(r0['area'])
    if r0['gov']: loc.append(r0['gov']+' governorate')
    locs=', '.join(loc) if loc else 'location not recorded in the data'
    maplink=(' — <a href="%s" target="_blank" rel="noopener">Map</a>'%E(r0['map_url'])) if r0['map_url'] else ''
    b='<h2>Location and area</h2><p>Venue <b>%s</b>, %s%s.</p>'%(E(vn),locs,maplink)
    b+='<h2>Numbers from the data</h2><ul>'
    b+='<li>Matches recorded at this venue: <b>%d</b>.</li>'%len(ms)
    b+='<li>First recorded match: <b>%s</b> - %s v %s.</li>'%(dmy(first['d']) if first['d'] else 'date not announced',E(first['a']),E(first['b']))
    b+='<li>Latest recorded match: <b>%s</b> - %s v %s.</li>'%(dmy(last['d']) if last['d'] else 'date not announced',E(last['a']),E(last['b']))
    b+='<li>Different teams that played here: <b>%d</b>.</li>'%len(teams)
    if topname: b+='<li>Most frequent club: <b>%s</b> with <b>%d</b> matches.</li>'%(E(topname),topn)
    if undated: b+='<li>%d matches here have no announced date yet.</li>'%undated
    b+='</ul>'
    b+='<h2>Competitions played here</h2>'+table(['Competition','Matches'],''.join('<tr>'+TD%E(k)+TD%n+'</tr>' for k,n in sorted(tours.items(),key=lambda x:-x[1])))
    b+='<h2>Matches at this venue</h2>'+table(['Date','Teams','Score','Competition'],
        ''.join('<tr>'+TD%dmy(m['d'])+TD%('<a href="en-m-%d.html">%s v %s</a>'%(m['mid'],E(m['a']),E(m['b'])))+TD%score(m)+TD%E(m['tour'])+'</tr>' for m in ms))
    b+='<p style="font-size:14px"><a href="../../p/match-venues.html">All venues</a> · <a href="../../p/standings.html">Standings</a> · <a href="../../p/matches.html">All matches</a></p>'
    ld={"@context":"https://schema.org","@type":"SportsActivityLocation","name":vn,
        "address":{"@type":"PostalAddress","addressLocality":r0['area'] or r0['gov'] or '',"addressRegion":r0['gov'] or '',"addressCountry":"EG"}}
    if r0['map_url']: ld["hasMap"]=r0['map_url']
    b+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>'
    return b

done=0; hist_used=0
for pid,ms in sorted(V.items(), key=lambda x:-len(x[1])):
    if ONLY and pid not in ONLY: continue
    f=ROOT+'/p/v-%d.html'%pid
    if not os.path.exists(f): continue
    s=open(f,encoding='utf8').read()
    i=s.find("<div class='post-body"); j=s.find("<div class='post-bottom'")
    if i<0 or j<i: continue
    k=s.find('</style>',i)
    keep=s[i:k+8] if (k>0 and k<j) else s[i:i+s[i:].find('>')+1]
    body,topname,topn,n=build(pid,ms)
    if topname in HIST: hist_used+=1
    new=s[:i]+keep+body+'</div>'+s[j:]
    if APPLY: open(f,'w',encoding='utf8').write(new)
    ef=ROOT+'/en/p/en-v-%d.html'%pid
    if os.path.exists(ef):
        es=open(ef,encoding='utf8').read()
        ei=es.find("<div class='post-body"); ej=es.find("<div class='post-bottom'")
        ek=es.find('</style>',ei)
        ekeep=es[ei:ek+8] if (ek>0 and ek<ej) else es[ei:es.find('>',ei)+1]
        enew=es[:ei]+ekeep+build_en(pid,ms)+'</div>'+es[ej:]
        enew=re.sub(r'<title>(.*?)</title>','<title>%s: match venue | Egy Basketball</title>'%E(ms[0]['vname']),enew,count=1,flags=re.S)
        if APPLY: open(ef,'w',encoding='utf8').write(enew)
    done+=1
    if LIMIT and done>=LIMIT: break
print(('wrote' if APPLY else 'would write'),done,'venue pages; club-history section on',hist_used)
