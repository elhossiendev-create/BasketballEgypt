# -*- coding: utf-8 -*-
# "آخر تحديث" on results pages. Date changes only when the tables' content changes (state in /tmp/lu_state.json).
import re,glob,os,json,hashlib,datetime
R=os.environ.get('SITE_ROOT','/tmp/gm')+'/'
ST=os.environ.get('LU_STATE','/tmp/lu_state.json')
state=json.load(open(ST)) if os.path.exists(ST) else {}
now=datetime.datetime.utcnow()+datetime.timedelta(hours=2)
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def fix(f):
    rel=os.path.relpath(f,R)
    if rel.startswith('.git') or '/' not in rel: return 0
    s=open(f,encoding='utf8').read()
    if 'id="results"' not in s and 'id="standings"' not in s and not re.match(r'(en-)?z-bhr-u',os.path.basename(rel)): return 0
    if '<table' not in s: return 0
    base=os.path.basename(rel)
    if re.match(r'(en-)?c-',base):
        s2=re.sub(r'<p class="lu"[^>]*>.*?</p>','',s,flags=re.S)
        if s2!=s: open(f,'w',encoding='utf-8').write(s2); return 1
        return 0
    if re.search(r'u1[123]|u1[0-1]|matches',base): return 0
    en=rel.startswith(('en/','alex-en/'))
    s=re.sub(r'<p class="lu"[^>]*>.*?</p>','',s,flags=re.S)
    a=s.find('<table'); b=s.rfind('</table>')
    h=hashlib.md5(re.sub(r'</?a\b[^>]*>','',s[a:b]).encode()).hexdigest()
    old=state.get(rel)
    if old and old[0]==h: d=old[1]
    else: d=now.strftime('%Y-%m-%d'); state[rel]=[h,d]
    y,m,dd=d.split('-')
    txt=('Last updated: %s %d, %s'%(MON[int(m)-1],int(dd),y)) if en else ('آخر تحديث: %s/%s/%s'%(dd,m,y))
    tag='<p class="lu" style="font-size:13px;color:#555;margin:4px 0 10px">%s</p>'%txt
    k=s.find('<h2 class="pt">')
    if k>=0:
        e=s.find('</h2>',k)+5; s=s[:e]+tag+s[e:]
    else:
        ks=[x for x in (s.find('<h3',s.find("class='post-body")),s.find('<details class="grp"')) if x>=0]
        if not ks: return 0
        k=min(ks); s=s[:k]+tag+s[k:]
    open(f,'w',encoding='utf8').write(s); return 1
n=sum(fix(f) for f in glob.glob(R+'**/*.html',recursive=True))
json.dump(state,open(ST,'w'))
print('lastupd',n)
