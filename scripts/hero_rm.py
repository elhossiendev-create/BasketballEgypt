# Homepage cleanup (AR + EN): remove hero box (keep hidden h1), quick buttons, join box, contact section, welcome box and hoop photo; add a small muted intro line.
# Usage: hero_rm.py ROOT. Idempotent.
import sys,re
root=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
INTRO={'index.html':'Egy Basketball: نتايج ومواعيد وترتيب كرة السلة المصرية في مكان واحد، مع الأندية والفرق والملاعب والمدربين والحكام.',
       'en/index.html':'Egy Basketball: results, fixtures and standings for Egyptian basketball in one place, with clubs, teams, courts, coaches and referees.'}
def block(s,i,tag='div'):
    d=0
    for m in re.finditer(r'<div\b|</div>',s[i:]):
        d+=1 if m.group()=='<div' else -1
        if d==0: return i+m.end()
    return i
for f,intro in INTRO.items():
    p=root+'/'+f;s=open(p,encoding='utf-8').read();o=s
    i=s.find('<div class="hero2">')
    if i>=0:
        j=block(s,i);h=re.search(r'<h1>(.*?)</h1>',s[i:j],re.S).group(1)
        s=s[:i]+'<h1 style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);white-space:nowrap">'+h+'</h1>'+s[j:]
    a=s.find('<div class="wp-block-buttons">');e=s.find("<div class='post-bottom'>")
    if a>0 and e>a:
        seg=s[a:e];d=0;k=len(seg)
        for m in re.finditer(r'<div\b|</div>',seg):
            d+=1 if m.group()=='<div' else -1
            if d<0: k=m.start();break
        s=s[:a]+seg[k:]+s[e:]
    i=s.find('<div class="welcome">')
    if i>=0: s=s[:i]+s[block(s,i):]
    f1=s.find('<figure class="wp-block-image size-large has-custom-border">')
    if f1>=0:
        g=s.find('</figure>',f1)+9
        d='rtl' if f=='index.html' else 'ltr'
        s=s[:f1]+'<p class="home-intro" dir="%s" style="margin:18px 8px 6px;font-size:13px;line-height:1.8;color:#666;text-align:center">%s</p>'%(d,intro)+s[g:]
    if s!=o: open(p,'w',encoding='utf-8').write(s);print(f,'cleaned')
    else: print(f,'already clean')
