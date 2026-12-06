import re,json,sqlite3,collections
def norm(s):
    s=s.replace('م.ش.','مركز شباب ').replace('م.ش ','مركز شباب ').replace('م ش ','مركز شباب ')
    s=re.sub(r'\s*-\s*ملعب\s*\d+','',s);s=re.sub(r'[()،,.]',' ',s)
    s=s.replace('أ','ا').replace('إ','ا').replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي')
    s=re.sub(r'\bنادي\b|\bالنادي\b|\bالرياضي\b|\bالاجتماعي\b|\bالرياضيه\b','',s)
    return ' '.join(s.split())
def toks(s):return set(norm(s).split())-{'ال'}
L=json.load(open('/tmp/audit/club_locs.json'))
c=sqlite3.connect('/tmp/central/multi_v3.db')
V=c.execute("select v.id,v.name_ar,r.name_ar,v.map_url from venues v join regions r on r.id=v.region_id where v.id!=47 order by v.id").fetchall()
res=[]
for vid,n,gov,mu in V:
    nv=norm(n);cand=[l for l in L if norm(l['name'])==nv or norm(re.sub(r'\(.*?\)','',l['name']))==nv]
    if not cand:
        # token containment: all venue tokens in loc name tokens
        tv=toks(n)
        cand=[l for l in L if tv and tv<=toks(l['name'])]
    res.append((vid,n,gov,mu,cand))
st=collections.Counter()
for vid,n,gov,mu,cand in res:
    k='db_map' if mu else ('unique' if len(cand)==1 else ('ambig' if cand else 'none'))
    st[k]+=1
    print(vid,n,'|',gov,'|',k,'|',[ (x['name'],x['area']) for x in cand][:4])
print(st)
