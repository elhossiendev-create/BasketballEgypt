# -*- coding: utf-8 -*-
"""Put a club link next to every team name on match pages and in standings tables, so a club page is
reachable from any match or table row. Idempotent: skips a link already followed by the club anchor.
Usage: club_links_everywhere.py ROOT"""
import glob, json, os, re, sqlite3, sys
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
M={int(k):v for k,v in json.load(open('/tmp/central/club_slug_map.json')).items()}
slug2team={}
for r in db.execute("select team_id,page_slug from team_page_link where page_slug is not null"):
    slug2team.setdefault(r['page_slug'], r['team_id'])
for r in db.execute("select id,slug from teams where slug is not null and slug<>''"):
    sl=r['slug']; slug2team.setdefault((sl if sl.startswith('t-') else 't-'+sl)+'.html', r['id'])
club_of={r['id']:(r['club_id'], r['name_ar']) for r in db.execute("select t.id,t.club_id,c.name_ar from teams t join clubs c on c.id=t.club_id")}
def club_href(cid, prefix=''):
    slug=M.get(cid)
    if slug and os.path.exists(ROOT+'/p/'+slug): return prefix+slug
    if os.path.exists(ROOT+'/p/club-c%d.html'%cid): return prefix+'club-c%d.html'%cid
    return None
STYLE='font-size:12px;color:#E8590C;margin-inline-start:6px;text-decoration:none;font-weight:700'
LINK=' <a class="clb" href="%s" style="'+STYLE+'" title="%s">النادي</a>'
pat=re.compile(r'<a(?:\s+class="tl")?\s+href="(t-[a-z0-9-]+\.html)">([^<]*)</a>(?!\s*<a class="clb")')
def fix(html, prefix):
    def one(m):
        tid=slug2team.get(m.group(1))
        if not tid or tid not in club_of: return m.group(0)
        href=club_href(club_of[tid][0], prefix)
        if not href: return m.group(0)
        return m.group(0)+LINK%(href, 'صفحة النادي')
    out=[]; last=0; n=0
    for m in pat.finditer(html):
        # already followed by a club link?
        suf=one(m)[len(m.group(0)):]
        if not suf: continue
        out.append(html[last:m.end()]); out.append(suf); last=m.end(); n+=1
    if not n: return html, 0
    out.append(html[last:])
    return ''.join(out), n
tot=0; files=0
for f in glob.glob(ROOT+'/p/m-*.html')+glob.glob(ROOT+'/en/p/en-m-*.html')+glob.glob(ROOT+'/p/g-*.html')+glob.glob(ROOT+'/p/st-*.html')+[ROOT+'/p/standings.html', ROOT+'/en/p/en-standings.html']:
    if not os.path.exists(f): continue
    s=open(f,encoding='utf-8').read()
    if '<a class="tl" href="t-' not in s: continue
    new,n=fix(s,'')
    if n:
        open(f,'w',encoding='utf-8').write(new); tot+=n; files+=1
print('club links added:',tot,'in',files,'pages')
