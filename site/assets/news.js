/* ═════════ DOSH NEWS: the top 3 financial stories in Latest News (legal page and blog pages) ═════════
   Each story opens on the publisher's own website in a new tab.
   Developer: set NEWS_URL to the news server's address (server/news-worker.js in this repo, e.g. a Cloudflare Worker).
   The news service's API key lives on that server as a secret, never in this file or any page.
   Until NEWS_URL is set, the three articles below show (chosen by hand, with their real links and dates). */
(function () {
  'use strict';
  var NEWS_URL = '';
  var PICKED = [
 {
  "id": "edge-830451",
  "category": "Global Markets",
  "source": "The Edge Malaysia",
  "date": "2026-12-21",
  "image": "assets/news/sample-1.jpg",
  "headline": "Global stocks post gains as investors weigh AI, inflation risks",
  "url": "https://theedgemalaysia.com/node/830451"
 },
 {
  "id": "bnn-world-shares",
  "category": "Markets",
  "source": "BNN Bloomberg",
  "date": "2026-12-21",
  "image": "assets/news/sample-2.jpg",
  "headline": "World shares advance after U.S. stocks rallied to their best 3-day stretch since April 2025",
  "url": "https://www.bnnbloomberg.ca/markets/2026/12/21/world-shares-advance-after-us-stocks-rallied-to-their-best-3-day-stretch-since-april-2025/"
 },
 {
  "id": "aap-aussie-shares",
  "category": "Australian Shares",
  "source": "AAP · CommBank Newsroom",
  "date": "2026-12-18",
  "image": "assets/news/sample-3.jpg",
  "headline": "Aussie shares rebound but end lower for the week",
  "url": "https://www.commbank.com.au/articles/newsroom/2026/12/aussie-shares-rebound-end-lower-for-week.html"
 }
];
  var CACHE = 'dosh-news', FRESH = 15 * 60 * 1000;
  var PH = function (i) { return 'assets/news/sample-' + ((i % 3) + 1) + '.jpg'; };   /* picture when a story has none */

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function okUrl(u) { return typeof u === 'string' && /^https:\/\/[^\s"'<>]+$/i.test(u) ? u : ''; }
  function clean(list, picked) {   /* picked: the hand-chosen articles (our own pictures, dates instead of "x hours ago") */
    return (Array.isArray(list) ? list : []).filter(function (n) { return n && n.headline && okUrl(n.url); }).slice(0, 3).map(function (n, i) {
      return { headline: String(n.headline).slice(0, 220), source: String(n.source || 'News').slice(0, 60),
        category: String(n.category || 'Markets').slice(0, 30), url: okUrl(n.url),
        image: picked ? n.image : (okUrl(n.image) || PH(i)), ph: PH(i), time: picked ? Date.parse(n.date + 'T12:00:00') : +n.time || Date.now(), picked: !!picked };
    });
  }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function day(t) { var d = new Date(t); return d.getDate() + ' ' + MON[d.getMonth()] + ' ' + d.getFullYear(); }
  function ago(t) { var m = Math.max(1, Math.round((Date.now() - t) / 60000));
    if (m < 60) return m + (m === 1 ? ' minute ago' : ' minutes ago'); var h = Math.round(m / 60);
    if (h < 24) return h + (h === 1 ? ' hour ago' : ' hours ago'); var d = Math.round(h / 24); return d + (d === 1 ? ' day ago' : ' days ago'); }

  /* stories: from the news server (kept for 15 minutes in this visit), or the hand-picked articles */
  function load(cb) {
    if (!NEWS_URL) { cb(clean(PICKED, true)); return; }
    var c = null; try { c = JSON.parse(sessionStorage.getItem(CACHE) || 'null'); } catch (e) {}
    if (c && c.items && c.items.length && Date.now() - c.t < FRESH) { cb(clean(c.items)); return; }
    fetch(NEWS_URL, { credentials: 'omit' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      var items = clean(d && d.items); if (!items.length) throw 0;
      try { sessionStorage.setItem(CACHE, JSON.stringify({ t: Date.now(), items: d.items.slice(0, 3) })); } catch (e) {}
      cb(items);
    }).catch(function () { cb(clean(PICKED, true)); });
  }

  function render(items) {
    [].forEach.call(document.querySelectorAll('ol.lg-news[data-news]'), function (ol) {
      ol.innerHTML = items.map(function (n) {
        var open = '<a href="' + esc(n.url) + '" target="_blank" rel="noopener nofollow" title="Opens on ' + esc(n.source) + ' in a new tab">';
        return '<li>' + open + '<span class="lg-nthumb"><img src="' + esc(n.image) + '" alt="" loading="lazy" data-ph="' + esc(n.ph) + '" referrerpolicy="no-referrer"></span>' +
          '<div><em>' + esc(n.category) + '</em><strong>' + esc(n.headline) + '</strong><time>' + esc(n.source) + ' · ' + (n.picked ? day(n.time) : ago(n.time)) + '</time></div></a></li>';
      }).join('');
    });
  }

  /* pictures that fail to load fall back to a Dosh picture */
  document.addEventListener('error', function (e) { var t = e.target; if (t && t.tagName === 'IMG' && t.dataset.ph && t.getAttribute('src') !== t.dataset.ph) t.src = t.dataset.ph; }, true);
  if (document.querySelector('ol.lg-news[data-news]')) load(render);
})();
