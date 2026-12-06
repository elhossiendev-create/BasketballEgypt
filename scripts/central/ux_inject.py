# -*- coding: utf-8 -*-
import re
s=open('/tmp/central/team_out/giza-u16-boys-linked.html',encoding='utf8').read()
CSS='''<style>.uxb{direction:rtl;margin:10px 0;padding:10px;background:#fff;border:2px solid #E8590C;border-radius:10px;font-family:Tahoma,Arial,sans-serif}.uxb .r{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0}.uxb label{font-size:13px;font-weight:700;color:#1B2A41;display:block}.uxb select,.uxb input[type=search]{font:16px Tahoma,Arial;padding:6px;border:1px solid #1B2A41;border-radius:6px;min-width:0;max-width:100%;background:#fff;color:#1B2A41}.uxb .c{flex:1 1 140px}.uxb .c select,.uxb .c input{width:100%;box-sizing:border-box}.uxb button{font:700 14px Tahoma,Arial;border:0;border-radius:16px;padding:7px 14px;background:#E8590C;color:#fff;cursor:pointer}.uxb button.g{background:#1B2A41}.uxb .n{font-size:13px;color:#1B2A41;margin-top:4px}.ux-sh{margin-right:6px;font-size:12px;cursor:pointer;background:#1B2A41;color:#fff;border:0;border-radius:10px;padding:2px 8px}</style>'''
BAR='''<div class="uxb" id="uxb"><div class="r"><div class="c"><label for="ux-q">بحث باسم النادي أو الفريق</label><input type="search" id="ux-q" placeholder="مثال: الزمالك"></div><div class="c"><label for="ux-t">فريق</label><select id="ux-t"><option value="">كل الفرق</option></select></div><div class="c"><label for="ux-d">يوم</label><select id="ux-d"><option value="">كل الأيام</option></select></div></div><div class="r"><label><input type="checkbox" id="ux-p"> المؤجلة فقط</label><button class="g" id="ux-r" type="button">إعادة ضبط</button><button id="ux-pr" type="button">طباعة الجدول</button></div><div class="n" id="ux-n"></div></div>'''
JS='''<script>(function(){
var N=function(s){return(s||"").replace(/[\\u064B-\\u0652\\u0640]/g,"").replace(/[أإآ]/g,"ا").replace(/ى/g,"ي").replace(/ة/g,"ه").replace(/\\s+/g," ").trim().toLowerCase()};
var tb=[].filter.call(document.querySelectorAll("details.grp table"),function(t){var h=t.querySelector("th");return h&&h.textContent.trim()==="الفريق الأول"});
var rows=[],cur="",teams={},dates=[];
tb.forEach(function(t){[].forEach.call(t.querySelectorAll("tbody tr"),function(tr){var td=tr.children;
 if(td.length===1){cur=td[0].textContent.trim();if(dates.indexOf(cur)<0)dates.push(cur);rows.push({tr:tr,h:1,d:cur});return}
 var nm=function(c){var a=c.querySelector("a");return(a?a.textContent:c.textContent).trim()};
 var a=nm(td[0]),b=nm(td[td.length-2]);teams[a]=1;teams[b]=1;
 var post=tr.textContent.indexOf("مؤجلة")>-1;
 var sc=td.length===5?[td[1].textContent.trim(),td[2].textContent.trim()]:null;
 var r={tr:tr,a:a,b:b,d:cur,p:post,sc:sc,k:N(a+" "+b)};rows.push(r);
 if(sc&&td.length===5){var s=document.createElement("button");s.className="ux-sh";s.type="button";s.textContent="مشاركة";s.onclick=function(){share(r)};td[4].appendChild(s)}
})});
var Q=document.getElementById("ux-q"),T=document.getElementById("ux-t"),D=document.getElementById("ux-d"),P=document.getElementById("ux-p"),NN=document.getElementById("ux-n");
Object.keys(teams).sort(function(x,y){return x.localeCompare(y,"ar")}).forEach(function(k){var o=document.createElement("option");o.value=k;o.textContent=k;T.appendChild(o)});
dates.forEach(function(k){var o=document.createElement("option");o.value=k;o.textContent=k;D.appendChild(o)});
function apply(){var q=N(Q.value),t=T.value,d=D.value,p=P.checked,vis=0,last=null,lastv=0;
 rows.forEach(function(r){if(r.h){if(last)last.tr.style.display=lastv?"":"none";last=r;lastv=0;return}
  var ok=(!q||r.k.indexOf(q)>-1)&&(!t||r.a===t||r.b===t)&&(!d||r.d===d)&&(!p||r.p);r.tr.style.display=ok?"":"none";if(ok){vis++;lastv++}});
 if(last)last.tr.style.display=lastv?"":"none";
 NN.textContent=(q||t||d||p)?("المعروض: "+vis+" مباراة"):("كل المباريات: "+vis);
 var h="#"+["q="+encodeURIComponent(Q.value),"team="+encodeURIComponent(t),"date="+encodeURIComponent(d),p?"postponed=1":""].filter(function(x){return x&&!/=$/.test(x)}).join("&");history.replaceState(null,"",h==="#"?location.pathname:h)}
[Q,T,D,P].forEach(function(e){e.addEventListener("input",apply);e.addEventListener("change",apply)});
document.getElementById("ux-r").onclick=function(){Q.value="";T.value="";D.value="";P.checked=false;apply()};
function share(r){var t=r.a+" "+r.sc[0]+" - "+r.sc[1]+" "+r.b+"\\nناشئين تحت 16 سنة، منطقة الجيزة\\n"+location.href.split("#")[0];
 if(navigator.share){navigator.share({text:t}).catch(function(){})}else{window.open("https://wa.me/?text="+encodeURIComponent(t))}}
document.getElementById("ux-pr").onclick=function(){var w=window.open("");if(!w)return;var h='<html dir="rtl"><head><meta charset="utf-8"><title>جدول المباريات</title><style>body{font-family:Tahoma,Arial;color:#000}table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}td,th{border:1px solid #888;padding:3px}th{background:#eee}.ux-sh{display:none}</style></head><body><h3>مباريات منطقة الجيزة ناشئين تحت 16 سنة</h3>';
 tb.forEach(function(t){var c=t.cloneNode(true);[].forEach.call(c.querySelectorAll("tbody tr"),function(tr,i){});var src=t.querySelectorAll("tbody tr");[].forEach.call(c.querySelectorAll("tbody tr"),function(tr,i){if(src[i].style.display==="none")tr.remove()});[].forEach.call(c.querySelectorAll(".ux-sh"),function(x){x.remove()});h+=c.outerHTML});
 h+='<p style="font-size:11px">egybasketball.com</p></body></html>';w.document.write(h);w.document.close();w.focus();w.print()};
var m=location.hash.slice(1).split("&");m.forEach(function(x){var kv=x.split("="),v=decodeURIComponent(kv[1]||"");if(kv[0]==="q")Q.value=v;if(kv[0]==="team")T.value=v;if(kv[0]==="date")D.value=v;if(kv[0]==="postponed")P.checked=true});apply()})();</script>'''
i=s.find('<details class="grp"')
s=s[:i]+CSS+BAR+s[i:]
s=s.replace('</body>',JS+'</body>',1)
open('/tmp/central/team_out/giza-u16-boys-ux.html','w',encoding='utf8').write(s)
print(len(JS)+len(CSS)+len(BAR))
