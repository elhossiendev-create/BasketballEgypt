# Imports official-source people lists into the central DB (table officials). Idempotent per category.
# Sources are re-fetched from egypt.basketball by the caller into /tmp/*_src.html; gender for referees is carried from the previous page (inferred, not from source).
import re,html,csv,sqlite3,sys,datetime
DB='/tmp/central/multi_v3.db'
TODAY=datetime.date.today().isoformat()
BASE='https://egypt.basketball/'
SRC={'referee':BASE+'%d8%a7%d9%84%d8%ad%d9%83%d8%a7%d9%85/','statistician':BASE+'%d8%a7%d9%84%d8%a5%d8%ad%d8%b5%d8%a7%d8%a6%d9%8a%d9%8a%d9%86/','board':BASE+'%d9%85%d8%ac%d9%84%d8%b3-%d8%a5%d8%af%d8%a7%d8%b1%d8%a9-%d8%a7%d9%84%d8%a5%d8%aa%d8%ad%d8%a7%d8%af/'}
MOD={'referee':'2026-02-05','statistician':'2026-02-05','board':'2026-02-05'}
c=sqlite3.connect(DB)
c.execute('''create table if not exists officials(id integer primary key autoincrement,category text not null,name text,honorific text,code text,grade text,role text,branch text,gender_inferred text,note text,source_url text not null,source_page_modified text,fetched_at text not null)''')
try: c.execute('alter table officials add column display_order integer')
except Exception: pass
c.execute('create index if not exists ix_off_cat on officials(category)')
def cards(path):
    h=open(path,encoding='utf8',errors='replace').read();out=[]
    for x in re.findall(r'<div class="modal-lanah.*?</table>',h,re.S):
        n=html.unescape(re.search(r'<h5[^>]*>(.*?)</h5>',x,re.S).group(1)).replace('\ufeff','').strip().replace('\ufeff','')
        t=[html.unescape(re.sub(r'<[^>]+>','',y)).replace('\ufeff','').strip() for y in re.findall(r'<td[^>]*>(.*?)</td>',x,re.S)]
        if len(t)>=3 and n and any(t): out.append((n,)+tuple(t[:3]))
    return out
def put(cat,rows):
    global prev
    prev={n:o for n,o in c.execute('select name,display_order from officials where category=?',(cat,))}
    c.execute('delete from officials where category=?',(cat,))
    c.executemany('insert into officials(category,name,honorific,code,grade,role,branch,gender_inferred,note,source_url,source_page_modified,fetched_at) values(?,?,?,?,?,?,?,?,?,?,?,?)',rows)
# referees (gender carried from previous generated page: INFERRED, not published by the source)
g={}
try:
    live=open('/tmp/gm/p/referees.html',encoding='utf8').read()
    for l in re.search(r'id="refdata">\n(.*?)</script>',live,re.S).group(1).strip().split('\n'):
        p=l.split('|');g[p[1]]=p[3]
except Exception as e: print('no prior gender',e)
r=[(n,None,code,grade,None,br,g.get(n),None,SRC['referee'],MOD['referee'],TODAY) for n,code,grade,br in cards('/tmp/ref_src.html')]
put('referee',[('referee',)+x for x in r])
for n,o in prev.items(): c.execute("update officials set display_order=? where category='referee' and name=?",(o,n))
s=[('statistician',n,None,code,grade,None,br,None,None,SRC['statistician'],MOD['statistician'],TODAY) for n,code,grade,br in cards('/tmp/stat_src.html')]
put('statistician',s)
# board page
h=open('/tmp/board.html',encoding='utf8',errors='replace').read()
def seg(i,j): return h[h.find('id="%s"'%i):h.find('id="%s"'%j)] if j else h[h.find('id="%s"'%i):]
def people(seg):
    t=re.sub(r'<a [^>]*>','',seg); t=html.unescape(re.sub(r'<[^>]+>','\n',t))
    L=[re.sub(r'\s+',' ',x).strip() for x in t.split('\n')];L=[x for x in L if x and x!='>']
    return list(zip(L[1::2],L[2::2])) if False else [(L[k],L[k+1]) for k in range(1,len(L)-1,2)]
fb=people(seg('tab-faq-1','tab-faq-2'))
def split(n):
    m=re.match(r'^(.*?/)\s*(.+)$',n)
    return (m.group(1).replace('/','').strip(),m.group(2).strip()) if m else (None,n)
board=[];execs=[]
for n,role in fb:
    hn,nm=split(n)
    row=(hn,nm,role)
    (board if 'مجلس الإدارة' in role and 'المدير' not in role else execs).append(row)
st=people(seg('tab-faq-2','tab-faq-3'))
st=[x for x in st if x[0]!='السنوات']
# stop staff list at the years header
txt=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',seg('tab-faq-2','tab-faq-3'))))
staff=[]
for n,role in st:
    if re.match(r'^\d{4}-\d{4}$',n) or re.match(r'^\d{4}-\d{4}$',role): break
    staff.append((None,n,role))
rows=[]
for k,lst in (('fed_board',board),('fed_exec',execs),('fed_staff',staff)):
    c.execute('delete from officials where category=?',(k,))
    for hn,nm,role in lst:
        c.execute('insert into officials(category,name,honorific,role,source_url,source_page_modified,fetched_at) values(?,?,?,?,?,?,?)',(k,nm,hn,role,SRC['board'],MOD['board'],TODAY))
# regional boards: 16 branch tabs; source publishes no members
c.execute("delete from officials where category='region_board'")
for bid,bn in re.findall(r'id="tab-faqb-\d+"\s*>\s*<a[^>]*>\s*<span>(.*?)</span>',h,re.S) and [(0,x) for x in re.findall(r'id="tab-faqb-\d+">.*?<span>(.*?)</span>',h,re.S)]:
    c.execute('insert into officials(category,name,branch,note,source_url,source_page_modified,fetched_at) values(?,?,?,?,?,?,?)',('region_board',None,html.unescape(bn).strip(),'no members published on source tab',SRC['board'],MOD['board'],TODAY))
c.execute("update officials set display_order=id where display_order is null")
c.commit()
for k,n in c.execute('select category,count(*) from officials group by 1'): print(k,n)
