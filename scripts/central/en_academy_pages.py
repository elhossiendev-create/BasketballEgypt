# -*- coding: utf-8 -*-
"""English twins: en/p/en-academy-back-to-basket.html and en/p/en-return-to-basket.html (forms post to the same worker, lang=en; area values stay canonical Arabic so admin counts merge). Built from en-contact.html chrome. Usage: en_academy_pages.py ROOT"""
import sys,re
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
base=re.sub(r'<!--PROMO-->.*?<!--/PROMO-->','',open(R+'/en/p/en-contact.html',encoding='utf8').read(),flags=re.S)
ar=open(R+'/p/academy-back-to-basket.html',encoding='utf8').read()
i0=ar.find("<div class='post-body"); STYLE=re.search(r'<style>.*?</style>',ar[i0:],flags=re.S).group(0)
STYLE=STYLE.replace('</style>','.vn{direction:ltr;text-align:left}.vn .ck{flex-direction:row}.vn a{word-break:normal!important}</style>')
ZONES=[('كل المناطق','All areas (anywhere in Cairo)'),('شرق القاهرة','East Cairo'),('غرب القاهرة','West Cairo'),('جنوب القاهرة','South Cairo'),('شمال القاهرة','North Cairo'),('وسط القاهرة','Central Cairo')]
AREAS=[('المعادي','Maadi'),('مدينة نصر','Nasr City'),('القاهرة الجديدة','New Cairo'),('مصر الجديدة','Heliopolis'),('الزمالك','Zamalek'),('الشروق','Shorouk'),('أكتوبر','6th of October'),('الشيخ زايد','Sheikh Zayed'),('الدقي','Dokki'),('المهندسين','Mohandessin')]
def cb(v,l): return '<label class="ck"><input type="checkbox" class="acb" value="%s"><span>%s</span></label>'%(v,l)
AREABOX='<label>Area(s) that suit you in Cairo *</label><div id="aareas" class="ack"><div style="font-weight:700;margin:4px 0">Broad zones</div>'+''.join(cb(*z) for z in ZONES)+'<div style="font-weight:700;margin:8px 0 4px">Specific areas (pick more than one if you like)</div>'+''.join(cb(*a) for a in AREAS)+'<label class="ck"><input type="checkbox" id="aoth"><span>Another area</span></label><input type="text" id="aother" maxlength="60" placeholder="Write the area" style="display:none;margin-top:6px"></div><div class="fe" id="e-loc"></div>'
HP='<div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>'
COMMON_FIELDS='<label for="an">Name *</label><input type="text" id="an" maxlength="80"><div class="fe" id="e-name"></div><label for="ap">Phone or WhatsApp number *</label><input type="tel" id="ap" maxlength="15" inputmode="numeric" dir="ltr"><div class="fe" id="e-phone"></div><label for="ae">Email (optional)</label><input type="email" id="ae" maxlength="100" dir="ltr">'
LEVEL='<label for="aa">Age *</label><input type="text" id="aa" maxlength="3" inputmode="numeric"><div class="fe" id="e-age"></div><label for="al">Your level</label><select id="al"><option value="beginner">Beginner</option><option value="return">Returning to the game</option><option value="intermediate">Intermediate</option></select><label for="ag">Group</label><select id="ag"><option value="men">Men</option><option value="women">Women</option></select>'
JS='''<div class="ok" id="aok">%(ok)s</div><div class="er" id="aer"></div><script>(function(){var API="https://basket-dir.basket-egypt.workers.dev",T0=Date.now(),f=document.getElementById("af"),btn=document.getElementById("asend"),ok=document.getElementById("aok"),er=document.getElementById("aer");
function v(id){var e=document.getElementById(id);return e?(e.value||"").trim():""}
function bad(id,m){var e=document.getElementById(id);if(e)e.textContent=m||""}
function rt(){return v("rt")}
function AR(){var l=[],c=document.querySelectorAll(".acb:checked");for(var i=0;i<c.length;i++)l.push(c[i].value);if(l.indexOf("كل المناطق")>-1)l=["كل المناطق"];if(document.getElementById("aoth").checked&&v("aother"))l.push(v("aother"));var o=l.join("، "),h=v("aloc");return o?(h&&rt()==="private_home"?o+" - "+h:o):""}
document.getElementById("aoth").addEventListener("change",function(){document.getElementById("aother").style.display=this.checked?"block":"none"});
function sh(){var w=document.getElementById("homew");if(w)w.style.display=rt()==="private_home"?"block":"none"}var r=document.getElementById("rt");if(r)r.addEventListener("change",sh);sh();
btn.addEventListener("click",function(){["e-name","e-phone","e-age","e-loc","e-c"].forEach(function(i){bad(i,"")});er.style.display="none";var h=false;
var d={_t:T0,lang:"en",website:f.elements["website"].value,request_type:rt(),name:v("an"),phone:v("ap"),email:v("ae"),age:v("aa"),level:v("al"),group:v("ag"),days:v("ad"),notes:v("anote"),court_location:AR(),consentAdults:document.getElementById("ac").checked};
if(d.name.length<2){bad("e-name","Enter your name");h=true}
var ph=d.phone.replace(/[\\s\\-()]/g,"");if(!/^[0-9]{8,15}$/.test(ph)){bad("e-phone","Enter a valid phone number, digits only");h=true}
if(!/^[0-9]{1,2}$/.test(d.age)){bad("e-age","Enter your age in numbers");h=true}
if(d.court_location.length<3){bad("e-loc","Pick at least one area");h=true}
if(!d.consentAdults){bad("e-c","Please agree to continue");h=true}
if(h)return;btn.disabled=true;
fetch(API+"/api/academy/submit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return{s:r.status,j:j}})}).then(function(x){if(x.j&&x.j.ok){f.style.display="none";ok.style.display="block"}else{btn.disabled=false;er.textContent=x.s===429?"Too many requests, try again in an hour.":"Some details are missing or wrong. Please check and try again.";er.style.display="block"}}).catch(function(){btn.disabled=false;er.textContent="Connection problem, please try again.";er.style.display="block"})})})();</script>'''
WARN='<div class="warn" style="margin-top:8px">The training place is set by the number of people who choose each area. When enough people in an area sign up, we contact you.</div>'
WARN2='<div class="warn" style="margin-top:8px">Based on the number of people in each area, we create a WhatsApp group for that area and contact you with times and a court booking. Signing up does not confirm a booking or commit you to a time.</div>'
def page(kind):
    if kind=='academy':
        T='Back to Basket: a private basketball academy in Cairo'; H='Back to Basket'; SUB='A private academy for all ages, in Cairo'
        D='A private basketball academy for all ages in Cairo: individual or group training of any size, at a place that suits you. Sign up on the page.'
        body='''<div class="vn"><p>"Back to Basket" is a private academy for all ages in Cairo. If you used to play and want to come back, or you are just starting, you can train alone or with your group, any size, at a place that suits you.</p>
<div class="card"><h3>Just want to play?</h3><div>&bull; If you want to play basketball again with people in your area, without coaching, <a href="en-return-to-basket.html" style="color:#E8590C!important;font-weight:800">sign up for Return to Basket</a>.</div></div>
<div class="card"><h3>How it works</h3><div>&bull; Private training, individual or group, with no minimum or maximum size.</div><div>&bull; Levels: beginner, returning to the game, intermediate.</div><div>&bull; Training anywhere in Cairo that you choose: a court, a club, or a private court in a villa or compound.</div><div>&bull; Times and number of sessions are set with you.</div><div>&bull; Training for men and for women.</div><div>&bull; Place, times and prices are confirmed with you after you send your request.</div></div>
<div class="warn">The academy is for all ages.</div>
<form id="af" novalidate>'''+HP+'''<label for="rt">Request type *</label><select id="rt"><option value="private_single">Individual private training</option><option value="private_small">Private training for a small group (2 to 4)</option><option value="group">Training for a larger group (more than 4)</option><option value="private_home">Training at my own private court (villa or compound)</option></select>'''+COMMON_FIELDS+AREABOX+'<div id="homew" style="display:none"><label for="aloc">Compound name or approximate address of the court (optional)</label><input type="text" id="aloc" maxlength="100"></div>'+WARN+LEVEL+'''<label for="ad">Days and times that suit you (optional)</label><input type="text" id="ad" maxlength="200"><label for="anote">Notes (optional)</label><textarea id="anote" maxlength="500"></textarea><label class="ck"><input type="checkbox" id="ac"><span>I agree that my details are sent to the academy so they can contact me about my request only.</span></label><div class="fe" id="e-c"></div><button type="button" id="asend">Send request</button></form>'''+JS%{'ok':'We received your request. We will contact you on your number soon.'}+'</div>'
        fn='en-academy-back-to-basket.html'; arfn='academy-back-to-basket.html'
    else:
        T='Return to Basket: sign up and play basketball again'; H='Return to Basket'; SUB='For all ages, in Cairo'
        D='Sign up if you want to play basketball again. Pick your areas and times, and when enough people sign up in an area we create a WhatsApp group.'
        body='''<div class="vn"><p>Used to play basketball and drifted away? Or want to start? Sign up and get back on the court with people like you.</p>
<div class="card"><h3>How it works</h3><div>&bull; Sign up and pick your area or areas in Cairo.</div><div>&bull; When enough people sign up in an area, we create a WhatsApp group for that area.</div><div>&bull; We contact you with suggested times and a court booking, confirmed in the group.</div><div>&bull; Sign-up is for all ages, all levels.</div></div>
<div class="card"><h3>Want private coaching?</h3><div>&bull; For training with a coach, individual or group, see <a href="en-academy-back-to-basket.html" style="color:#E8590C!important;font-weight:800">Back to Basket</a>.</div></div>
<div class="warn">Sign-up is for all ages.</div>
<form id="af" novalidate>'''+HP+'<input type="hidden" id="rt" value="play">'+COMMON_FIELDS+AREABOX+WARN2+LEVEL+'''<label for="ad">Days and times that suit you</label><input type="text" id="ad" maxlength="200"><label for="anote">Notes (optional)</label><textarea id="anote" maxlength="500"></textarea><label class="ck"><input type="checkbox" id="ac"><span>I agree that my details are sent to the site team so they can contact me about play groups only.</span></label><div class="fe" id="e-c"></div><button type="button" id="asend">Send</button></form>'''+JS%{'ok':'You are signed up. When a group forms in your area we will contact you on your number.'}+'</div>'
        fn='en-return-to-basket.html'; arfn='return-to-basket.html'
    t=base
    NEWURL='https://egybasketball.com/en/p/'+fn
    t=t.replace('https://egybasketball.com/en/p/en-contact.html',NEWURL).replace('https://egybasketball.com/en/pen-contact.html','https://egybasketball.com/en/p/'+fn)
    t=t.replace('https://egybasketball.com/p/contact.html','https://egybasketball.com/p/'+arfn)
    t=t.replace('Contact us | Egy Basketball',T+' | Egy Basketball')
    t=t.replace('"name":"Contact us"','"name":"%s"'%T)
    t=t.replace("<div class=\"h1x\"><a href='../index.html'>Contact us</a></div><p>Get in touch, we will reply</p>",'<div class="h1x"><a href=\'../index.html\'>%s</a></div><p>%s</p>'%(H,SUB))
    t=t.replace("<h1 class='post-title entry-title'>Contact us</h1>","<h1 class='post-title entry-title'>%s</h1>"%T)
    t=re.sub(r'(<h1[^>]*class=["\'][^"\']*post-title[^"\']*["\'][^>]*>).*?(</h1>)', lambda m: m.group(1)+T+m.group(2), t, count=1, flags=re.S)
    t=re.sub(r'(<div class="h1x"><a[^>]*>).*?(</a></div>)', lambda m: m.group(1)+H+m.group(2), t, count=1, flags=re.S)
    t=t.replace('\nContact us\n</a>','\n%s\n</a>'%H)
    t=re.sub(r'(<meta data-seo="1" (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',lambda m:m.group(1)+D,t)
    t=re.sub(r'("headline":"[^"]*","description":")[^"]*',lambda m:m.group(1)+D,t)
    i=_find_body(t)
    j=_find_end(t, i)
    open_tag=t[i:t.index('>',i)+1]
    t=t[:i]+open_tag+'<div dir="ltr" style="text-align:left">'+STYLE+body+'</div></div>'+t[j:]
    open(R+'/en/p/'+fn,'w',encoding='utf8').write(t)
    print(fn,'ok')

def _find_body(t):
    """The post body opens with single or double quotes depending on the template generation."""
    for pat in ("<div class='post-body", '<div class="post-body'):
        k = t.find(pat)
        if k >= 0:
            return k
    raise SystemExit('en_academy_pages: no post-body container in the template')


def _find_end(t, start):
    """First end anchor after the body: share row, post-bottom, article close, else </body>."""
    for pat in ('<!--SHR-->', "<div class='post-bottom'", '<div class="post-bottom', '</article>', '</body>'):
        k = t.find(pat, start)
        if k >= 0:
            return k
    return len(t)

page('academy'); page('return')
