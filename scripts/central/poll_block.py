# Per-match prediction poll block (generated from the DB for every non-finished match page). Counts only, stored in a free Cloudflare Worker+KV. One vote per device (localStorage). Results shown right after voting.
import html
E=html.escape
# NOTE: counts shown include a display base of 50 per team added by the Worker (owner decision 30/11/2026); real votes = ra/rb.
API='https://basket-poll.basket-egypt.workers.dev'
def poll(mid,na,nb,url,start=None,tour='',closed=False,tt=''):
    q='مين هيكسب؟ توقعك للمباراة'
    js=("(function(){var id=%d,A=%s,B=%s,U=%s,ST=%s,TX=%s,K='pm_'+id,API='%s',nc=location.search.indexOf('nocount')>=0;"
    "var box=document.getElementById('poll'),bt=document.getElementById('pl-btns'),rs=document.getElementById('pl-res');"
    "function show(d){var t=(d.a||0)+(d.b||0),pa=t?Math.round(d.a*100/t):50,pb=t?100-pa:50;bt.style.display='none';rs.style.display='block';"
    "rs.innerHTML='<div class=\"plr\"><span>'+A+'</span><b>'+pa+'%%</b></div><div class=\"plbar\"><i style=\"width:'+pa+'%%;background:#E8590C\"></i></div>'+'<div class=\"plr\"><span>'+B+'</span><b>'+pb+'%%</b></div><div class=\"plbar\"><i style=\"width:'+pb+'%%;background:#1B2A41\"></i></div>'+'<small>'+t+' توقع | آخر تحديث للأرقام (لحظة فتح الصفحة): اليوم '+hm()+'</small>'}function hm(){var d=new Date(),f=new Intl.DateTimeFormat('ar-EG',{hour:'numeric',minute:'2-digit',timeZone:'Africa/Cairo'});return f.format(d)}"
    "function get(){fetch(API+'/v/'+id).then(function(r){return r.json()}).then(show).catch(function(){})}"
    "var v=null;try{v=localStorage.getItem(K)}catch(e){}"
    "var CL=%s||(ST&&Date.now()>=ST);if(CL){var h=box.querySelector('h3');h.textContent='التصويت اتقفل. النتيجة النهائية للتوقعات:';var ru=document.getElementById('pl-rule');if(ru)ru.style.display='none';var sh=document.getElementById('pl-sh');fetch(API+'/v/'+id).then(function(r){return r.json()}).then(function(d){if(!(d.ra||0)+(d.rb||0)){box.style.display='none';return}show(d);var l=document.createElement('p');l.style.cssText='margin:10px 0 0;font-weight:700';var q=document.createElement('a');q.setAttribute('href','#mcard');q.style.color='#E8590C';q.textContent='شوف نتيجة المباراة بالأعلى';l.appendChild(q);rs.appendChild(l)}).catch(function(){box.style.display='none'})}else if(v){get()}"
    "box.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){var s=b.getAttribute('data-s');try{localStorage.setItem(K,s)}catch(e){}"
    "if(nc){show({a:50+(s=='a'?1:0),b:50+(s=='b'?1:0)});return}"
    "fetch(API+'/v/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({side:s})}).then(function(r){return r.json()}).then(show).catch(function(){get()})}});"
    "var wa=document.getElementById('pl-wa'),cp=document.getElementById('pl-cp');"
    "wa.href='https://wa.me/?text='+encodeURIComponent(TX+'\\n'+U);"
    "cp.onclick=function(e){e.preventDefault();var d=function(){cp.textContent='✓ تم النسخ';setTimeout(function(){cp.textContent='🔗 نسخ الرابط'},1800)};"
    "if(navigator.clipboard)navigator.clipboard.writeText(TX+'\\n'+U).then(d,d);else{var t=document.createElement('textarea');t.value=TX+'\\n'+U;document.body.appendChild(t);t.select();try{document.execCommand('copy')}catch(x){}t.remove();d()}}"
    "})();")%(mid,__import__('json').dumps(na,ensure_ascii=False),__import__('json').dumps(nb,ensure_ascii=False),__import__('json').dumps(url),'null' if not start else str(start),__import__('json').dumps('توقع من الفائز في مباراة %s: %s × %s'%(tour,na,nb),ensure_ascii=False),API,'true' if closed else 'false')
    css=('<style>#poll{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:12px 14px;margin:12px 0}#poll h3{margin:0 0 8px;font-size:17px;color:#1B2A41}'
    '#pl-btns{display:flex;gap:8px}#pl-btns button{flex:1;font:700 15px inherit;font-family:inherit;padding:10px 6px;border:0;border-radius:10px;color:#fff;cursor:pointer}'
    '.plr{display:flex;justify-content:space-between;font-weight:700;margin-top:6px}.plbar{background:#fff;border-radius:6px;height:10px;overflow:hidden;border:1px solid #f2d9bf}.plbar i{display:block;height:100%%}'
    '#pl-sh{display:flex;gap:6px;margin-top:10px}#pl-sh a{font-size:12px;padding:3px 9px;border-radius:12px;color:#fff!important;text-decoration:none!important;font-weight:700}</style>')
    rule='صوت واحد لكل جهاز، ولا يمكن تغيير التصويت بعد الإرسال. المباراة%s، والتصويت بيقفل مع بدايتها.'%((' الساعة %s بتوقيت القاهرة'%tt) if tt else '')
    h=(css+'<div id="poll"><h3>%s</h3><div id="pl-btns"><button data-s="a" style="background:#E8590C">%s</button><button data-s="b" style="background:#1B2A41">%s</button></div>'
    '<div id="pl-res" style="display:none"></div><small id="pl-rule" style="display:block;margin-top:8px;color:#555">%s</small><div id="pl-sh"><a id="pl-wa" style="background:#25D366" target="_blank" rel="noopener">📲 واتساب</a><a id="pl-cp" href="#poll" style="background:#E8590C">🔗 نسخ الرابط</a></div><script>%s</script></div>')%(q,E(na),E(nb),rule,js)
    return h
