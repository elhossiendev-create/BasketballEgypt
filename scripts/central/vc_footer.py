# Move the visitor counter (#vc) from under the header to the very bottom, inside the footer (.ftr2). Idempotent. Usage: vc_footer.py ROOT
import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
CSS="<style data-vcf='1'>.ftr2 #vc{background:transparent;border:0;color:#FFE3D1;padding:10px 0 0;margin:12px auto 0;border-top:1px solid rgba(255,255,255,.2);max-width:1000px}.ftr2 #vc b{color:#FFB27F}</style>"
n=0
for dp,dn,fn in os.walk(R):
    if '/.git' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); s=open(p,encoding='utf8').read()
        if "<div id='vc'></div>" not in s: continue
        k=s.find("<div id='vc'></div>")
        if "class='ftr2'" not in s:
            if '</body>' not in s: continue
            if k>s.rfind('<div class=\'fi\'') and "data-vcb='1'" in s: continue
            if "data-vcb='1'" in s: continue
            m=re.search(r"<div id='vc'></div>(\s*<script>//<!\[CDATA\[.{0,40}?\(function\(\)\{var el=document.getElementById\('vc'\).*?</script>)",s,flags=re.S)
            if not m: continue
            t=s[:m.start()]+s[m.end():]
            b=t.rfind('</body>')
            t=t[:b]+"<style data-vcb='1'>#vc{margin:24px 0 0!important}</style><div id='vc'></div>"+m.group(1)+t[b:]
            open(p,'w',encoding='utf8').write(t); n+=1; continue
        i=s.find("class='ftr2'")
        if k>i: continue
        m=re.search(r"<div id='vc'></div>(\s*<script>//<!\[CDATA\[.{0,40}?\(function\(\)\{var el=document.getElementById\('vc'\).*?</script>)",s,flags=re.S)
        if not m: continue
        scr=m.group(1)
        t=s[:m.start()]+s[m.end():]
        i=t.find("class='ftr2'")
        # footer = <div class='ftr2'>...</div> ; find its matching close
        a=t.rfind('<div',0,i); depth=0; end=None
        for m in re.finditer(r'<(/?)div\b[^>]*>',t[a:]):
            depth+=-1 if m.group(1) else 1
            if depth==0: end=a+m.start(); break
        if end is None: continue
        t=t[:end]+CSS+"<div id='vc'></div>"+scr+t[end:]
        open(p,'w',encoding='utf8').write(t); n+=1
print('vc moved',n)
