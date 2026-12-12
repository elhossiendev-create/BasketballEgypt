# -*- coding: utf-8 -*-
"""Delete match rows that duplicate a real match under a wrong team name, and every surface that carries them:
the DB row, its page, its sitemap line and the card blocks on day/group/stage/matches/club pages.
Usage: del_dupe_matches.py ROOT ID [ID...]"""
import os, re, sqlite3, sys, glob
ROOT=(sys.argv[1]).rstrip('/'); IDS=[int(x) for x in sys.argv[2:]]
db=sqlite3.connect('/tmp/central/multi_v3.db')
def strip_cards(s, mid):
    tag='data-mu="m-%d.html"'%mid
    n=0
    while True:
        i=s.find(tag)
        if i<0: break
        j=s.rfind('<div', 0, i)
        if j<0: break
        # walk to the matching </div>
        k=j; depth=0
        while k < len(s):
            nxt=s.find('<div', k+1); end=s.find('</div>', k+1)
            if end<0: break
            if 0<=nxt<end: depth+=1; k=nxt
            else:
                if depth==0: s=s[:j]+s[end+6:]; n+=1; break
                depth-=1; k=end
        else: break
    return s, n
tot=0
for mid in IDS:
    for f in glob.glob(ROOT+'/p/*.html')+glob.glob(ROOT+'/en/p/*.html'):
        s=open(f,encoding='utf-8',errors='ignore').read()
        if 'm-%d.html'%mid not in s: continue
        if os.path.basename(f) in ('m-%d.html'%mid,): continue
        s2,n=strip_cards(s, mid)
        if n: open(f,'w',encoding='utf-8').write(s2); tot+=n
    for f in (ROOT+'/p/m-%d.html'%mid, ROOT+'/en/p/en-m-%d.html'%mid, ROOT+'/p/box-%d.html'%mid):
        if os.path.exists(f): os.remove(f); print('removed page', os.path.basename(f))
    sm=ROOT+'/sitemap-matches.xml'; s=open(sm,encoding='utf-8').read()
    s2=re.sub(r'<url><loc>https://egybasketball\.com/p/m-%d\.html</loc>[^<]*</url>'%mid, '', s)
    if s2!=s: open(sm,'w',encoding='utf-8').write(s2); print('sitemap entry removed for',mid)
    for t in ('match_players','match_boxscores','boxscores','match_stats','match_events'):
        try: db.execute('delete from %s where match_id=?'%t,(mid,))
        except Exception: pass
    db.execute('delete from matches where id=?',(mid,))
print('card blocks removed:',tot)
db.commit()
print('remaining matches rows:', db.execute('select count(*) from matches where id in (%s)'%','.join('?'*len(IDS)),IDS).fetchone()[0])
