# -*- coding: utf-8 -*-
"""English minimal club pages (en/p/club-c<id>.html) for every club that has a generated Arabic club-c page. DB-driven, idempotent. Usage: club_missing_en.py ROOT"""
import sys,os,re,html,sqlite3,datetime
sys.path.insert(0,'/tmp/central');import en_names as EN
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E_=html.escape
d=sqlite3.connect('/tmp/central/multi_v3.db')
NE={}
for k,i,n in d.execute("select kind,id,name_en from names_en"): NE[(k,i)]=n
RE_=dict(d.execute("select id,name_en from regions"))
s0=open(ROOT+'/en/p/club-al-maadi.html',encoding='utf8').read()
h=s0.find('<h1 class="pt">');e=s0.find('<!--SQ-END--></div>')+len('<!--SQ-END--></div>')
head,tail=s0[:h],s0[e:]
n=0
SKIP=set()
try: SKIP={int(x) for x in open('/tmp/central/club_skip_ids.txt') if x.strip()}
except OSError: pass
for cid,nm,reg in d.execute("select id,name_ar,region_id from clubs").fetchall():
    if cid in SKIP: continue  # hidden duplicate (owner decision 2026-12-03 via Main)
    if not os.path.exists(ROOT+'/p/club-c%d.html'%cid): continue
    en=NE.get(('club',cid)) or EN.team(nm)
    teams=d.execute("select id,name_ar,squad_label from teams where club_id=?",(cid,)).fetchall()
    tn=lambda t:NE.get(('team',t[0])) or EN.team(t[1])
    B='<h1 class="pt">%s</h1><p>%s is a basketball club%s.</p>'%(E_(en),E_(en),(' in the %s zone'%E_(RE_[reg])) if RE_.get(reg) else '')
    items=[];seen=set()
    for t in teams:
        for r in d.execute("select distinct tr.id,tr.name_ar from tournament_teams tt join tournaments tr on tr.id=tt.tournament_id where tt.team_id=?",(t[0],)):
            if (t[0],r[0]) in seen: continue
            seen.add((t[0],r[0]));items.append('<li>%s in %s</li>'%(E_(tn(t)),E_(NE.get(('tournament',r[0])) or EN.tournament(r[1]))))
    if items: B+='<h2>Teams and competitions</h2><ul>'+''.join(items)+'</ul>'
    ids=[t[0] for t in teams]
    if ids:
        ph=','.join('?'*len(ids))
        fx=d.execute("select m.match_date,ta.id,ta.name_ar,tb.id,tb.name_ar from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where (m.team_a_id in (%s) or m.team_b_id in (%s)) and m.match_date>=? and m.score_a is null order by m.match_date limit 12"%(ph,ph),ids+ids+[datetime.date.today().isoformat()]).fetchall()
        if fx:
            B+='<h2>Upcoming fixtures</h2><ul>'+''.join('<li>%s: %s vs %s</li>'%(m[0],E_(NE.get(('team',m[1])) or EN.team(m[2])),E_(NE.get(('team',m[3])) or EN.team(m[4]))) for m in fx)+'</ul>'
    _cv=[]
    try:
        for _pid,_pn,_pm in d.execute("select vp.id,coalesce(cv.name_en,vp.name_ar),vp.map_url from club_venues cv join venue_places vp on vp.id=cv.place_id where cv.club_id=? order by vp.id",(cid,)):
            _nm=_pn
            _x='<a href="en-v-%d.html">%s</a>'%(_pid,E_(_nm)) if os.path.exists(ROOT+'/en/p/en-v-%d.html'%_pid) else E_(_nm)
            if _pm: _x+=' - <a href="%s" target="_blank" rel="noopener">Map location</a>'%E_(_pm)
            _cv.append('<li>'+_x+'</li>')
    except Exception: pass
    if _cv: B+='<h2>Club venues</h2><ul>'+''.join(_cv)+'</ul>'
    B+='<p><a href="en-clubs.html">All clubs</a> | <a href="../../p/club-c%d.html">Arabic page</a></p>'%cid
    B+='<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">Youth and player protection policies: <a href="/p/safety-girls-code-en.html">2025 Code of Conduct for protecting players and girls</a> — binding rules for clubs and sports facilities, and official complaint channels.</p>'

    fn='club-c%d.html'%cid
    pg=head+B+'</div>'+tail
    ttl='%s Club: teams, results and fixtures | Egy Basketball'%en
    pg=pg.replace('Al-Maadi Club: teams, results and fixtures | Egy Basketball',ttl).replace('Al-Maadi Club: teams, results and fixtures',E_(ttl.split(' | ')[0]))
    pg=pg.replace('club-al-maadi.html',fn).replace('pclub-al-maadi','p/club-c%d'%cid)
    pg=pg.replace('Al-Maadi',E_(en))
    open(ROOT+'/en/p/'+fn,'w',encoding='utf8').write(pg);n+=1
print('en club pages',n)
