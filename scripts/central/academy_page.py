# -*- coding: utf-8 -*-
"""Builds p/academy-back-to-basket.html (adults academy + private training, form posts to the directory worker /api/academy/submit) and links it from rent-academies.html. Idempotent. Usage: academy_page.py ROOT"""
import sys,re
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
t=open('/tmp/central/academy_template.html',encoding='utf8').read()
JS=r'''<div class="ok" id="aok">وصلنا طلبك. هنتواصل معاك على رقمك قريب.</div><div class="er" id="aer"></div><script>(function(){var API="https://basket-dir.basket-egypt.workers.dev",T0=Date.now(),f=document.getElementById("af"),btn=document.getElementById("asend"),ok=document.getElementById("aok"),er=document.getElementById("aer");
function AR(){var l=[],c=document.querySelectorAll(".acb:checked");for(var i=0;i<c.length;i++)l.push(c[i].value);if(l.indexOf("كل المناطق")>-1)l=["كل المناطق"];if(document.getElementById("aoth").checked&&v("aother"))l.push(v("aother"));var o=l.join("، "),h=v("aloc");return o?(h&&rt()==="private_home"?o+" - "+h:o):""}function rt(){return v("rt")}
document.getElementById("aoth").addEventListener("change",function(){document.getElementById("aother").style.display=this.checked?"block":"none"});function sh(){document.getElementById("homew").style.display=v("rt")==="private_home"?"block":"none"}document.getElementById("rt").addEventListener("change",sh);sh();
function v(id){return (document.getElementById(id).value||"").trim()}
function bad(id,m){var e=document.getElementById(id);if(e)e.textContent=m||""}
btn.addEventListener("click",function(){["e-name","e-phone","e-age","e-loc","e-c"].forEach(function(i){bad(i,"")});er.style.display="none";var h=false;
var rt=v("rt"),d={_t:T0,website:f.elements["website"].value,request_type:rt,name:v("an"),phone:v("ap"),email:v("ae"),age:v("aa"),level:v("al"),group:v("ag"),days:v("ad"),notes:v("anote"),court_location:AR(),consentAdults:document.getElementById("ac").checked};
if(d.name.length<2){bad("e-name","اكتب اسمك");h=true}
var ph=d.phone.replace(/[٠-٩]/g,function(c){return c.charCodeAt(0)-1632}).replace(/[\s\-()]/g,"");if(!/^[0-9]{8,15}$/.test(ph)){bad("e-phone","اكتب رقم تليفون صحيح بالأرقام");h=true}
var ag=d.age.replace(/[٠-٩]/g,function(c){return c.charCodeAt(0)-1632});if(!/^[0-9]{2}$/.test(ag)||Number(ag)<18){bad("e-age","الأكاديمية للكبار 18 سنة فأكتر");h=true}
if(d.court_location.length<3){bad("e-loc","اكتب المنطقة أو اسم الكمبوند");h=true}
if(!d.consentAdults){bad("e-c","لازم توافق");h=true}
if(h)return;btn.disabled=true;
fetch(API+"/api/academy/submit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return{s:r.status,j:j}})}).then(function(x){if(x.j&&x.j.ok){f.style.display="none";ok.style.display="block"}else{btn.disabled=false;er.textContent=x.s===429?"طلبات كتير، جرب بعد ساعة.":"في بيانات ناقصة أو غلط، راجعها وجرب تاني.";er.style.display="block"}}).catch(function(){btn.disabled=false;er.textContent="حصلت مشكلة في الاتصال، جرب تاني.";er.style.display="block"})})})();</script>'''
t=t.replace('<button type="button" disabled>إرسال (معاينة: الإرسال لسه مش متوصل)</button>','<button type="button" id="asend">إرسال الطلب</button>')
t=t.replace('</form>','</form>'+JS,1)
t=t.replace('<div class="card"><h3>إزاي بنشتغل</h3>','<div class="card"><h3>عايز تلعب بس؟</h3><div>• لو عايز ترجع تلعب كرة سلة مع ناس في منطقتك من غير تدريب، <a href="return-to-basket.html" style="color:#E8590C!important;font-weight:800">سجّل في ارجع للباسكت</a>.</div></div><div class="card"><h3>إزاي بنشتغل</h3>',1)
open(R+'/p/academy-back-to-basket.html','w',encoding='utf8').write(t)
f=R+'/p/rent-academies.html'; s=open(f,encoding='utf8').read()
link='<!--BTB--><h2>أكاديميات للكبار</h2><ul><li><a href="academy-back-to-basket.html">العودة للسلة: أكاديمية كرة سلة خاصة في القاهرة</a> (تدريب فردي أو لمجموعة، في المكان اللي يناسبك)</li><li><a href="return-to-basket.html">ارجع للباسكت: سجّل وارجع العب كرة سلة</a></li></ul><!--/BTB-->'
s=re.sub(r'<!--BTB-->.*?<!--/BTB-->','',s,flags=re.S)
k=s.find('<h2>أكاديميات تلعب في دوري المراحل</h2>')
if k>0: s=s[:k]+link+s[k:]
open(f,'w',encoding='utf8').write(s); print('academy page ok')
