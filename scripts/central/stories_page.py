# -*- coding: utf-8 -*-
"""Builds p/stories.html ("مواقف وطرائف"): empty story-submission page (form -> worker /api/story/submit). No invented stories. Reuses academy_template.html chrome. Idempotent. Usage: stories_page.py ROOT"""
import sys,re
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
t=open('/tmp/central/academy_template.html',encoding='utf8').read()
TITLE='مواقف وطرائف من ملاعب كرة السلة'
OLD='العودة للسلة: أكاديمية كرة السلة للكبار في المعادي'
t=t.replace(OLD,TITLE)
t=t.replace('academy-back-to-basket.html','stories.html')
DESC='شارك موقفك أو طرفة حصلت في ملاعب كرة السلة، لاعب أو مدرب أو إداري أو مشجع أو ولي أمر. بنراجع القصص قبل النشر.'
t=re.sub(r'أكاديمية لتدريب الكبار \(18 سنة فأكثر\)[^"]*',DESC,t)
t=re.sub(r'عندك ملعب كرة سلة للإيجار أو أكاديمية؟[^"]*',DESC,t)
t=t.replace('<p>أكاديمية للكبار 18 سنة فأكتر، المعادي</p>','<p>شارك موقفك، ونراجعه قبل النشر</p>')
i=t.index("<div class='post-body entry-content float-container'>")
j=t.index('<!--SHR-->')
head=t[i:j]
st=re.search(r'<style>.*?</style>',head,flags=re.S).group(0)
body='''<div class='post-body entry-content float-container'><div dir="rtl" style="text-align:right">'''+st+'''<div class="vn"><p>ملاعب السلة مليانة مواقف وطرائف. لو عندك موقف حصل معاك أو شفته، شاركنا بيه. بنراجع كل قصة قبل النشر، وممكن نعدّل في الصياغة.</p>
<div class="card"><h3>قبل ما تكتب</h3><div>• متكتبش اسم أي طفل أو لاعب أقل من 18 سنة.</div><div>• متذكرش اسم أي شخص من غير موافقته.</div><div>• مفيش إساءة لأندية أو حكام أو لاعبين أو أي حد.</div><div>• مش كل قصة بتتنشر، والنشر بعد مراجعة إدارة الموقع بس.</div></div>
<div class="card"><h3>القصص المنشورة</h3><div>لسه مفيش مواقف منشورة. أول قصة ممكن تكون قصتك.</div></div>
<form id="sf" novalidate><div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
<label for="sr">أنت مين؟ *</label><select id="sr" name="role"><option value="">اختار</option><option value="player">لاعب</option><option value="coach">مدرب</option><option value="admin">إداري</option><option value="fan">مشجع</option><option value="parent">ولي أمر</option></select><div class="fe" id="e-role"></div>
<label for="ss">اكتب موقفك *</label><textarea id="ss" name="story" maxlength="2000" style="min-height:160px"></textarea><div class="fe" id="e-story"></div>
<label for="sn">اسمك أو لقبك اللي يتنشر (اختياري)</label><input type="text" id="sn" name="name" maxlength="60"><div class="fe" id="e-n"></div>
<label for="sc">إيميل أو تليفون لو محتاجين نسألك (اختياري، مش بيتنشر)</label><input type="text" id="sc" name="contact" maxlength="100" dir="ltr">
<label class="ck"><input type="checkbox" id="scn" required><span>عندي 18 سنة أو أكتر، ومفيهاش اسم طفل أو شخص من غير موافقته، وموافق إن الموقع يراجع القصة ويعدّل صياغتها وينشرها لو اتقبلت.</span></label><div class="fe" id="e-c"></div>
<button type="button" id="ssend">إرسال القصة</button>
</form><div class="ok" id="sok">وصلتنا قصتك، شكراً. هنراجعها قبل أي نشر.</div><div class="er" id="ser"></div></div>
<script>(function(){var API="https://basket-dir.basket-egypt.workers.dev",T0=Date.now(),f=document.getElementById("sf"),btn=document.getElementById("ssend"),ok=document.getElementById("sok"),er=document.getElementById("ser");
function v(i){return (document.getElementById(i).value||"").trim()}
function bad(i,m){var e=document.getElementById(i);if(e)e.textContent=m||""}
btn.addEventListener("click",function(){["e-role","e-story","e-c"].forEach(function(i){bad(i,"")});er.style.display="none";var h=false;
var d={_t:T0,website:f.elements["website"].value,role:v("sr"),story:v("ss"),name:v("sn"),contact:v("sc"),consent:document.getElementById("scn").checked};
if(!d.role){bad("e-role","اختار صفتك");h=true}
if(d.story.length<30){bad("e-story","اكتب القصة (30 حرف على الأقل)");h=true}
if(!d.consent){bad("e-c","لازم توافق");h=true}
if(h)return;btn.disabled=true;
fetch(API+"/api/story/submit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return{s:r.status,j:j}})}).then(function(x){if(x.j&&x.j.ok){f.style.display="none";ok.style.display="block"}else{btn.disabled=false;er.textContent=x.s===429?"طلبات كتير، جرب بعد ساعة.":"في بيانات ناقصة أو غلط، راجعها وجرب تاني.";er.style.display="block"}}).catch(function(){btn.disabled=false;er.textContent="حصلت مشكلة في الاتصال، جرب تاني.";er.style.display="block"})})})();</script></div></div></div>'''
t=t[:i]+body+t[j:]
open(R+'/p/stories.html','w',encoding='utf8').write(t); print('stories page ok')
