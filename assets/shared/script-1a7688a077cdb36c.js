
(function(){var el=document.getElementById('vc');if(!el)return;var K='https://abacus.jasoncameron.dev/',NS='basketegypt-hub',KEY='visits';
try{if(/[?&]nocount/.test(location.search))localStorage.setItem('bb_nc','1')}catch(e){}
var skip=false;try{skip=localStorage.getItem('bb_nc')==='1'}catch(e){}
if(navigator.webdriver||/HeadlessChrome|bot|crawl|spider|preview/i.test(navigator.userAgent))skip=true;
var day=new Date().toISOString().slice(0,10),seen=false;try{seen=localStorage.getItem('bb_seen')===day}catch(e){}
var act=(skip||seen)?'get':'hit';
fetch(K+act+'/'+NS+'/'+KEY).then(function(r){return r.json()}).then(function(d){if(d&&typeof d.value==='number'){el.innerHTML='👀 عدد زيارات الموقع: <b>'+d.value.toLocaleString('ar-EG')+'</b>';el.style.display='block';if(act==='hit'){try{localStorage.setItem('bb_seen',day)}catch(e){}}}}).catch(function(){})})();
