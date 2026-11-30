(function(){
var AR=(document.documentElement.lang||'ar').indexOf('ar')===0;
var MON={'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,'أغسطس':8,'اغسطس':8,'سبتمبر':9,'أكتوبر':10,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12,
'january':1,'february':2,'march':3,'april':4,'may':5,'june':6,'july':7,'august':8,'september':9,'october':10,'november':11,'december':12};
var T={wa:AR?'واتساب':'WhatsApp',gc:AR?'📅 تقويم جوجل':'📅 Google Calendar',ics:AR?'تقويم':'Calendar',cp:AR?'نسخ':'Copy',fb:AR?'فيسبوك':'Facebook',x:AR?'إكس':'X',tg:AR?'تليجرام':'Telegram',ok:AR?'✓ تم النسخ':'✓ Copied'};
var css='.mx{display:flex;gap:5px;flex-wrap:wrap;margin-top:6px;white-space:normal}.mx a{font-size:12px;line-height:1.4;padding:3px 8px;border-radius:12px;background:#25D366;color:#fff!important;text-decoration:none!important;font-weight:700;white-space:nowrap;border:0}.mx a.cal{background:#1B2A41}td .mx{gap:4px}.mx a.cp{background:#E8590C}.mx a.fb{background:#1877F2}.mx a.x{background:#111}.mx a.tg{background:#229ED9}.ms .mcr .mx{gap:3px;flex-wrap:nowrap;overflow-x:auto}.ms .mcr .mx a{font-size:10.5px;padding:2px 6px}td .mx a{font-size:11px;padding:2px 7px;white-space:normal}';
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
function n(s){return (s||'').replace(/[\u0660-\u0669]/g,function(c){return c.charCodeAt(0)-1632}).replace(/\s+/g,' ').trim()}
function parseDate(t){t=n(t);var m=t.match(/(\d{1,2})\s+([^\s\d|]+)\s+(20\d\d)/);if(!m)return null;var mo=MON[m[2]]||MON[m[2].toLowerCase()];if(!mo)return null;return {y:+m[3],m:mo,d:+m[1],txt:m[0]}}
function parseTime(t){t=n(t);var m=t.match(/(\d{1,2}):(\d{2})\s*(م|ص|AM|PM|am|pm)/);if(!m)return null;var h=+m[1],pm=/م|PM|pm/.test(m[3]);if(pm&&h<12)h+=12;if(!pm&&h==12)h=0;return {h:h,mi:+m[2],txt:m[0]}}
function pad(x){return (x<10?'0':'')+x}
function todayCairo(){try{var p=new Intl.DateTimeFormat('en-CA',{timeZone:'Africa/Cairo',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());return p}catch(e){var d=new Date();return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}}
var TODAY=todayCairo();
function ymd(d){return d.y+'-'+pad(d.m)+'-'+pad(d.d)}
function headingFor(el){var cur=el,i=0;while(cur&&i<40){var p=cur.previousElementSibling;while(p){if(/^H[1-4]$/.test(p.tagName)){var d=parseDate(p.textContent);if(d)return {d:d,t:n(p.textContent)}}var h=p.querySelector&&p.querySelector('h2,h3,h4');if(h&&p.tagName!=='TABLE'){var d2=parseDate(h.textContent);if(d2&&p.className.indexOf('tw')<0)return {d:d2,t:n(h.textContent)}}p=p.previousElementSibling;i++}
 var par=cur.parentElement;if(par&&par.className&&/\bday\b/.test(par.className)){var hh=par.querySelector('h3');if(hh){var d3=parseDate(hh.textContent);if(d3)return {d:d3,t:n(hh.textContent)}}}
 cur=par;i++}return null}
function pageUrl(){return location.href.split('#')[0].split('?')[0]}
function wa(text){return 'https://wa.me/?text='+encodeURIComponent(text)}
function link(txt,href,cls,ext,dl){var a=document.createElement('a');a.href=href;a.textContent=txt;if(cls)a.className=cls;if(ext){a.target='_blank';a.rel='noopener'}if(dl)a.setAttribute('download',dl);return a}
function ics(o){var s=o.d,st=o.t;var dt=s.y+pad(s.m)+pad(s.d)+'T'+pad(st.h)+pad(st.mi)+'00';var e=new Date(Date.UTC(s.y,s.m-1,s.d,st.h+2,st.mi));var de=e.getUTCFullYear()+pad(e.getUTCMonth()+1)+pad(e.getUTCDate())+'T'+pad(e.getUTCHours())+pad(e.getUTCMinutes())+'00';
 function esc(x){return (x||'').replace(/\\/g,'\\\\').replace(/;/g,'\\;').replace(/,/g,'\\,').replace(/\n/g,'\\n')}
 var L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Egy Basketball//Matches//AR','CALSCALE:GREGORIAN','BEGIN:VTIMEZONE','TZID:Africa/Cairo','BEGIN:STANDARD','DTSTART:19701029T240000','RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1TH','TZOFFSETFROM:+0300','TZOFFSETTO:+0200','TZNAME:EET','END:STANDARD','BEGIN:DAYLIGHT','DTSTART:19700430T000000','RRULE:FREQ=YEARLY;BYMONTH=4;BYDAY=-1FR','TZOFFSETFROM:+0200','TZOFFSETTO:+0300','TZNAME:EEST','END:DAYLIGHT','END:VTIMEZONE','BEGIN:VEVENT','UID:'+dt+'-'+Math.abs(hash(o.title))+'@egybasketball.com','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z','DTSTART;TZID=Africa/Cairo:'+dt,'DTEND;TZID=Africa/Cairo:'+de,'SUMMARY:'+esc(o.title),'DESCRIPTION:'+esc(o.desc)];
 if(o.loc)L.push('LOCATION:'+esc(o.loc));L.push('URL:'+o.url,'END:VEVENT','END:VCALENDAR');return L.join('\r\n')}
function hash(s){var h=0;for(var i=0;i<s.length;i++){h=((h<<5)-h+s.charCodeAt(i))|0}return h}
function calLinks(o){var s=o.d,st=o.t;var a=s.y+pad(s.m)+pad(s.d)+'T'+pad(st.h)+pad(st.mi)+'00';var e=new Date(Date.UTC(s.y,s.m-1,s.d,st.h+2,st.mi));var b=e.getUTCFullYear()+pad(e.getUTCMonth()+1)+pad(e.getUTCDate())+'T'+pad(e.getUTCHours())+pad(e.getUTCMinutes())+'00';
 var g='https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(o.title)+'&dates='+a+'/'+b+'&ctz=Africa%2FCairo&details='+encodeURIComponent(o.desc+'\n'+o.url)+(o.loc?'&location='+encodeURIComponent(o.loc):'');
 var f=document.createElement('a');f.href='#';f.textContent=T.ics;f.className='cal';f.onclick=function(ev){ev.preventDefault();var blob=new Blob([ics(o)],{type:'text/calendar;charset=utf-8'});var u=URL.createObjectURL(blob);var x=document.createElement('a');x.href=u;x.download='match-'+a.slice(0,8)+'.ics';document.body.appendChild(x);x.click();setTimeout(function(){URL.revokeObjectURL(u);x.remove()},500)};
 return [f]}
function shareLinks(u,t){return [link(T.fb,'https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(u),'fb',true),link(T.x,'https://twitter.com/intent/tweet?url='+encodeURIComponent(u)+'&text='+encodeURIComponent(t),'x',true),link(T.tg,'https://t.me/share/url?url='+encodeURIComponent(u)+'&text='+encodeURIComponent(t),'tg',true)]}
function build(o,box){var div=document.createElement('div');div.className='mx';
 var txt=AR?('مباراة قادمة: '+o.t1+' × '+o.t2+'\n'+(o.cat?o.cat+'\n':'')+'الموعد: '+o.d.txt+' '+o.t.txt+(o.loc?'\nالملعب: '+o.loc:'')+(o.map?'\nالموقع: '+o.map:'')+'\nEgy Basketball\n'+o.url):('Upcoming match: '+o.t1+' vs '+o.t2+'\n'+(o.cat?o.cat+'\n':'')+'When: '+o.d.txt+' '+o.t.txt+(o.loc?'\nVenue: '+o.loc:'')+(o.map?'\nLocation: '+o.map:'')+'\nEgy Basketball\n'+o.url);
 div.appendChild(link(T.wa,wa(txt),'',true));shareLinks(o.url,o.title).forEach(function(x){div.appendChild(x)});calLinks(o).forEach(function(x){div.appendChild(x)});box.appendChild(div)}
function buildWA(o,box){var div=document.createElement('div');div.className='mx';var txt='مباراة قادمة: '+o.t1+' × '+o.t2+'\n'+(o.cat?o.cat+'\n':'')+'الموعد: '+o.d.txt+' (الوقت يُعلن لاحقاً)'+(o.loc?'\nالملعب: '+o.loc:'')+(o.map?'\nالموقع: '+o.map:'')+'\nEgy Basketball\n'+o.url;div.appendChild(link(T.wa,wa(txt),'',true));shareLinks(o.url,o.title).forEach(function(x){div.appendChild(x)});box.appendChild(div)}
function cleanName(x){return n(x).replace(/^📍\s*/,'')}
function unknown(x){return !x||/غير محدد|يُعلن لاحقاً|not set|to be announced|^-+$/i.test(x)}
function catOf(t){var p=t.split('|').map(n);return p.slice(1).join(' | ')}
function run(){
 var url=pageUrl();
 // tables
 document.querySelectorAll('table').forEach(function(tb){
  if(tb.closest('.nav,.ftr2,#coachlist'))return;
  var heads=[];var hr=tb.querySelector('tr');if(hr)hr.querySelectorAll('th').forEach(function(h){heads.push(n(h.textContent))});
  var hd=null,hdInit=false;
  tb.querySelectorAll('tr').forEach(function(tr){
   var tds=tr.querySelectorAll(':scope > td');if(!tds.length||tr.querySelector('.mx'))return;
   var cells=[].slice.call(tds);
   // score row
   var si=-1;cells.forEach(function(c,i){if(si<0&&/^\s*\d+\s*[-\u2013]\s*\d+\s*$/.test(n(c.textContent)))si=i});
   if(si>0&&si<cells.length-1){
     var t1=n(cells[si-1].textContent),t2=n(cells[si+1].textContent);if(!t1||!t2)return;
     var m=n(cells[si].textContent).match(/(\d+)\s*[-\u2013]\s*(\d+)/);var s1=AR?m[2]:m[1],s2=AR?m[1]:m[2];
     if(!hdInit){hd=headingFor(tb);hdInit=true}
     var txt=AR?('نتيجة: '+t1+' '+s1+' - '+s2+' '+t2+(hd?'\n'+hd.t:'')+'\nEgy Basketball\n'+url):('Result: '+t1+' '+s1+' - '+s2+' '+t2+(hd?'\n'+hd.t:'')+'\nEgy Basketball\n'+url);
     var div=document.createElement('div');div.className='mx';div.appendChild(link(T.wa,wa(txt),'',true));cells[si].appendChild(div);return}
   // fixture row: cell with 2 team links and separator
   var tc=null;cells.forEach(function(c){var l=c.querySelectorAll('a.tl');if(!tc&&l.length>=2)tc=c});
   if(!tc)return;var l=tc.querySelectorAll('a.tl');var t1=n(l[0].textContent),t2=n(l[1].textContent);
   if(!hdInit){hd=headingFor(tb);hdInit=true}
   var tm=null;cells.forEach(function(c,i){if(!tm){var pt=parseTime(c.textContent);if(pt&&n(c.textContent).length<14)tm=pt}});
   var loc='',mapu='';heads.forEach(function(h,i){if(/Host club|النادي المضيف|الصالة|Venue/i.test(h)&&cells[i]){var v=cleanName(cells[i].textContent);if(!unknown(v))loc=v;var ml=cells[i].querySelector('a[href*="maps"]');if(ml)mapu=ml.href}});
   if(!hd||!tm)return;
   var o={map:mapu,t1:t1,t2:t2,d:hd.d,t:tm,loc:loc,cat:catOf(hd.t),url:url,title:t1+' × '+t2,desc:(catOf(hd.t)?catOf(hd.t)+' | ':'')+'Egy Basketball'};
   if(ymd(hd.d)<TODAY)return;
   build(o,tc);
  });
 });
 // home cards
 document.querySelectorAll('.mc').forEach(function(mc){
  if(mc.querySelector('.mx')||mc.classList.contains('done'))return;var sm=mc.querySelectorAll('small');var l=mc.querySelectorAll('.tl');if(sm.length<2)return;
  var d=parseDate(sm[0].textContent),tm=parseTime(sm[1].textContent);if(!d||ymd(d)<TODAY||l.length<2)return;
  var s1=sm[1].cloneNode(true);s1.querySelectorAll('.mp,.pst').forEach(function(x){x.remove()});var parts=n(s1.textContent).split('|');var loc=parts.length>1?cleanName(parts.slice(1).join('|')):'';if(unknown(loc))loc='';
  var cat=n(sm[0].textContent).split('|')[0].trim();var ml=document.querySelector('.card h2 a[href*="matches"]');
  var murl=mc.getAttribute('data-mu')?('https://egybasketball.com/p/'+mc.getAttribute('data-mu')+'?s=2'):(ml?ml.href:url);
  var mpl=mc.querySelector('.mp');var o={map:mpl?mpl.href:'',t1:n(l[0].textContent),t2:n(l[1].textContent),d:d,t:tm,loc:loc,cat:cat,url:murl,title:n(l[0].textContent)+' × '+n(l[1].textContent),desc:cat+' | Egy Basketball'};
  if(!tm){buildWA(o,mc)}else build(o,mc)});
}
function copyTxt(t,done){if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(done,function(){fb(t,done)})}else fb(t,done)}
function fb(t,done){var x=document.createElement('textarea');x.value=t;x.style.position='fixed';x.style.opacity='0';document.body.appendChild(x);x.select();try{document.execCommand('copy')}catch(e){}x.remove();done()}
function copyBtns(){document.querySelectorAll('.mc[data-mu]').forEach(function(mc){
  if(mc.querySelector('a.cp'))return;var u='https://egybasketball.com/p/'+mc.getAttribute('data-mu')+'?s=2';
  var box=mc.querySelector('.mx');if(!box){box=document.createElement('div');box.className='mx';mc.appendChild(box)}
  if(mc.classList.contains('done')&&!box.querySelector('a.rwa')){var tl=mc.querySelectorAll('.tl'),sc=mc.querySelector('.sc'),sm0=mc.querySelector('small');if(tl.length>=2){var cat=sm0?n(sm0.textContent).split('|')[0].trim():'';var wo=/انسحاب/.test(mc.textContent);var rt=AR?(sc?('نتيجة: '+n(tl[0].textContent)+' '+n(sc.textContent)+' '+n(tl[1].textContent)+(wo?' (انسحاب)':'')):('انتهت: '+n(tl[0].textContent)+' × '+n(tl[1].textContent))):(sc?('Result: '+n(tl[0].textContent)+' '+n(sc.textContent)+' '+n(tl[1].textContent)):('Finished: '+n(tl[0].textContent)+' vs '+n(tl[1].textContent)));rt+=(cat?'\n'+cat:'')+'\nEgy Basketball\n'+u;var w=link(T.wa,wa(rt),'rwa',true);box.insertBefore(w,box.firstChild);shareLinks(u,n(tl[0].textContent)+' × '+n(tl[1].textContent)).forEach(function(x){box.insertBefore(x,box.children[1]||null)})}}
  var a=link(T.cp,u,'cp',false);a.onclick=function(ev){ev.preventDefault();copyTxt(u,function(){a.textContent=T.ok;setTimeout(function(){a.textContent=T.cp},1800)})};box.appendChild(a)})}
function all(){run();copyBtns()}
window.__mxCopy=copyBtns;
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);else all();
})();
