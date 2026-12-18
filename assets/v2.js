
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
      '<a href="/p/egyptian-basketball-superleague-men-2026-2027.html">دوري السوبر رجال</a>'+
      '<a href="/p/matches.html">المباريات</a><a href="/p/standings.html">الترتيب</a>'+
      '<a href="/p/regions.html">المناطق</a><a href="/p/tournaments.html">البطولات</a>'+
      '<a href="/p/clubs.html">الأندية</a><a href="/p/wbla-2026.html">بطولة إفريقيا للأندية سيدات</a>'+
      '<a href="/p/contact.html">تواصل معنا</a>'+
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
  function share(){
    document.querySelectorAll('.nsh').forEach(function(bar){
      var wa=bar.querySelector('a[href*="wa.me"],a[href*="whatsapp"]');
      var cp=bar.querySelector('button.cp');
      Array.prototype.forEach.call(bar.children,function(el){
        if(el===wa||el===cp) return;
        el.style.display='none';
      });
      if(wa) wa.textContent='\uD83D\uDCF2 \u0645\u0634\u0627\u0631\u0643\u0629';
    });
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



  var st=document.createElement('style'); st.textContent=".sym{font-family:'DejaVu Sans','Segoe UI Symbol','Noto Sans Symbols 2','Noto Sans Symbols','Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif !important;font-weight:400 !important}"; document.head.appendChild(st);
  function isSym(cp){
    return cp===0x00d7||cp===0x2713||cp===0x2714||cp===0x2022||cp===0x2013||cp===0x2014||
           cp===0xfe0f||cp===0x2315||cp===0x2630||cp===0x2192||
           (cp>=0x2190&&cp<=0x21ff)||(cp>=0x1f300&&cp<=0x1faff)||(cp>=0x2600&&cp<=0x27bf);
  }
  function symbols(){
    var skip={SCRIPT:1,STYLE:1,CODE:1,PRE:1,NOSCRIPT:1,TEXTAREA:1};
    var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
      if(!n.nodeValue) return NodeFilter.FILTER_REJECT;
      var ok=false; for(var ch of n.nodeValue){ if(isSym(ch.codePointAt(0))){ok=true;break;} }
      if(!ok) return NodeFilter.FILTER_REJECT;
      var p=n.parentNode;
      if(!p||skip[p.nodeName]) return NodeFilter.FILTER_REJECT;
      if(p.closest&&p.closest('script,style,code,pre,noscript,textarea,.sym')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }});
    var nodes=[],n; while(n=w.nextNode()) nodes.push(n);
    nodes.forEach(function(t){
      var frag=document.createDocumentFragment(), buf='', flush=function(){
        if(buf){ var sp=document.createElement('span'); sp.className='sym'; sp.textContent=buf; frag.appendChild(sp); buf=''; }
      };
      for(var ch of t.nodeValue){
        var cp=ch.codePointAt(0);
        if(cp===0x00d7){
          flush();
          var inHead=t.parentNode&&t.parentNode.closest&&t.parentNode.closest('h1,h2,h3,.post-title');
          frag.appendChild(document.createTextNode(inHead?' \u0636\u062f ':'\u2013'));   // × in a heading -> «ضد», elsewhere -> en dash
          continue;
        }
        if((cp>=0x1f000&&cp<=0x1faff)||(cp>=0x2600&&cp<=0x27bf&&cp!==0x2713&&cp!==0x2714)){ flush(); continue; } // drop decorative emoji
        if(isSym(cp)){ flush(); buf=ch; }
        else { if(buf){ flush(); } frag.appendChild(document.createTextNode(ch)); }
      }
      flush();
      t.parentNode.replaceChild(frag,t);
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

  document.addEventListener('DOMContentLoaded',function(){build();tables();reorder();dedupeHome();share();navDup();symbols();arabicDigits();});
})();
