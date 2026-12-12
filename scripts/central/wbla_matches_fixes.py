# -*- coding: utf-8 -*-
"""WBLA matches pages (AR + EN): show the result for every finished group game (they only ever showed
fixtures), space the 'x'/'v' separator so team names don't touch it, and fix the hub teams-table
country cells (Al Ahly showed its region 'القاهرة', and the EN page showed أنجولا in Arabic).
Idempotent. Usage: wbla_matches_fixes.py ROOT"""
import re, sqlite3, sys
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
res={}
for m in db.execute("select id,score_a,score_b from matches where tournament_id=115 and status='finished' and score_a is not null and score_b is not null"):
    res[m['id']]=(m['score_a'],m['score_b'])
SC='background:#E8590C;color:#fff;border-radius:8px;padding:2px 8px;font-size:13px;font-weight:800'
report=[]
for path,sep,word,done,fn in [
    (R+'p/wbla-2026-matches.html','×','مقابل','انتهت',lambda a,b:'%d مقابل %d'%(a,b)),
    (R+'en/p/wbla-2026-matches.html','v','-','Final',lambda a,b:'%d - %d'%(a,b))]:
    s=open(path,encoding='utf-8').read(); n=0
    def one(mo):
        global n
        mid=int(mo.group(1)); inner=mo.group(2)
        if mid not in res or 'background:#E8590C' in inner: return mo.group(0)
        a,b=res[mid]
        inner=inner.replace('<span>%s</span>'%sep,'<span style="%s">%s</span>'%(SC,fn(a,b)),1)
        n+=1
        return '<a class="wm-mt" href="wbla-match-%d.html">%s</a>'%(mid,inner)
    s=re.sub(r'<a class="wm-mt" href="wbla-match-(\d+)\.html">(.*?)</a>', one, s, flags=re.S)
    # space every remaining separator span
    s=re.sub(r'<span>%s</span>'%re.escape(sep), '<span style="margin:0 9px;font-weight:800">%s</span>'%sep, s)
    # mark finished games in the meta line
    for mid in res:
        blk=re.compile(r'(href="wbla-match-%d\.html">.*?<div class="wm-v">)'%mid,re.S)
        s=blk.sub(lambda mo: mo.group(1)+'<b style="color:#E8590C">%s</b> · '%done if ('>%s</b>'%done) not in mo.group(1) else mo.group(1), s, count=1)
    open(path,'w',encoding='utf-8').write(s); report.append((path.split('/')[-1],n))
# hub teams-table country cells
p=R+'p/wbla-2026.html'; s=open(p,encoding='utf-8').read()
c=s.count('<td>القاهرة</td>'); s=s.replace('<td>القاهرة</td>','<td>مصر</td>'); open(p,'w',encoding='utf-8').write(s)
report.append(('p/wbla-2026.html country cells',c))
p=R+'en/p/en-wbla-2026.html'; s=open(p,encoding='utf-8').read()
c1=s.count('<td>القاهرة</td>'); c2=s.count('<td>أنجولا</td>')
s=s.replace('<td>القاهرة</td>','<td>Egypt</td>').replace('<td>أنجولا</td>','<td>Angola</td>')
open(p,'w',encoding='utf-8').write(s)
report.append(('en/p/en-wbla-2026.html cells',c1+c2))
for r in report: print(*r)
