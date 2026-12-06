# -*- coding: utf-8 -*-
"""Insert/refresh the standings block (same markup as the U14 pages) at the top of a competition page body.
Usage: u20_standings_block.py TOURNAMENT_ID PAGE [--en]"""
import re,sys,sqlite3,html,os
E=html.escape
TID=int(sys.argv[1]); PAGE=sys.argv[2]; EN='--en' in sys.argv
db=sqlite3.connect(os.environ.get('CENTRAL_DB','/tmp/central/multi_v3.db')); db.row_factory=sqlite3.Row
ROOT='/tmp/gm'
L={'ar':dict(h2='جدول ترتيب المراحل',note='محسوب من نتائج المراحل المسجلة في قاعدة بيانات الموقع: فوز 2 نقطة، خسارة 1، والترتيب بالنقاط ثم الفارق ثم النقاط المسجلة. الفريق اللي لسه ما لعبش بيظهر بـ0.',
             th=['#','الفريق','لعب','فاز','خسر','له','عليه','الفرق','النقاط']),
   'en':dict(h2='Standings',note='Computed from the results recorded in the site database: win 2 points, loss 1; ranking by points, then point difference, then points scored. A team that has not played yet shows 0.',
             th=['#','Team','P','W','L','PF','PA','Diff','Pts'])}
L=L['en' if EN else 'ar']
def clublink(team_id,name):
    r=db.execute("select t.club_id,c.name_ar from teams t left join clubs c on c.id=t.club_id where t.id=?",(team_id,)).fetchone()
    if r and r[0] and os.path.exists(ROOT+'/p/club-c%d.html'%r[0]):
        nm=r[1] or name
        return '<a class="tl" href="club-c%d.html">%s</a>'%(r[0],E(nm))
    return E(name)
stages=db.execute("""select distinct st.id,st.ordinal,st.name_ar from stages st join groups g on g.stage_id=st.id
                     join standings s on s.group_id=g.id where st.tournament_id=? order by st.ordinal""",(TID,)).fetchall()
out='<div class="stwrap" id="super-standings"><h2 style="margin:6px 0 2px;color:#1B2A41">%s</h2><p style="font-size:14px;color:#666;margin:0 0 8px">%s</p>'%(L['h2'],L['note'])
n=0
for st in stages:
    groups=db.execute("""select g.id,g.name_ar,g.ordinal from groups g where g.stage_id=? and exists(select 1 from standings s where s.group_id=g.id) order by g.ordinal""",(st['id'],)).fetchall()
    out+='<h3 style="margin:14px 0 6px;color:#E8590C">%s</h3>'%E(st['name_ar'])
    for g in groups:
        rows=db.execute("""select s.rank,s.played,s.wins,s.losses,s.pf,s.pa,s.pts,s.team_id,t.name_ar from standings s join teams t on t.id=s.team_id
                           where s.group_id=? order by s.rank""",(g['id'],)).fetchall()
        if not rows: continue
        if len(groups)>1: out+='<h4 style="margin:10px 0 4px;font-size:15px">%s</h4>'%E(g['name_ar'])
        out+='<div style="overflow-x:auto"><table class="stt"><thead><tr>'+''.join('<th>%s</th>'%x for x in L['th'])+'</tr></thead><tbody>'
        for r in rows:
            d=(r['pf'] or 0)-(r['pa'] or 0)
            out+='<tr><td>%s</td><td class="t">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>\u200e%s%s\u200e</td><td class="pt">%s</td></tr>'%(
                r['rank'],clublink(r['team_id'],r['name_ar']),r['played'],r['wins'],r['losses'],r['pf'],r['pa'],'+' if d>0 else '',d,r['pts'])
            n+=1
        out+='</tbody></table></div>'
out+='</div>'
s=open(PAGE,encoding='utf8').read()
m=re.search(r'<div class="stwrap" id="super-standings">.*?</div>\s*(?=<div id="results"|<div class="tab|</div><div)',s,re.S)
if 'id="super-standings"' in s:
    i=s.find('<div class="stwrap" id="super-standings">'); depth=0; j=i
    for m2 in re.finditer(r'<div\b|</div>',s[i:]):
        depth+= 1 if m2.group(0)=='<div' else -1
        if depth==0: j=i+m2.end(); break
    s=s[:i]+out+s[j:]
else:
    m3=re.search(r"<div class=['\"]post-body[^>]*>",s)
    if not m3: raise SystemExit('no post-body container in %s'%PAGE)
    k=m3.end()
    s=s[:k]+out+s[k:]
open(PAGE,'w',encoding='utf8').write(s)
print('stages',len(stages),'rows',n,'->',PAGE)
