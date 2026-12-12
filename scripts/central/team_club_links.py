# -*- coding: utf-8 -*-
"""Every team page links its club. Pages that carry no club link get one right under the h1.
Idempotent. Usage: team_club_links.py ROOT"""
import glob, json, os, re, sqlite3, sys, html
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=html.escape
M={int(k):v for k,v in json.load(open('/tmp/central/club_slug_map.json')).items()}
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
slug2team={r['page_slug']:r['team_id'] for r in db.execute("select team_id,page_slug from team_page_link where page_slug is not null")}
for r in db.execute("select id,slug from teams where slug is not null and slug<>''"):
    sl=r['slug']
    slug2team.setdefault((sl if sl.startswith('t-') else 't-'+sl)+'.html', r['id'])
info={}
for r in db.execute("select t.id,t.club_id,c.name_ar from teams t join clubs c on c.id=t.club_id"):
    info[r['id']]=(r['club_id'],r['name_ar'])
added=0; skipped=0
for f in glob.glob(ROOT+'/p/t-*.html'):
    base=os.path.basename(f)
    tid=slug2team.get(base)
    if not tid or tid not in info: skipped+=1; continue
    cid,cname=info[tid]
    href=M.get(cid) or ('club-c%d.html'%cid if os.path.exists(ROOT+'/p/club-c%d.html'%cid) else None)
    if not href: skipped+=1; continue
    s=open(f,encoding='utf-8').read()
    if 'class="tclub"' in s: continue
    m=re.search(r'</h1>',s)
    if not m: skipped+=1; continue
    line='<p class="tclub" style="margin:6px 0;font-size:15px">النادي: <a href="%s" style="color:#E8590C;font-weight:700">%s</a></p>'%(href,E(cname))
    s=s[:m.end()]+line+s[m.end():]
    open(f,'w',encoding='utf-8').write(s); added+=1
print('team pages linked to their club:',added,'skipped',skipped)
