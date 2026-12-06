# -*- coding: utf-8 -*-
"""DB-driven club pages for Cairo clubs that have no club page yet. Never overwrites an existing page."""
import sys,os,re,html,sqlite3
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sys.argv=['news_pages.py',ROOT]
src=open('/tmp/central/news_pages.py',encoding='utf8').read().split('\n')
exec('\n'.join(src[:104]),globals())
sys.path.insert(0,'/tmp/central');import en_fix,comp_link
SKIP=set()
try: SKIP={int(x) for x in open('/tmp/central/club_skip_ids.txt') if x.strip()}
except OSError: pass
E_=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
P=ROOT+'/p/'
VPL=dict(c.execute('select venue_id,place_id from venue_alias where venue_id is not null and place_id is not null').fetchall())
have={}
for f in os.listdir(P):
    if f.startswith('club-') and f.endswith('.html') and not re.match(r'club-c\d+\.html',f):
        m=re.search(r"<h1[^>]*>(.*?)</h1>",open(P+f,encoding='utf8').read(),re.S)
        if m: have.setdefault(en_fix.nz(re.sub(r'<[^>]+>','',m.group(1))),[]).append(f)
import datetime
AR=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
n=0
ZONE={2:'z-cairo.html',3:'z-alexandria.html',4:'z-giza.html',5:'z-beheira.html',6:'z-sharqia.html',7:'z-portsaid.html',9:'z-gharbia.html',10:'z-kfs.html',11:'z-assiut.html',12:'z-qlr.html',14:'z-dakahlia.html',15:'z-suez-ismailia.html'}
RN=dict(c.execute('select id,name_ar from regions').fetchall())
import collections
_g=collections.defaultdict(set)
for _r in c.execute('select name_ar,region_id from clubs where id in (select club_id from teams)'): _g[en_fix.nz(_r[0])].add(_r[1])
def _covered(cl):
    k=en_fix.nz(cl['name_ar']);fs=have.get(k)
    if not fs: return False
    if len(_g[k])<=1: return True
    # same name in several zones: the existing page belongs to Alexandria if club-alex-*, else Cairo
    if cl['region_id']==3: return any(f.startswith('club-alex-') for f in fs)
    if cl['region_id']==2: return any(not f.startswith('club-alex-') for f in fs)
    return False
for cl in c.execute("select * from clubs order by id").fetchall():
    if cl['id'] in SKIP: continue  # hidden duplicate of another club page (maintainer decision 2026-12-03, reversible: noindex only, data kept)
    if _covered(cl): continue
    zp=ZONE.get(cl['region_id'],'clubs.html');zn=('منطقة '+RN[cl['region_id']]) if cl['region_id'] in ZONE else 'دليل الأندية'
    teams=c.execute("select t.id,t.name_ar,t.squad_label from teams t where t.club_id=?",(cl['id'],)).fetchall()
    if not teams: continue
    fn='club-c%d.html'%cl['id']
    B='<p>%s نادٍ ضمن <a href="%s">%s</a>.</p>'%(E_(cl['name_ar']),zp,E_(zn))
    items=[];seen=set()
    for t in teams:
        for r in c.execute("select distinct tr.id,tr.name_ar from tournament_teams tt join tournaments tr on tr.id=tt.tournament_id where tt.team_id=?",(t['id'],)):
            if (t['id'],r[0]) in seen: continue
            seen.add((t['id'],r[0]));f=comp_link.get(ROOT,r[0])
            items.append('<li>%s في %s</li>'%(E_(t['name_ar']),('<a href="%s">%s</a>'%(f,E_(r[1]))) if f else E_(r[1])))
    if items: B+='<h2>الفرق والبطولات</h2><ul>'+''.join(items)+'</ul>'
    ids=[t['id'] for t in teams]
    ph=','.join('?'*len(ids))
    fx=c.execute("select m.match_date,m.match_time,ta.name_ar a,tb.name_ar b,v.id vid,v.name_ar vn,tr.id tid from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id join tournaments tr on tr.id=m.tournament_id left join venues v on v.id=m.venue_id where m.status='scheduled' and m.match_date is not null and (m.team_a_id in (%s) or m.team_b_id in (%s)) order by m.match_date,m.match_time limit 10"%(ph,ph),ids+ids).fetchall()
    if fx:
        B+='<h2>المباريات القادمة</h2><ul>'
        for m in fx:
            d=datetime.date.fromisoformat(m['match_date'])
            _pl=VPL.get(m['vid']);vv=('v-%d.html'%_pl) if _pl and os.path.exists(P+'v-%d.html'%_pl) else None
            B+='<li>%s %s: %s أمام %s%s</li>'%(AR[d.weekday()],m['match_date'],E_(m['a']),E_(m['b']),(' - <a href="%s">%s</a>'%(vv,E_(m['vn']))) if vv else '')
        B+='</ul>'
    PLC={en_fix.nz(r[1]):r for r in c.execute("select id,name_ar,lat,lon,map_url,loc_status from venue_places where lat is not null and gov=?",(RN.get(cl['region_id']),))}
    pl=PLC.get(en_fix.nz(cl['name_ar']))
    if pl and pl[5]=='verified':
        B+='<h2>الموقع</h2><p><a href="%s" target="_blank" rel="noopener">افتح موقع %s على خريطة جوجل</a></p><div style="margin:10px 0"><iframe title="خريطة %s" loading="lazy" src="https://maps.google.com/maps?q=%s,%s&z=16&output=embed" style="border:0;width:100%%;height:240px;border-radius:10px"></iframe></div>'%(E_(pl[4] or 'https://maps.google.com/?q=%s,%s'%(pl[2],pl[3])),E_(cl['name_ar']),E_(cl['name_ar']),pl[2],pl[3])
    _cv=[]
    try:
        for _pid,_pn,_pm in c.execute("select vp.id,vp.name_ar,vp.map_url from club_venues cv join venue_places vp on vp.id=cv.place_id where cv.club_id=? order by vp.id",(cl['id'],)):
            _x='<a href="v-%d.html">%s</a>'%(_pid,E_(_pn)) if os.path.exists(P+'v-%d.html'%_pid) else E_(_pn)
            if _pm: _x+=' - <a href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>'%E_(_pm)
            _cv.append('<li>'+_x+'</li>')
    except Exception: pass
    if _cv: B+='<h2>ملاعب النادي</h2><ul>'+''.join(_cv)+'</ul>'
    B+='<p><a href="%s">تابع النتائج والترتيب في %s</a></p>'%(zp,E_(zn))
    B+='<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">سياسات حماية الناشئين واللاعبات: <a href="safety-girls-code.html">مدونة السلوك 2025 لحماية اللاعبات والفتيات</a> — قواعد ملزمة للأندية والمنشآت الرياضية وقنوات الشكوى الرسمية.</p>'

    import news_links as _NL
    B+=_NL.share_row('https://egybasketball.com/p/'+fn,cl['name_ar']+' - '+zn,'ar')
    pg=mk(fn,cl['name_ar'],'صفحة نادي %s في %s: الفرق والبطولات والمباريات القادمة.'%(cl['name_ar'],zn),'<div class="nw">'+B+'</div>')
    open(P+fn,'w',encoding='utf8').write(pg);n+=1
print('club pages',n)
