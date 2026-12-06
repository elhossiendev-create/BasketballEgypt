import sys,os,re,sqlite3,collections
from html.parser import HTMLParser
sys.path.insert(0,'/tmp/central');import en_fix
nz=en_fix.nz
d=sqlite3.connect('/tmp/central/multi_v3.db')
NAMES=collections.defaultdict(set)  # nz name -> team ids
for i,n,dn in d.execute("select id,name_ar,team_display_name from teams"):
    for x in (n,dn):
        if x: NAMES[nz(x)].add(i)
for i,n in d.execute("select id,name_en from names_en where kind='team'"):
    if n: NAMES[n.strip().lower()].add(i)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.a=0;s.skip=0;s.hits=collections.Counter()
    def handle_starttag(s,t,a):
        if t=='a': s.a+=1
        if t in('script','style','head','title','nav','footer','h1','h2','h3','option','button','summary'): s.skip+=1
    def handle_endtag(s,t):
        if t=='a': s.a=max(0,s.a-1)
        if t in('script','style','head','title','nav','footer','h1','h2','h3','option','button','summary'): s.skip=max(0,s.skip-1)
    def handle_data(s,x):
        if s.a or s.skip: return
        k=nz(x.strip()) if re.search('[\u0600-\u06FF]',x) else x.strip().lower()
        if k in NAMES: s.hits[k]+=1
if __name__=='__main__':
    root='/tmp/gm';tot=collections.Counter();bytype=collections.Counter();names=collections.Counter();pages=collections.Counter()
    for sub in ('p','alex/p','en/p','alex-en/p'):
        for f in os.listdir(f'{root}/{sub}'):
            if not f.endswith('.html'): continue
            p=P();p.feed(open(f'{root}/{sub}/{f}',encoding='utf8',errors='ignore').read())
            n=sum(p.hits.values())
            if n:
                typ=sub.split('/')[0]+':'+re.sub(r'^(en-)?([a-z0-9]+)[-.].*',r'\2',f)
                bytype[typ]+=n;pages[typ]+=1
                for k,v in p.hits.items(): names[k]+=v
    for t,n in bytype.most_common(30): print(t,pages[t],'pages',n,'plain team names')
    print('unique names',len(names),names.most_common(15))
