import os,re,posixpath,sys
ROOT=os.environ.get('SITE_ROOT','/tmp/prev')
CSS="<style data-foot='1'>.ftr2{background:#1B2A41;color:#fff;margin-top:24px;padding:22px 16px 14px;font-size:14px;border-top:4px solid #E8590C}.ftr2 .fi{max-width:1000px;margin:0 auto;display:flex;flex-wrap:wrap;gap:12px 28px;justify-content:space-between;align-items:flex-start}.ftr2 b{font-size:18px}.ftr2 p{margin:4px 0 0;color:#FFE3D1}.ftr2 nav{display:flex;flex-wrap:wrap;gap:8px 18px}.ftr2 nav a{color:#fff!important;text-decoration:none;font-weight:700}.ftr2 nav a:hover{color:#E8590C!important}.ftr2 .cp{max-width:1000px;margin:14px auto 0;padding-top:10px;border-top:1px solid rgba(255,255,255,.2);color:#cdd6e2;font-size:12px;text-align:center}</style>"
L={'ar':[('الرئيسية','index.html'),('المباريات','p/matches.html'),('النتائج','p/results.html'),('الترتيب','p/standings.html'),('الفرق','p/teams.html'),('الأندية','p/clubs.html'),('الملاعب','p/courts.html'),('تواصل معنا','p/contact.html')],
'en':[('Home','en/index.html'),('Matches','en/p/en-matches.html'),('Results','en/p/en-results.html'),('Standings','en/p/en-standings.html'),('Teams','en/p/en-teams.html'),('Clubs','en/p/en-clubs.html'),('Courts','en/p/en-courts.html'),('Contact','en/p/en-contact.html')]}
n=0
for dp,_,fn in os.walk(ROOT):
    for f in fn:
        if not f.endswith('.html'):continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if '<meta http-equiv' in s and 'refresh' in s[:3000].lower(): continue
        if "class='ftr'" not in s and "class='ftr2'" not in s:
            i=s.rfind('</body>')
            if i<0: continue
            s=s[:i]+"<div class='ftr'>x</div>"+s[i:]
        out=os.path.relpath(p,ROOT); en=out.split('/')[0] in('en','alex-en')
        lang='en' if en else 'ar'
        links=''.join("<a href='%s'>%s</a>"%(posixpath.relpath(h,posixpath.dirname(out) or '.'),t) for t,h in L[lang] if os.path.exists(os.path.join(ROOT,h)))
        txt=('دعم منظومة كرة السلة المصرية','كرة السلة في مصر') if not en else ('Supporting the Egyptian basketball system','Basketball in Egypt')
        new="<div class='ftr2'>%s<div class='fi'><div><b>Egy Basketball</b><p>%s</p></div><nav>%s</nav></div></div>"%(CSS,txt[0],links)
        s2=re.sub(r"<div class='ftr2'>.*?</nav></div></div>|<div class='ftr'>[^<]*</div>",lambda m:new,s,count=1,flags=re.S)
        if s2!=s: open(p,'w',encoding='utf8').write(s2); n+=1
print(n)
