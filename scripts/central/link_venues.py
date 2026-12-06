"""Link venue names in match tables (column الملعب / Venue) to venue pages. Idempotent. Skips cells that already hold a link, and ambiguous or unknown names.
usage: link_venues.py ROOT [files...]"""
import re,sqlite3,sys,os,glob,collections
ROOT=sys.argv[1].rstrip('/')
c=sqlite3.connect('/tmp/central/venue_dummy' if False else '/tmp/central/multi_v3.db')
al=collections.defaultdict(set)
for a,pid in c.execute("select alias,place_id from venue_alias"):al[a.strip()].add(pid)
for pid,n in c.execute("select id,name_ar from venue_places"):al[n.strip()].add(pid)
unique={a:list(p)[0] for a,p in al.items() if len(p)==1}
files=sys.argv[2:] or [f for d in('p','en/p') for f in glob.glob(ROOT+'/'+d+'/*.html')]
n=0;tot=0
for f in files:
    s=open(f,encoding='utf8').read()
    if 'الملعب' not in s and 'Venue' not in s:continue
    en='/en/' in f.replace(ROOT,'')
    out=[];pos=0;ch=0
    for t in re.finditer(r'<table.*?</table>',s,re.S):
        tb=t.group(0);rows=re.findall(r'<tr.*?</tr>',tb,re.S)
        if not rows:continue
        hs=re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',rows[0],re.S);hs=[re.sub('<[^>]+>','',x).strip() for x in hs]
        col=next((i for i,h in enumerate(hs) if h in('الملعب','Venue','Court')),None)
        if col is None:continue
        def fix(m):
            global tot
            cells=list(re.finditer(r'(<td[^>]*>)(.*?)(</td>)',m.group(0),re.S))
            if len(cells)!=len(hs):return m.group(0)
            cm=cells[col];txt=cm.group(2)
            if '<a ' in txt:return m.group(0)
            name=re.sub(r'\s+',' ',re.sub('<[^>]+>','',txt)).strip()
            pid=unique.get(name)
            if not pid:return m.group(0)
            href=('../../p/' if False else '')+('en-v-%d.html' if en else 'v-%d.html')%pid
            new=cm.group(1)+'<a class="vl" href="%s" style="color:#E8590C!important;text-decoration:underline dotted">%s</a>'%(href,txt)+cm.group(3)
            tot+=1
            r=m.group(0);return r[:cm.start()]+new+r[cm.end():]
        nt=re.sub(r'<tr.*?</tr>',fix,tb,flags=re.S)
        if nt!=tb:out.append((t.start(),t.end(),nt))
    if out:
        for a,b,nt in reversed(out):s=s[:a]+nt+s[b:]
        open(f,'w',encoding='utf8').write(s);n+=1
print('pages linked',n,'links',tot)
