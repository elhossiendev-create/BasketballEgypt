# -*- coding: utf-8 -*-
# Site audit fixes: sprite, 404.html links, en/p + alex relative link repair,
# dead m-* delinks, generic team pages for t-tm-* targets.
import re,os,glob,json,sqlite3,datetime
R='/tmp/gm'; DB='/tmp/central/multi_v3.db'
report={}

# ---------- 1. sprite ----------
os.makedirs(R+'/responsive',exist_ok=True)
sprite='''<svg xmlns="http://www.w3.org/2000/svg">
<symbol id="ic_arrow_back_black_24dp" viewBox="0 0 24 24"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></symbol>
<symbol id="ic_search_black_24dp" viewBox="0 0 24 24"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></symbol>
</svg>'''
open(R+'/responsive/sprite_v1_6.css.svg','w',encoding='utf8').write(sprite)
report['sprite']='created'

# ---------- helpers ----------
pfiles={os.path.basename(x) for x in glob.glob(R+'/p/*.html')}
enpfiles={os.path.basename(x) for x in glob.glob(R+'/en/p/*.html')}

# ---------- 2. root 404.html ----------
f=R+'/404.html'; h=open(f,encoding='utf8').read(); h0=h
h=h.replace('href="results.html','href="p/results.html').replace("href='results.html","href='p/results.html")
h=h.replace('href="standings.html','href="p/standings.html').replace("href='standings.html","href='p/standings.html")
h=h.replace('/p/404.html','/404.html')
if h!=h0: open(f,'w',encoding='utf8').write(h)
report['404_fixed']=h!=h0

# ---------- 3. en/ relative link repair ----------
HREF=re.compile(r'(href|src)="([^"]+)"')
def fix_en_file(path):
    h=open(path,encoding='utf8').read(); ch=[0]
    def rep(m):
        attr,u=m.group(1),m.group(2)
        if u.startswith(('http','mailto:','tel:','sms:','javascript:','data:','#','/')): return m.group(0)
        base=u.split('#')[0].split('?')[0]; suf=u[len(base):]
        tgt=None
        if base.startswith('../p/'):
            bn=base[3:]
            if bn in pfiles: tgt='../../p/'+bn
        elif base.startswith('p/'):
            bn=base[2:]
            if bn in pfiles: tgt='../../p/'+bn
        elif '/' not in base and base.endswith('.html'):
            if base not in enpfiles and base in pfiles: tgt='../../p/'+base
        if tgt:
            ch[0]+=1; return '%s="%s%s"'%(attr,tgt,suf)
        return m.group(0)
    h2=HREF.sub(rep,h)
    if h2!=h: open(path,'w',encoding='utf8').write(h2)
    return ch[0]
en_fixed=0
for f in glob.glob(R+'/en/p/*.html')+glob.glob(R+'/en/*.html'):
    en_fixed+=fix_en_file(f)
report['en_links_fixed']=en_fixed

# ---------- 4. alex legacy link repair ----------
al_fixed=0
for f in glob.glob(R+'/alex/p/*.html')+glob.glob(R+'/alex-en/p/*.html'):
    h=open(f,encoding='utf8').read(); h0=h
    for nm in ('return-to-basket.html','academy-back-to-basket.html'):
        if nm in pfiles:
            h=h.replace('href="%s"'%nm,'href="../../p/%s"'%nm).replace("href='%s'"%nm,"href='../../p/%s'"%nm)
    if h!=h0:
        open(f,'w',encoding='utf8').write(h)
        al_fixed+=1
report['alex_files_fixed']=al_fixed

# ---------- 5. dead m-* delink ----------
dead=['m-%d.html'%n for n in list(range(915,924))+[1382,1383,1055,1056,1057]]
dead=[d for d in dead if d not in pfiles]
delinked=0
if dead:
    pat=re.compile(r'<a\s+[^>]*href="(?:\.\./|\./|/p/|https://egybasketball\.com/p/)*(%s)"[^>]*>(.*?)</a>'%'|'.join(re.escape(d) for d in dead),re.S)
    for f in glob.glob(R+'/**/*.html',recursive=True):
        h=open(f,encoding='utf8').read()
        h2,n=pat.subn(lambda m:m.group(2),h)
        if n: open(f,'w',encoding='utf8').write(h2); delinked+=n
report['m_delinked']=delinked

# ---------- 6. broken news image removal ----------
f=R+'/p/news-ittihad-alex-murtabit-champion-2026.html'
h=open(f,encoding='utf8').read()
h2=re.sub(r'<img[^>]*final-stats-ittihad-ahly-2026\.jpg[^>]*>','',h)
if h2!=h: open(f,'w',encoding='utf8').write(h2)
report['news_img_removed']=h2!=h

json.dump(report,open('/tmp/fix_audit_report.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(report,ensure_ascii=False))
