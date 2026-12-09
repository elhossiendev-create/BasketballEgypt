# Refresh scores inside existing shared match cards (data-mu="m-<id>.html") on competition pages
# from the DB, so a corrected result propagates to cards written earlier. Idempotent; only touches
# a plain digits 'A - B' score span. Usage: card_scores.py ROOT
import re,sqlite3,sys,glob
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
sc={str(r[0]):(r[1],r[2]) for r in c.execute("select id,score_a,score_b from matches where status='finished' and score_a is not null and score_b is not null")}
MU=re.compile(r'data-mu="m-(\d+)\.html"')
SC=re.compile(r'<span class="sc" dir="ltr">\d+ - \d+</span>')
tot=0
for f in glob.glob(R+'/p/c-*.html'):
    s=open(f,encoding='utf8').read()
    rep=[]
    for m in MU.finditer(s):
        t=sc.get(m.group(1))
        if not t: continue
        mm=SC.search(s,m.end(),m.end()+800)
        if not mm: continue
        new='<span class="sc" dir="ltr">%d - %d</span>'%t
        if mm.group(0)!=new: rep.append((mm.start(),mm.end(),new))
    if not rep: continue
    for a,b,new in reversed(rep): s=s[:a]+new+s[b:]
    open(f,'w',encoding='utf8').write(s); tot+=len(rep)
print('card scores refreshed',tot)
