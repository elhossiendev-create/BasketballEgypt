
(function(){
  if(document.documentElement.dataset.v2) return; document.documentElement.dataset.v2='1';
  var mob=function(){return window.matchMedia('(max-width:760px)').matches;};
  function build(){
    if(document.querySelector('.v2-mh')) return;
    var h=document.createElement('div'); h.className='v2-mh';
    h.innerHTML='<button class="burger" type="button" aria-label="القائمة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>'+
      '<div class="ttl">Egy Basketball<small>'+(/^\/en\//.test(location.pathname)?'Basketball in Egypt':'كرة السلة في مصر')+'</small></div>'+
      '<button class="search" type="button" aria-label="بحث"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg></button>';
    document.body.insertBefore(h, document.body.firstChild);
    var d=document.createElement('div'); d.className='v2-drawer';
    d.innerHTML='<div class="panel"><h3>القائمة</h3>'+
      '<a href="/index.html">الرئيسية</a><a href="/p/news.html">الأخبار</a>'+
      '<a href="/p/tournaments.html">البطولات</a>'+
      '<a href="/p/matches.html">المباريات</a>'+
      '<a href="/p/results.html">النتائج</a><a href="/p/standings.html">الترتيب</a>'+
      '<details class="v2-more"><summary>المزيد</summary>'+
      '<a href="/p/egyptian-basketball-superleague-men-2026-2027.html">دوري السوبر رجال</a>'+
      '<a href="/p/regions.html">المناطق</a><a href="/p/clubs.html">الأندية</a>'+
      '<a href="/p/wbla-2026.html">بطولة إفريقيا للأندية سيدات</a>'+
      '<a href="/p/contact.html">تواصل معنا</a></details>'+
      '<button class="v2-tab v2-close" type="button" style="margin-top:12px">إغلاق</button></div>';
    var s=document.createElement('div'); s.className='v2-search';
    s.innerHTML='<div class="box"><input type="search" placeholder="ابحث عن فريق أو بطولة أو لاعب…">'+
      '<div style="margin-top:10px;text-align:left"><button class="v2-tab v2-close" type="button">إغلاق</button></div></div>';
    document.body.appendChild(d); document.body.appendChild(s);
    h.querySelector('.burger').onclick=function(){d.classList.add('on')};
    h.querySelector('.search').onclick=function(){s.classList.add('on');var i=s.querySelector('input');if(i)i.focus()};
    s.querySelector('input').addEventListener('keydown',function(e){
      if(e.key==='Enter'&&this.value.trim()){location.href='https://www.google.com/search?q=site%3Aegybasketball.com+'+encodeURIComponent(this.value.trim());}
    });
    document.addEventListener('click',function(e){
      if(e.target.classList.contains('v2-drawer')||e.target.classList.contains('v2-search')){e.target.classList.remove('on')}
      if(e.target.classList.contains('v2-close')){e.target.closest('.v2-drawer,.v2-search').classList.remove('on')}
    });
  }
  function tables(){
    document.querySelectorAll('table').forEach(function(tb){
      var p=tb.parentNode; if(p&&p.classList&&p.classList.contains('tw')) return;
      var w=document.createElement('div'); w.className='tw';
      p.insertBefore(w,tb); w.appendChild(tb);
    });
  }
  function reorder(){
    if(!mob()) return;
    var m=document.querySelector('.v2-matches');
    var h=document.querySelector('.v2-mh');
    if(m&&h&&m.dataset.moved!=='1'){document.body.insertBefore(m,h.nextSibling);m.dataset.moved='1';}
  }

  function dedupeHome(){
    var seen={}, hidden=0;
    document.querySelectorAll('#st-home .nw').forEach(function(b){
      if(b.id==='st-home') return;
      var a=b.querySelector('a[href]');
      if(!a) return;
      var raw=a.getAttribute('href')||'';
      if(!/news|fun-|story|article|\/p\/n/.test(raw)) return;   // news cards only
      var h=raw.split('#')[0].replace(/^\.?\//,'').replace(/^p\//,'');
      if(!h) return;
      if(seen[h]){ b.style.display='none'; b.setAttribute('data-dup','1'); hidden++; }
      else seen[h]=1;
    });
    if(hidden) document.documentElement.setAttribute('data-dups', hidden);
  }
  function navDup(){
    var links=Array.prototype.slice.call(document.querySelectorAll('.nav a, .sub a'));
    var byHref={};
    links.forEach(function(a){
      var h=(a.getAttribute('href')||'').replace(/^\.?\//,'').split('#')[0];
      if(!h) return;
      (byHref[h]=byHref[h]||[]).push(a);
    });
    Object.keys(byHref).forEach(function(h){
      var arr=byHref[h];
      if(arr.length<2) return;
      // keep the longest (most descriptive) label, hide the shorter ones
      arr.sort(function(x,y){return (y.textContent.trim().length)-(x.textContent.trim().length);});
      for(var i=1;i<arr.length;i++){ arr[i].style.display='none'; arr[i].setAttribute('data-navdup','1'); }
    });
  }



  function copyLink(){
    document.addEventListener('click',function(e){
      var b=e.target.closest&&e.target.closest('.nsh1 .cp'); if(!b) return;
      var u=b.getAttribute('data-u')||location.href;
      var done=function(){ b.classList.add('done'); var o=b.textContent; b.textContent='تم النسخ ✓'; setTimeout(function(){ b.textContent=o; b.classList.remove('done'); },1800); };
      if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(u).then(done,function(){ fallback(u,done); }); } else { fallback(u,done); }
      function fallback(t,cb){ var ta=document.createElement('textarea'); ta.value=t; document.body.appendChild(ta); ta.select(); try{document.execCommand('copy');}catch(err){} document.body.removeChild(ta); cb(); }
    });
  }

  function arabicDigits(){
    var path=location.pathname;
    if(/^\/en\/|\/en\/|^\/fr\//.test(path)) return;          // English/French pages keep Latin digits
    if(!(document.documentElement.lang||'').match(/^ar/i) && !document.querySelector('[dir="rtl"]')) return;
    var map={'0':'\u0660','1':'\u0661','2':'\u0662','3':'\u0663','4':'\u0664','5':'\u0665','6':'\u0666','7':'\u0667','8':'\u0668','9':'\u0669'};
    var skip={SCRIPT:1,STYLE:1,CODE:1,PRE:1,NOSCRIPT:1,TEXTAREA:1};
    var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
      if(!n.nodeValue||!/[0-9]/.test(n.nodeValue)) return NodeFilter.FILTER_REJECT;
      var p=n.parentNode; if(!p||skip[p.nodeName]) return NodeFilter.FILTER_REJECT;
      if(p.closest&&p.closest('script,style,code,pre,noscript,textarea,.v2-tabs,.num')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }});
    var nodes=[],n; while(n=w.nextNode()) nodes.push(n);
    nodes.forEach(function(t){ t.nodeValue=t.nodeValue.replace(/[0-9]/g,function(d){return map[d];}); });
  }

  document.addEventListener('DOMContentLoaded',function(){build();tables();reorder();dedupeHome();share();navDup();arabicDigits();copyLink();});
})();

(function(){
  if(window.__v2tabs) return; window.__v2tabs=1;
  document.addEventListener('click',function(e){
    var b=e.target.closest('.v2-tabs .v2-tab[data-tab]'); if(!b) return;
    var box=b.closest('.v2-matches')||document;
    var name=b.getAttribute('data-tab');
    box.querySelectorAll('.v2-tabs .v2-tab').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false');x.classList.toggle('on',x===b);});
    box.querySelectorAll('.v2-pane').forEach(function(p){ if(p.getAttribute('data-pane')===name){p.removeAttribute('hidden');} else {p.setAttribute('hidden','');} });
  });
})();
/* v2-tab-switch */

/* ===== Egy Basketball — dark theme rollout (phase 1) ===== */
(function(){
  try{
    var PHASE1=[/^\/$/, /^\/index\.html$/, /^\/p\/(c|t|m)-[^\/]+\.html$/,
                /^\/p\/(matches|results|standings|tournaments|competitions)[^\/]*\.html$/];
    var path=location.pathname;
    if(!PHASE1.some(function(r){return r.test(path);})) return;

    document.documentElement.classList.add('eb-p1');
    if(/^\/p\/m-[^\/]+\.html$/.test(path)) document.documentElement.classList.add('eb-match');
    if(/^\/p\/t-[^\/]+\.html$/.test(path)) document.documentElement.classList.add('eb-team');
    var pref=null; try{pref=localStorage.getItem('eb-theme');}catch(e){}
    var dark=pref!=='light';
    var root=document.documentElement;

    function paint(){
      root.classList.toggle('theme-2027', dark);
      var b=document.querySelector('.theme-toggle');
      if(b){
        b.setAttribute('aria-pressed', dark?'true':'false');
        b.setAttribute('aria-label', dark?'التبديل إلى الوضع الفاتح':'التبديل إلى الوضع الداكن');
        b.innerHTML=(dark
          ?'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><path d="M12 3v2.2M12 18.8V21M3 12h2.2M18.8 12H21M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M18.4 5.6l-1.6 1.6M7.2 16.8l-1.6 1.6"/></svg>'
          :'<svg viewBox="0 0 24 24"><path d="M20 14.5A8.2 8.2 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>')
          +'<span>'+(dark?'فاتح':'داكن')+'</span>';
      }
    }
    function build(){
      if(document.querySelector('.theme-slot')) return;
      var host=document.querySelector('.v2-mh')||document.querySelector('.hdr nav')||document.querySelector('.hdr')||document.querySelector('body>header header')||document.querySelector('body>header');
      var slot=document.createElement('div'); slot.className='theme-slot';
      var btn=document.createElement('button'); btn.type='button'; btn.className='theme-toggle';
      btn.addEventListener('click',function(){ dark=!dark; try{localStorage.setItem('eb-theme',dark?'dark':'light');}catch(e){} paint(); });
      slot.appendChild(btn);
      if(host){ host.appendChild(slot); } else { document.body.appendChild(slot); }
  
    function enhanceTeam(){
      var h1=document.querySelector('.post-body h1, main h1'); if(!h1) return;
      if(document.querySelector('.v2t-hero')) return;
      var parts=(h1.textContent||'').split('|');
      var name=(parts[0]||'').trim(), comp=(parts[1]||'').trim();
      if(!name) return;
      var row=null, idx={};
      var tables=document.querySelectorAll('.post-body table, main table');
      for(var i=0;i<tables.length && !row;i++){
        var head=tables[i].querySelector('tr');
        var hs=head?head.querySelectorAll('th,td'):[];
        var map={}; for(var k=0;k<hs.length;k++){ map[(hs[k].textContent||'').trim()]=k; }
        var rows=tables[i].querySelectorAll('tr');
        for(var j=0;j<rows.length && !row;j++){
          var tds=rows[j].querySelectorAll('td'); if(tds.length<5) continue;
          var t=(tds[1]||tds[0]).textContent.trim();
          if(t===name || t.indexOf(name)===0){ row=tds; idx=map; }
        }
      }
      function val(label){ var k=idx[label]; if(k===undefined) return null; var v=row&&row[k]?row[k].textContent.trim():null; return (v&&v!=='-')?v:null; }
      var tiles=[];
      function tile(l,v,cls){ if(v===null||v===undefined||v==='') return; tiles.push('<div class="v2t-tile'+(cls?' '+cls:'')+'"><b>'+v+'</b><span>'+l+'</span></div>'); }
      if(row){
        var rank=(row[0]&&row[0].textContent.trim())||null;
        tile('الترتيب', rank, 'rank');
        tile('لعب', val('لعب')); tile('فوز', val('فوز'),'win'); tile('خسارة', val('خسارة'),'loss');
        tile('النقاط', val('النقاط'),'pts'); tile('له', val('له')); tile('عليه', val('عليه')); tile('الفارق', val('الفارق')||val('الفارق'));
      }
      if(!tiles.length) return;
      var hero=document.createElement('div'); hero.className='v2t-hero';
      hero.innerHTML='<div class="v2t-top"><span class="v2t-mono">'+name.slice(0,1)+'</span><div><h2 class="v2t-name">'+name+'</h2>'+(comp?'<div class="v2t-comp">'+comp+'</div>':'')+'</div></div><div class="v2t-tiles">'+tiles.join('')+'</div>';
      h1.parentNode.insertBefore(hero, h1);
      h1.classList.add('v2t-sr');
    }
    if(document.documentElement.classList.contains('eb-team')){
      if(document.readyState==='loading'){ document.addEventListener('DOMContentLoaded',enhanceTeam); } else { enhanceTeam(); }
    }

    function moveSidebarLinks(){
      var hero=document.querySelector('.v2h-cta'); if(!hero) return;
      var aside=document.querySelector('aside.sidebar-container')||document.querySelector('.sidebar-container'); if(!aside) return;
      var links=aside.querySelectorAll('a[href]');
      if(!links.length) return;
      for(var i=0;i<links.length;i++){
        var c=links[i].cloneNode(true); c.className='v2h-btn v2h-ghost v2h-side-link';
        hero.appendChild(c);
      }
      document.documentElement.classList.add('eb-noside');
    }
    if(location.pathname==='/'||location.pathname==='/index.html'){
      if(document.readyState==='loading'){ document.addEventListener('DOMContentLoaded',moveSidebarLinks); } else { moveSidebarLinks(); }
    }

    function relocateSlot(){
      var slot=document.querySelector('.theme-slot'); if(!slot) return;
      var mh=document.querySelector('.v2-mh');
      if(mh && slot.parentElement!==mh){ mh.appendChild(slot); }
    }
    var tries=0, iv=setInterval(function(){ relocateSlot(); if(++tries>20) clearInterval(iv); },400);
    paint();
    }
    paint();
    if(document.readyState==='loading'){ document.addEventListener('DOMContentLoaded',build); } else { build(); }
  }catch(e){}
})();
