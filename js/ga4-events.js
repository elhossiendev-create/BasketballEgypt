/* GA4 events for Egy Basketball (owner via Main, 14 Dec 2026).
   Event names: match_page_view, team_page_view, standings_view, outbound_click, card_download, lang_switch.
   One delegated listener, no page-by-page wiring; every page loads this file. */
(function () {
  'use strict';
  function send(name, params) {
    try { if (typeof window.gtag === 'function') { window.gtag('event', name, params || {}); } } catch (e) {}
  }
  var path = location.pathname || '/';
  var file = path.split('/').pop() || 'index.html';
  var lang = (document.documentElement.getAttribute('lang') || 'ar').slice(0, 2).toLowerCase();

  if (/^m-\d+\.html$/.test(file)) {
    send('match_page_view', { page_lang: lang, page_path: path });
  } else if (/^t-[a-z0-9-]+\.html$/i.test(file)) {
    send('team_page_view', { page_lang: lang, page_path: path });
  } else if (/^(g-\d+|st-\d+|standings)\.html$/.test(file)) {
    send('standings_view', { page_lang: lang, page_path: path });
  }

  function isMedia(p) { return /\/media\/[^\/]+\.(png|jpe?g|webp|gif)$/i.test(p || ''); }
  function langOf(p) {
    if (/\/en\//.test(p)) return 'en';
    if (/\/fr\//.test(p)) return 'fr';
    if (/\/pt\//.test(p)) return 'pt';
    return 'ar';
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a') : null;
    if (!a) { return; }
    var raw = a.getAttribute('href') || '';
    if (!raw || raw.charAt(0) === '#') { return; }
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return; }

    var isLangLink = (a.classList && a.classList.contains('lgx')) || a.getAttribute('hreflang');
    if (isLangLink) {
      var to = langOf(u.pathname);
      if (to !== lang) { send('lang_switch', { from_lang: lang, to_lang: to, page_path: path }); return; }
    }
    if (a.hasAttribute('download') || isMedia(raw) || isMedia(u.pathname)) {
      send('card_download', { file_name: (u.pathname.split('/').pop() || ''), link_url: u.href, page_path: path });
      return;
    }
    if (/^https?:$/.test(u.protocol) && u.hostname && u.hostname !== location.hostname) {
      send('outbound_click', { link_domain: u.hostname, link_url: u.href, page_path: path, page_lang: lang });
    }
  }, true);
})();
