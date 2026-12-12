# -*- coding: utf-8 -*-
# English clubs directory /en/p/en-clubs.html from the DB (names_en layer; names flagged 'translit' are literal and pending owner review). Hooked in daily.sh. Usage: en_clubs_dir.py [ROOT]
import os,sys,sqlite3,re,html,collections,en_names
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E_=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
RN={r[0]:(r[1] or r[2]) for r in db.execute("select id,name_en,name_ar from regions")}
NE={r[0]:r[1] for r in db.execute("select id,name_en from names_en where kind='club'")}
def NK(x):
    x=en_names.N(x); x=re.sub(r'\(.*?\)','',x); x=re.sub(r'\b(ا|ب|1|2)$','',x.strip()); x=re.sub(r'\bال','',x); return re.sub(r'\s+',' ',x).strip()
G=collections.OrderedDict()
for c in db.execute("select * from clubs"):
    k=c['master_club_code'] or NK(c['name_ar'])
    g=G.setdefault(k,{'name':c['name_ar'],'ids':[],'reg':collections.Counter(),'rep':c})
    g['ids'].append(c['id'])
    if c['region_id']: g['reg'][c['region_id']]+=1
    if len(c['name_ar'])<len(g['name']) and '(' not in c['name_ar']: g['name']=c['name_ar']; g['rep']=c
for g in G.values():
    g['en']=re.sub(r'\s*\(.*?\)','',NE.get(g['rep']['id']) or g['name']).strip()
    g['name']=re.sub(r'\s*\(.*?\)','',g['name']).strip()
    g['zone']=g['reg'].most_common(1)[0][0] if g['reg'] else None
    q=','.join('?'*len(g['ids']))
    g['teams']=db.execute("select count(*) from teams where club_id in (%s)"%q,g['ids']).fetchone()[0]
    rows=db.execute("select distinct tn.name_ar tname,a.code,a.max_age from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id join age_groups a on a.id=tn.age_group_id where t.club_id in (%s) and tn.season_id=1"%q,g['ids']).fetchall()
    g['ty']=set();g['sex']=set();g['nat']=bool(db.execute("select 1 from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id where t.club_id in (%s) and tn.region_id=8 and tn.season_id=1"%q,g['ids']).fetchone())
    for r in rows:
        n=r['tname']
        if 'الممتاز ب' in n: g['ty'].add('Premier B')
        elif 'الممتاز' in n: g['ty'].add('Premier')
        if 'الدرجة الأولى' in n: g['ty'].add('First Division')
        if r['max_age']<99: g['ty'].add('Youth')
        g['sex'].add('Girls' if ('girls' in r['code'] or 'women' in r['code']) else 'Boys')
    r=db.execute("select l.page_slug from team_page_link l join teams t on t.id=l.team_id where l.lang='en' and l.ctx='main' and t.club_id in (%s) limit 1"%q,g['ids']).fetchone()
    g['href']=r[0] if r else ''
    if not g['href']:
        for cid in g['ids']:
            if os.path.exists(ROOT+'/en/p/club-c%d.html'%cid): g['href']='club-c%d.html'%cid; break
    if not g['href']:
        for cid in g['ids']:
            if os.path.exists(ROOT+'/p/club-c%d.html'%cid): g['href']='../p/club-c%d.html'%cid; break
def key(n): return re.sub(r'^(El|Al) ','',n).lower()
L=sorted(G.values(),key=lambda g:key(g['en']))
nteam=db.execute("select count(*) from teams").fetchone()[0]
zones=collections.Counter(g['zone'] for g in L if g['zone'] and g['zone'] not in (8,13))
def letter(n): return (key(n)[:1] or '#').upper()
def card(g):
    z=RN.get(g['zone'],'Unassigned') if g['zone'] and g['zone']!=8 else 'Unassigned'
    return '<a class="cc"%s data-z="%s" data-t="%s" data-s="%s" data-l="%s" data-n="%s"><b>%s</b><small>%s</small><small>%d %s</small></a>'%((' href="%s"'%g['href']) if g['href'] else '',g['zone'] or 0,'|'.join(sorted(g['ty'])),'|'.join(sorted(g['sex'])),letter(g['en']),E_(g['en']+' '+g['name']),E_(g['en']),E_(z),g['teams'],'team' if g['teams']==1 else 'teams')
ar=open(ROOT+'/p/clubs.html',encoding='utf8').read()
CSS=re.search(r'<style>\.cp\{.*?</style>',ar,re.S).group(0).replace('direction:rtl;text-align:right','direction:ltr;text-align:left')
JS=re.search(r'<script>\(function\(\)\{var f=\{z:.*?</script>',ar,re.S).group(0).replace("return x.replace(/[أإآ]/g,'ا').replace(/ة/g,'ه')","return x.toLowerCase()")
nat=[g for g in L if g['nat']]
letters=sorted({letter(g['en']) for g in L})
zonecards=''.join('<a class="zc" href="#all" data-zc="%d"><b>%s</b><small>%d clubs</small></a>'%(z,E_(RN[z]),n) for z,n in sorted(zones.items(),key=lambda x:-x[1]) if z in RN)
body='<div class="cp">'+CSS+'<div class="hero"><h1>Egyptian Basketball Clubs Directory</h1><p>Clubs, teams and leagues across Egypt</p><input id="sb" class="sb" type="search" placeholder="Search for a club..."><div class="st"><div><b>%d</b>Clubs</div><div><b>%d</b>Teams</div><div><b>%d</b>Zones</div></div></div>'%(len(L),nteam,len(zones))
body+='<h2>Clubs by zone</h2><div class="zg">%s</div>'%zonecards
if nat: body+='<h2>National league clubs</h2><div class="cg">%s</div>'%''.join(card(g) for g in nat)
body+='<h2 id="all">All clubs (<span id="cnt">%d</span>)</h2><div class="ft"><select data-f="z"><option value="">All zones</option>%s</select><select data-f="t"><option value="">All levels</option>%s</select><button data-f="s" data-v="Boys">Boys</button><button data-f="s" data-v="Girls">Girls</button></div>'%(len(L),''.join('<option value="%d">%s</option>'%(z,E_(RN[z])) for z in sorted(zones) if z in RN),''.join('<option>%s</option>'%t for t in ('Premier','Premier B','First Division','Youth')))
body+='<div class="lt" style="margin:10px 0">%s</div><div class="cg">%s</div>'%(''.join('<button data-f="l" data-v="%s">%s</button>'%(l,l) for l in letters),''.join(card(g) for g in L))
body+='<p class="mt">Figures come from the site database and update automatically. English club names are a literal translation of the Arabic names and are being reviewed.</p></div>'+JS
s=open(ROOT+'/en/p/en-z-beheira.html',encoding='utf8').read()
a=s.find("<div class='post-body"); a=s.find('>',a)+1; b=s.find("<div class='post-bottom'")
bar='<div class="nsh">'
b0=s.rfind('</div>',a,b)  # keep the share bar that closes the body
sh=s[s.find('<div class="nsh"',a):b] if '<div class="nsh"' in s[a:b] else ''
out=s[:a]+body+sh+s[b:]
out=out.replace('Beheira Region | Egy Basketball','Egyptian Basketball Clubs Directory | Egy Basketball').replace('en-z-beheira.html','en-clubs.html').replace('z-beheira.html','clubs.html').replace('pen-z-beheira','pen-clubs')
out=re.sub(r"(<h1 class='post-title[^>]*>)[^<]*",lambda m:m.group(1)+'Clubs Directory',out,count=1)
open(ROOT+'/en/p/en-clubs.html','w',encoding='utf8').write(out)
print(len(L),nteam,len(zones),len(nat))
