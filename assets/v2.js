
(function(){
  if(document.documentElement.dataset.v2) return; document.documentElement.dataset.v2='1';
  var mob=function(){return window.matchMedia('(max-width:760px)').matches;};
  function build(){
    if(document.querySelector('.v2-mh')) return;
    var h=document.createElement('div'); h.className='v2-mh';
    h.innerHTML='<button class="burger" type="button" aria-label="القائمة">\u2630</button>'+
      '<div class="ttl">Egy Basketball<small>كرة السلة في مصر</small></div>'+
      '<button class="search" type="button" aria-label="بحث">\u2315</button>';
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
  document.addEventListener('DOMContentLoaded',function(){build();tables();reorder();});
})();
