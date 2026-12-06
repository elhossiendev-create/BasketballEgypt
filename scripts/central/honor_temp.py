# Temporary removal (owner instruction 2026-11-30): hide the مدرب الشهر / لاعب الشهر honor row (.mo)
# from the AR + EN homepages. The original block is saved verbatim to
# /tmp/central/fragments/honor_row_{ar,en}.html and replaced by <!--HONOR-HIDDEN-->.
# Restore: HONOR_RESTORE=1 python3 honor_temp.py ROOT  (then remove the env flag; the row comes back
# exactly as it was). Also ensures the two honor pages stay reachable from the المجتمع/Community menu
# on every page (the reason for the removal request), idempotently. Usage: honor_temp.py ROOT
import sys,os,glob
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
FR='/tmp/central/fragments'
os.makedirs(FR,exist_ok=True)
def bal(s,i):
    d=0;k=i
    while True:
        a=s.find('<div',k); b=s.find('</div>',k)
        if a>=0 and a<b: d+=1;k=a+4
        else: d-=1;k=b+6
        if d==0 or k>=len(s): return k
RESTORE=bool(os.environ.get('HONOR_RESTORE'))
for f,tag in (('index.html','ar'),('en/index.html','en')):
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    frag=FR+'/honor_row_%s.html'%tag
    if RESTORE:
        if '<!--HONOR-HIDDEN-->' in s and os.path.exists(frag):
            s=s.replace('<!--HONOR-HIDDEN-->',open(frag,encoding='utf8').read(),1)
            open(p,'w',encoding='utf8').write(s); print(f,'honor row restored')
        else: print(f,'nothing to restore')
        continue
    if '<!--HONOR-HIDDEN-->' in s: print(f,'already hidden'); continue
    i=s.find('<div class="mo">')
    if i<0: print(f,'no honor row'); continue
    k=bal(s,i)
    open(frag,'w',encoding='utf8').write(s[i:k])
    s=s[:i]+'<!--HONOR-HIDDEN-->'+s[k:]
    open(p,'w',encoding='utf8').write(s); print(f,'honor row hidden (fragment saved)')

# keep the honor pages reachable: المجتمع/Community menu links on every page
ADD={'ar':[('coach-of-the-month.html','مدرب الشهر'),('player-of-the-month.html','لاعب الشهر')],
     'en':[('en-coach-of-the-month.html','Coach of the Month'),('en-player-of-the-month.html','Player of the Month')]}
SUM={'ar':'<summary>المجتمع</summary>','en':'<summary>Community</summary>'}
files=glob.glob(R+'/*.html')+glob.glob(R+'/p/*.html')+glob.glob(R+'/en/*.html')+glob.glob(R+'/en/p/*.html')
done=0
for p in files:
    s=open(p,encoding='utf8').read()
    lang='en' if '/en/' in p or p.startswith(R+'/en') else 'ar'
    prefix=''
    if '/p/' in p: prefix=''
    elif lang=='ar': prefix='p/'
    else: prefix='p/'
    # pages inside p/ (or en/p/) link without directory prefix; root pages use p/
    sm=SUM[lang]; out=[]; pos=0; changed=False
    while True:
        i=s.find(sm,pos)
        if i<0: break
        j=s.find("<div class='sub'>",i)
        if j<0: break
        k=s.find('</div>',j)
        sub=s[j:k]
        add=''
        for href,txt in ADD[lang]:
            full=prefix+href
            if href not in sub:
                add+="<a href='%s'>%s</a>"%(full,txt)
        if add:
            s=s[:k]+add+s[k:]; changed=True
        pos=k+len(add)+6
    if changed:
        open(p,'w',encoding='utf8').write(s); done+=1
print('menu honor links added on',done,'pages')
