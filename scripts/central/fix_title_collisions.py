#!/usr/bin/env python3
"""Make every match page title unique while staying ~<=62 chars.
Owner rule 2026-12-08: titles short; full detail in description/H1/JSON-LD. When two matches share the same
teams, the short title needs a disambiguator: try competition+age+region+date, then age+region+date, then age+date,
then age, then date. Only pages that actually collide are touched."""
import re,glob,sqlite3,html,collections
ROOT='/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db')
def norm(s):
    return re.sub(r'\s+',' ',(s or '').replace('ى','ي').replace('أ','ا').replace('إ','ا')).strip()
MON='يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split()
info={}
for mid,stt,d,sa,sb,ta,tb,tn,rn,code,mx in db.execute("""select m.id,m.status,m.match_date,m.score_a,m.score_b,
 ta.name_ar,tb.name_ar,t.name_ar,r.name_ar,ag.code,ag.max_age from matches m
 join tournaments t on t.id=m.tournament_id join regions r on r.id=t.region_id join age_groups ag on ag.id=t.age_group_id
 left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id"""):
    info[mid]=(stt,d,sa,sb,ta,tb,tn,rn,code,mx)
def age_label(code,mx):
    if not code: return ''
    if code.startswith('u'): return ('ناشئات ' if 'girl' in code else 'ناشئين ')+code[1:].split('-')[0]
    return {'women':'سيدات','men':'رجال'}.get(code,'')
def comp_label(tn):
    for k in ('السوبر','المرتبط','الدرجة الأولى','الممتاز','كأس مصر'):
        if k in tn: return k
    return ''
def dlabel(d):
    if not d: return ''
    m=re.match(r'(\d{4})-(\d{2})-(\d{2})',d)
    return '%d %s'%(int(m.group(3)),MON[int(m.group(2))-1]) if m else ''
pages={}
for f in glob.glob(ROOT+'/p/m-*.html'):
    mid=int(re.search(r'm-(\d+)',f).group(1))
    s=open(f,encoding='utf8').read()
    t=re.search(r'<title>([^<]*)</title>',s).group(1)
    if 'اتنقلت' in t: continue
    pages[mid]=(f,t)
groups=collections.defaultdict(list)
for mid,(f,t) in pages.items(): groups[t].append(mid)
coll={t:v for t,v in groups.items() if len(v)>1}
coll.update({t:[m] for m,(f,t2) in pages.items() if len(t)>65 and t not in coll})
print('collision groups',len(coll))
taken=set(t for t,v in groups.items() if len(v)==1)
changed=0
for t,mids in sorted(coll.items()):
    for mid in mids:
        if mid not in info:
            print('  orphan, left alone:',mid,t[:60]); continue
        stt,d,sa,sb,ta,tb,tn,rn,code,mx=info[mid]
        ag=age_label(code,mx); comp=comp_label(tn); dl=dlabel(d)
        core=('%s %s-%s %s'%(ta,sa,sb,tb)) if (stt=='finished' and sa is not None and sb is not None) else ('%s × %s'%(ta,tb))
        if stt=='cancelled': core='ملغاة: '+core
        cands=[]
        for parts in ([comp,ag,rn,dl],[ag,rn,dl],[ag,dl],[ag,rn],[ag],[rn,dl],[dl],[]):
            p=' '.join(x for x in parts if x)
            c=core+(' | '+p if p else '')
            if c not in cands: cands.append(c)
        uniq=[c for c in cands if c not in taken]
        short=[c for c in uniq if len(c)<=62]
        pick=(min(short,key=len) if short else (min(uniq,key=len) if uniq else cands[0]))
        taken.add(pick)
        f,t_old=pages[mid]
        s=open(f,encoding='utf8').read()
        s=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(pick,quote=False),s,count=1)
        s=re.sub(r'(property="og:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+html.escape(pick,quote=True)+m.group(2),s,count=1)
        s=re.sub(r'(name="twitter:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+html.escape(pick,quote=True)+m.group(2),s,count=1)
        open(f,'w',encoding='utf8').write(s); changed+=1
        print('  %d: %s  ->  %s'%(mid,t_old[:40],pick))
print('changed',changed)
