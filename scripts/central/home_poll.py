# Homepage poll under the final banner (same pm_<id> poll as the match page). AR + EN. Idempotent. Usage: home_poll.py ROOT
import re,sys,datetime
sys.path.insert(0,'/tmp/central')
from poll_block import poll
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
MID=2900
def build(lang,s):
    m=re.search(r'<div class="cdb" data-l="%s" data-t="([^"]+)"'%lang,s)
    if not m: return None
    t=datetime.datetime.fromisoformat(m.group(1));ms=int(t.timestamp()*1000)
    if lang=='ar':
        h=poll(MID,'الاتحاد السكندري','الأهلي','https://egybasketball.com/p/m-%d.html?s=2#poll'%MID,ms,'دوري المرتبط رجال',False,'7:00 م')
        h=h.replace("href','#mcard'","href','p/m-%d.html#mcard'"%MID).replace('شوف نتيجة المباراة بالأعلى','شوف نتيجة المباراة')
    else:
        h=poll(MID,'Ittihad Alexandria','Al Ahly','https://egybasketball.com/p/m-%d.html?s=2#poll'%MID,ms,'Murtabit League men',False,'7:00 PM')
        for a,b in [("مين هيكسب؟ توقعك للمباراة","Who will win? Your prediction"),
          ("توقع | آخر تحديث للأرقام (لحظة فتح الصفحة): اليوم '","predictions | numbers last updated (when you opened the page): today '"),
          ("'ar-EG'","'en-GB'"),("hour:'numeric',minute:'2-digit'","hour:'numeric',minute:'2-digit',hour12:true"),
          ("التصويت اتقفل. النتيجة النهائية للتوقعات:","Voting is closed. Final predictions:"),
          ("شوف نتيجة المباراة بالأعلى","See the match result"),("✓ تم النسخ","✓ Copied"),("🔗 نسخ الرابط","🔗 Copy link"),("📲 واتساب","📲 WhatsApp"),
          ("صوت واحد لكل جهاز، ولا يمكن تغيير التصويت بعد الإرسال. المباراة الساعة 7:00 PM بتوقيت القاهرة، والتصويت بيقفل مع بدايتها.","One vote per device, and a vote cannot be changed after it is sent. The match is at 7:00 PM Cairo time, and voting closes when it starts."),
          ("توقع من الفائز في مباراة Murtabit League men: ","Who wins? Prediction for the Murtabit League men game: ")]:
            h=h.replace(a,b)
        h=h.replace("href','#mcard'","href','../p/m-%d.html#mcard'"%MID)
        h=h.replace('<h3>Who will win? Your prediction</h3>','<h3>Who will win? Your prediction</h3>')
        h=h.replace('<a id="pl-wa"','<a id="pl-wa"').replace('dir="rtl"','')
        h=h.replace('<div id="poll">','<div id="poll" dir="ltr" style="text-align:left">')
    return '<!--HPOLL-->'+h+'<!--/HPOLL-->'
n=0
for f,lang in (('index.html','ar'),('en/index.html','en')):
    p=R+'/'+f;s=open(p,encoding='utf8').read()
    _i=s.find('<div class="cdb"')  # SUPERCUP-GUARD: banner swapped to another event
    if _i>=0 and 'الاتحاد السكندري' not in s[_i:_i+1500] and 'Ittihad Alexandria' not in s[_i:_i+1500]: print('banner swapped, skip',f); continue
    b=build(lang,s)
    if not b: print('no banner',f);continue
    t=re.sub(r'<!--HPOLL-->.*?<!--/HPOLL-->','',s,flags=re.S)
    t=re.sub(r'<!--HROW--><style>\.hm \.hrow\{.*?</style><div class="hm"><div class="hrow">','',t,flags=re.S)
    t=re.sub(r'<!--HROW--><style>\.hrow\{.*?</style><div class="hrow">','',t,flags=re.S)
    t=t.replace('</div></div><!--/HROW-->','').replace('</div><!--/HROW-->','')
    t=re.sub(r'<div class="bsh">.*?</script></div></div>','</div>',t,flags=re.S)
    ci=t.find('<div class="cdb"')
    if ci<0: print('banner missing',f);continue
    sa=t.rfind('<style>',0,ci)
    m2=re.compile(r'<div class="cdb".*?class="go"[^>]*>[^<]*</a></div>',re.S).match(t,ci)
    if not m2 or sa<0 or ci-sa>6000: print('banner parse fail',f);continue
    banner=t[sa:m2.end()]
    mp=re.search(r'class="mp" href="([^"]+)"',banner); mpu=mp.group(1) if mp else ''
    if lang=='ar': TXB='نهائي دوري المرتبط (رجال): الاتحاد السكندري × الأهلي، الاثنين 30 نوفمبر 2026، 7:00 م بتوقيت القاهرة'; LW='📲 واتساب'; LC='🔗 نسخ الرابط'; LD='✓ تم النسخ'; MPT='الموقع على الخريطة'
    else: TXB='Murtabit League final (men): Ittihad Alexandria x Al Ahly, Mon 30 Nov 2026, 7:00 PM Cairo time'; LW='📲 WhatsApp'; LC='🔗 Copy link'; LD='✓ Copied'; MPT='Map'
    import json as _j
    bsh=('<div class="bsh"><style>.cdb{padding:8px 12px!important}.cdb .tg{font-size:13px!important}.cdb .tm{font-size:17px!important;margin:4px 0!important}.cdb .wh{font-size:12px!important;margin:0 0 4px!important}.cdb .cdc{gap:8px!important;margin:0 0 4px!important}.cdb .cdc div{min-width:50px!important;padding:2px 4px!important}.cdb .cdc b{font-size:18px!important}.cdb .cdc span{font-size:11px!important}.cdb .nt{font-size:12px!important}.cdb .bsh{display:flex;justify-content:center;gap:8px;margin-top:6px;flex-wrap:wrap}.cdb .bsh a.go{margin-top:0!important;padding:5px 12px!important;font-size:12px!important;border-radius:14px!important}.cdb .bsh a{color:#fff!important;text-decoration:none;font-weight:700;font-size:12px;padding:5px 12px;border-radius:14px;cursor:pointer}</style>'
      '<a class="bwa" style="background:#25D366" target="_blank" rel="noopener">%s</a><a class="bcp" href="#" style="background:#E8590C">%s</a>'
      '<script>(function(){var U="https://egybasketball.com/p/m-2900.html",M=%s,TX=%s+(M?"\\n%s: "+M:"");var b=document.currentScript.parentNode,w=b.querySelector(".bwa"),c=b.querySelector(".bcp");w.href="https://wa.me/?text="+encodeURIComponent(TX+"\\n"+U);c.addEventListener("click",function(e){e.preventDefault();var o=c.textContent;function d(){c.textContent=%s;setTimeout(function(){c.textContent=o},1800)}if(navigator.clipboard)navigator.clipboard.writeText(TX+"\\n"+U).then(d,d);else{var t=document.createElement("textarea");t.value=TX+"\\n"+U;document.body.appendChild(t);t.select();try{document.execCommand("copy")}catch(x){}t.remove();d()}})})()</script></div>')%(LW,LC,_j.dumps(mpu),_j.dumps(TXB,ensure_ascii=False),MPT,_j.dumps(LD,ensure_ascii=False))
    # owner 2026-11-30: move the details button onto the share row, all three same size
    gm=re.search(r'<a class="go"[^>]*>[^<]*</a>',banner)
    gox=gm.group(0) if gm else ''
    if gox: banner=banner.replace(gox,'',1)
    bsh=bsh.replace('<a class="bwa"',gox+'<a class="bwa"',1) if gox else bsh
    banner=banner[:-6]+bsh+'</div>'
    t=t[:sa]+t[m2.end():]
    k=t.find('<!--vbtn-->')
    if k<0: print('vbtn anchor missing',f);continue
    css='<style>.hm .hrow{display:flex;flex-direction:row;gap:14px;align-items:stretch;flex-wrap:wrap;margin:12px 0}.hm .hrow>.cdb{order:0;flex:2 1 0;min-width:340px;width:auto;margin:0!important}.hm .hrow>#poll{flex:1 1 0;min-width:240px;margin:0!important;display:flex;flex-direction:column;justify-content:center}@media(max-width:700px){.hm .hrow{display:block}.hm .hrow>.cdb{margin:0 0 12px!important}}</style>'
    t=t[:k]+'<!--HROW-->'+css+'<div class="hm"><div class="hrow">'+banner+b[len('<!--HPOLL-->'):-len('<!--/HPOLL-->')].join(['<!--HPOLL-->','<!--/HPOLL-->'])+'</div></div><!--/HROW-->'+t[k:]
    # desktop: the two directory buttons live in the (otherwise empty) template sidebar; the row under the banner shows on mobile only
    t=re.sub(r'<!--SBTN-->.*?<!--/SBTN-->','',t,flags=re.S)
    t=t.replace('<!--vbtn--><div class="vb-m">','<!--vbtn-->').replace('</div><!--/vbtn-->','<!--/vbtn-->')
    vm=re.search(r'<!--vbtn-->(.*?)<!--/vbtn-->',t,flags=re.S)
    if vm:
        links=re.findall(r"<a href='([^']+)' style='[^']*'>([^<]+)</a>",vm.group(1))
        if len(links)==2:
            sty=['background:#E8590C;font-size:17px','background:#1B2A41;font-size:16px']
            sb='<!--SBTN--><style>#sbtn{display:none}@media(min-width:900px){#sbtn{display:block;padding:214px 10px 14px}#sbtn a{display:block;text-align:center;color:#fff!important;font-weight:800;border-radius:12px;padding:14px 12px;text-decoration:none;margin:0 0 12px}.vb-m{display:none!important}.sidebar_top_wrapper.no-items{display:block!important}}</style><div id="sbtn">'+''.join('<a href="%s" style="%s">%s</a>'%(h,sty[i],x) for i,(h,x) in enumerate(links))+'</div><!--/SBTN-->'
            t=t.replace('<!--vbtn-->','<!--vbtn--><div class="vb-m">',1).replace('<!--/vbtn-->','</div><!--/vbtn-->',1)
            mk="id='sidebar_top' name="
            ki=t.find(mk)
            if ki>0:
                ke=t.find('>',ki)+1
                t=t[:ke]+sb+t[ke:]
            else: print('sidebar_top missing',f)
    if t!=s: open(p,'w',encoding='utf8').write(t);n+=1
print('home_poll files',n)
