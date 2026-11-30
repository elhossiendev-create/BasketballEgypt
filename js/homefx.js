(function(){
var AR=document.documentElement.lang?/^ar/.test(document.documentElement.lang):!!document.querySelector('[dir=rtl],body.rtl');
if(document.querySelector('.cdb'))AR=document.querySelector('.cdb').getAttribute('data-l')==='ar';
var T=AR?{d:'يوم',h:'ساعة',m:'دقيقة',all:'الكل',cat:'الفئة',day:'اليوم',none:'لا توجد مباريات بهذا الاختيار.',now:'المباراة اليوم'}:{d:'days',h:'hours',m:'min',all:'All',cat:'Category',day:'Day',none:'No matches for this choice.',now:'Match day'};
function pad(n){return n<10?'0'+n:''+n}
var OFF=null;
function srvNow(){return OFF===null?null:performance.now()+OFF}
function fixedTxt(b){var box=b.querySelector('.cdc');box.style.display='none';if(!b.querySelector('.cdf')){var f=document.createElement('div');f.className='cdf';f.style.cssText='font-weight:800;padding:6px 0';f.textContent=AR?'الموعد: 7:00 م بتوقيت القاهرة':'Tip-off: 7:00 PM Cairo time';box.parentNode.insertBefore(f,box.nextSibling)}}
function sync(b){var t0=performance.now();fetch('/favicon.svg?_t='+Date.now(),{method:'HEAD',cache:'no-store'}).then(function(r){var d=Date.parse(r.headers.get('date')||''),age=parseInt(r.headers.get('age')||'0',10)||0;if(isNaN(d))throw 0;var t1=performance.now();OFF=(d+age*1000+(t1-t0)/2)-t1;tick()}).catch(function(){OFF=null;fixedTxt(b)})}
function tick(){var b=document.querySelector('.cdb');if(!b)return;var box=b.querySelector('.cdc');var target=new Date(b.getAttribute('data-t')||'').getTime();if(isNaN(target)){box.style.display='none';return}var now=srvNow();if(now===null)return;var diff=target-now;if(diff<=0){box.style.display='none';var f=b.querySelector('.cdf');if(f)f.remove();return}box.style.display='';var m=Math.floor(diff/60000);
 box.querySelector('[data-u=d]').textContent=pad(Math.floor(m/1440));box.querySelector('[data-u=h]').textContent=pad(Math.floor((m%1440)/60));box.querySelector('[data-u=m]').textContent=pad(m%60)}
(function(){var b=document.querySelector('.cdb');if(!b)return;b.querySelector('.cdc').style.display='none';sync(b);setInterval(tick,30000);setInterval(function(){sync(b)},600000)})();
function mk(label,vals,key,box,st){var g=document.createElement('div');g.className='fg';var l=document.createElement('span');l.className='fl';l.textContent=label;g.appendChild(l);
 ['__all'].concat(vals).forEach(function(v){var b=document.createElement('button');b.type='button';b.textContent=v==='__all'?T.all:v;b.setAttribute('aria-pressed',v==='__all'?'true':'false');
  b.onclick=function(){st[key]=v;g.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});apply()};g.appendChild(b)});box.appendChild(g)}
var cards=[],st={cat:'__all',day:'__all'},empty;
function apply(){var any=false;cards.forEach(function(c){var ok=(st.cat==='__all'||c.cat===st.cat)&&(st.day==='__all'||c.day===st.day);c.el.style.display=ok?'':'none';if(ok)any=true});if(empty)empty.style.display=any?'none':''}
function init(){var host=document.querySelector('.cols2 .card');if(!host||host.getAttribute('data-fx')||host.querySelector('.ms'))return;var mcs=host.querySelectorAll('.mc');if(mcs.length<2)return;host.setAttribute('data-fx','1');
 var cats=[],days=[];
 mcs.forEach(function(el){var s=el.querySelector('small');var p=(s?s.textContent:'').split('|').map(function(x){return x.trim()});var cat=p[0]||'',day=(p[1]||'').replace(/\s*20\d\d$/,'');cards.push({el:el,cat:cat,day:day});if(cat&&cats.indexOf(cat)<0)cats.push(cat);if(day&&days.indexOf(day)<0)days.push(day)});
 var box=document.createElement('div');box.className='fx';
 if(days.length>1)mk(T.day,days,'day',box,st);if(cats.length>1)mk(T.cat,cats,'cat',box,st);
 var h2=host.querySelector('h2');h2.parentNode.insertBefore(box,h2.nextSibling);
 empty=document.createElement('p');empty.className='fe';empty.textContent=T.none;empty.style.display='none';mcs[mcs.length-1].parentNode.appendChild(empty);
 var css=document.createElement('style');css.textContent='.fx{margin:6px 0 10px}.fg{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 6px}.fl{font-size:12px;font-weight:700;color:#1B2A41;opacity:.7}.fg button{font:inherit;font-size:12px;padding:3px 10px;border:1px solid #E8590C;border-radius:999px;background:#fff;color:#1B2A41;cursor:pointer}.fg button[aria-pressed=true]{background:#E8590C;color:#fff}.fe{font-size:14px;color:#1B2A41}';document.head.appendChild(css)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
window.addEventListener('load',function(){setTimeout(init,300)});
})();
