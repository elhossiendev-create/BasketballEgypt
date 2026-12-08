#!/usr/bin/env python3
"""One-off: shorten the SEO title of match pages that have no row in the database (fixtures-only / older pages).
Owner rule 2026-12-08: match titles stay inside ~60 chars; the full detail lives in the description, H1 and JSON-LD.
Source of truth for the rebuild is the page's own og:title (the original long title). Idempotent: a page whose
og:title is already short is left alone. Only <title>, og:title and twitter:title change; body and H1 are untouched."""
import re,glob,sqlite3,html
ROOT='/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db')
have={r[0] for r in db.execute("select id from matches")}
canc={r[0] for r in db.execute("select id from matches where status='cancelled'")}
REG=[r[0] for r in db.execute("select name_ar from regions") if r[0] and r[0]!='مصر']

def comp_short(tour):
    out=[]
    if re.search(r'الممتاز\s*\(?ب\)?',tour): out.append('الممتاز ب')
    for k in ('السوبر','المرتبط','الدرجة الأولى','كأس مصر'):
        if k in tour: out.append(k); break
    if not out and 'الممتاز' in tour: out.append('الممتاز')
    m=re.search(r'تحت (\d+)',tour)
    girls=('ناشئات' in tour) or ('بنات' in tour)
    if m: out.append(('ناشئات ' if girls else 'ناشئين ')+m.group(1))
    else:
        g=re.search(r'(رجال|سيدات)',tour)
        if g: out.append(g.group(1))
    for r in REG:
        if r in tour: out.append(r); break
    return ' '.join(out)

def dm(s):
    m=re.match(r'(\d{1,2})\s+(\S+)\s+20\d\d',s.strip())
    return '%s %s'%(m.group(1),m.group(2)) if m else s.strip()

def shorten(core,comp,date):
    for c in ((' | '+comp+' '+date) if comp else None,(' | '+comp) if comp else None,(' '+date),''):
        if c is None: continue
        t=core+c
        if len(t)<=62: return t
    return core

def rebuild(old):
    """old = original long title -> short title, or None when the shape is unknown."""
    if old.startswith('مباراة ملغاة:'):
        m=re.match(r'^مباراة ملغاة:\s*(.+?)\s(\d{1,2}\s+\S+\s+20\d\d)\s*\|\s*(.+?)\s*$',old)
        if m:
            return shorten('ملغاة: '+m.group(1),comp_short(m.group(3)),dm(m.group(2)))
        return None
    m=re.match(r'^(.+?)\s(\d+)\s*-\s*(\d+)\s(.+?)(?:\s*-\s*بطل المباراة:[^—–]*)?\s*[—–]\s*(.+?)\s*\|\s*(\d{1,2}\s+\S+\s+20\d\d)\s*$',old)
    if m:
        a,sa,sb,b,tour,d=m.group(1),m.group(2),m.group(3),m.group(4),m.group(5),m.group(6)
        b=re.sub(r'\s*\((انسحاب|ملغاة)\)','',b).strip()
        return shorten('%s %s-%s %s'%(a,sa,sb,b),comp_short(tour),dm(d))
    m=re.match(r'^(?:موعد ونتيجة ومكان مباراة|موعد ومكان مباراة)\s+(.+?)\s(\d{1,2}\s+\S+\s+20\d\d)\s*\|\s*(.+?)\s*$',old)
    if m:
        core,d,tour=m.group(1),m.group(2),m.group(3)
        return shorten(core,comp_short(tour),dm(d))
    return None

n=0;skip=0;sample=[]
for f in sorted(glob.glob(ROOT+'/p/m-*.html')):
    mid=int(re.search(r'm-(\d+)',f).group(1))
    if mid in have and mid not in canc: continue
    s=open(f,encoding='utf8').read()
    mo=re.search(r'property="og:title"[^>]*content="([^"]*)"',s)
    if not mo: continue
    old=html.unescape(mo.group(1))
    if len(old)<=65: skip+=1; continue
    new=rebuild(old)
    if not new or len(new)>=len(old): skip+=1; continue
    s=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(new,quote=False),s,count=1)
    s=re.sub(r'(property="og:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+html.escape(new,quote=True)+m.group(2),s,count=1)
    s=re.sub(r'(name="twitter:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+html.escape(new,quote=True)+m.group(2),s,count=1)
    open(f,'w',encoding='utf8').write(s); n+=1
    if len(sample)<5: sample.append((mid,old[:60],new))
print('rewritten',n,'left alone',skip)
for x in sample: print(x)
