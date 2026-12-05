/* Site-wide like button. One counter per page in KV (plike:<key>); the browser remembers its own like. */
(function () {
  if (window.__gbLike) return; window.__gbLike = 1;
  var API = 'https://basket-egypt.pages.dev/api/like';
  var en = document.documentElement.lang === 'en';
  var T = en ? { like: 'Like this page', liked: 'You liked this page' } : { like: 'أعجبك الصفحة؟', liked: 'أعجبتك' };
  var path = location.pathname.replace(/^\/+/, '') || 'index.html';
  if (/^(en\/p\/en-gb-player|p\/gb-player)\.html$/.test(path)) return; // the profile page has its own button
  var key = path;

  function mount() {
    if (document.getElementById('gplikeb')) return;
    var host = document.querySelector('.post-body') || document.querySelector('article') || document.querySelector('main');
    if (!host) return;
    var st = document.createElement('style');
    st.textContent = '.gb-like{display:flex;align-items:center;gap:8px;margin:18px 0 6px}' +
      '.gb-like button{display:inline-flex;align-items:center;gap:7px;border:2px solid #E8590C;background:#fff;color:#E8590C;' +
      'border-radius:999px;padding:8px 16px;font-weight:800;font-size:15px;cursor:pointer;font-family:inherit}' +
      '.gb-like button.on{background:#E8590C;color:#fff}.gb-like button[disabled]{opacity:.6}' +
      '.gb-like .h{font-size:17px;line-height:1}';
    document.head.appendChild(st);
    var box = document.createElement('div');
    box.className = 'gb-like';
    box.innerHTML = '<button type="button" aria-pressed="false" aria-label="' + T.like + '"><span class="h">\u2665</span> <span class="n">0</span></button>';
    host.appendChild(box);
    var b = box.querySelector('button'), n = box.querySelector('.n');
    var liked = false; try { liked = localStorage.getItem('gblike:' + key) === '1'; } catch (e) {}
    if (liked) { b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); b.title = T.liked; }
    fetch(API + '?k=' + encodeURIComponent(key)).then(function (r) { return r.json(); })
      .then(function (o) { if (o && o.ok) n.textContent = o.likes; }).catch(function () {});
    b.addEventListener('click', function () {
      if (b.disabled) return; b.disabled = true;
      var on = !b.classList.contains('on');
      fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: key, on: on }) })
        .then(function (r) { return r.json(); }).then(function (o) {
          if (o && o.ok) {
            b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false');
            b.title = on ? T.liked : T.like; n.textContent = o.likes;
            try { if (on) localStorage.setItem('gblike:' + key, '1'); else localStorage.removeItem('gblike:' + key); } catch (e) {}
          }
          b.disabled = false;
        }).catch(function () { b.disabled = false; });
    });
  }
  if (document.readyState !== 'loading') mount(); else document.addEventListener('DOMContentLoaded', mount);
})();
