/* ═════════ DOSH NEWS: the top 3 financial stories in Latest News (legal page and blog pages) ═════════
   Each story opens on the publisher's own website in a new tab.
   Developer: set NEWS_URL to the news server's address (server/news-worker.js in this repo, e.g. a Cloudflare Worker).
   The news service's API key lives on that server as a secret, never in this file or any page.
   Until NEWS_URL is set, three sample stories show, labelled as samples, with no links. */
(function () {
  'use strict';
  var NEWS_URL = '';
  var SAMPLES = [
 {
  "id": "sample-1",
  "category": "Markets",
  "ago": 1,
  "image": "assets/news/sample-1.jpg",
  "headline": "Global shares edge higher as investors weigh the rate outlook",
  "summary": "Share markets in Asia, Europe and the US moved a little higher over the day as investors looked ahead to the next round of central bank decisions.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 },
 {
  "id": "sample-2",
  "category": "Commodities",
  "ago": 2,
  "image": "assets/news/sample-2.jpg",
  "headline": "Oil prices steady after a volatile week",
  "summary": "Oil prices settled after several days of sharp moves, as traders balanced supply news against signs of slower demand.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 },
 {
  "id": "sample-3",
  "category": "Currencies",
  "ago": 3,
  "image": "assets/news/sample-3.jpg",
  "headline": "Australian dollar holds firm against the US dollar",
  "summary": "The Australian dollar kept most of its recent gains, helped by steady commodity prices and a calmer mood on global markets.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 }
];
  var CACHE = 'dosh-news', FRESH = 15 * 60 * 1000;
  var PH = function (i) { return 'assets/news/sample-' + ((i % 3) + 1) + '.jpg'; };   /* picture when a story has none */

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function okUrl(u) { return typeof u === 'string' && /^https:\/\/[^\s"'<>]+$/i.test(u) ? u : ''; }
  function clean(list, sample) {
    return (Array.isArray(list) ? list : []).filter(function (n) { return n && n.headline && (sample || okUrl(n.url)); }).slice(0, 3).map(function (n, i) {
      return { headline: String(n.headline).slice(0, 220), source: String(n.source || (sample ? 'Sample news' : 'News')).slice(0, 60),
        category: String(n.category || 'Markets').slice(0, 30), url: sample ? '' : okUrl(n.url),
        image: sample ? n.image : (okUrl(n.image) || PH(i)), ph: PH(i), time: +n.time || (Date.now() - (n.ago || 1) * 3600000), sample: !!sample };
    });
  }
  function ago(t) { var m = Math.max(1, Math.round((Date.now() - t) / 60000));
    if (m < 60) return m + (m === 1 ? ' minute ago' : ' minutes ago'); var h = Math.round(m / 60);
    if (h < 24) return h + (h === 1 ? ' hour ago' : ' hours ago'); var d = Math.round(h / 24); return d + (d === 1 ? ' day ago' : ' days ago'); }

  /* stories: from the news server (kept for 15 minutes in this visit), or the samples */
  function load(cb) {
    if (!NEWS_URL) { cb(clean(SAMPLES, true)); return; }
    var c = null; try { c = JSON.parse(sessionStorage.getItem(CACHE) || 'null'); } catch (e) {}
    if (c && c.items && c.items.length && Date.now() - c.t < FRESH) { cb(clean(c.items)); return; }
    fetch(NEWS_URL, { credentials: 'omit' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      var items = clean(d && d.items); if (!items.length) throw 0;
      try { sessionStorage.setItem(CACHE, JSON.stringify({ t: Date.now(), items: d.items.slice(0, 3) })); } catch (e) {}
      cb(items);
    }).catch(function () { cb(clean(SAMPLES, true)); });
  }

  function render(items) {
    [].forEach.call(document.querySelectorAll('ol.lg-news[data-news]'), function (ol) {
      ol.innerHTML = items.map(function (n) {
        var open = n.url ? '<a href="' + esc(n.url) + '" target="_blank" rel="noopener nofollow" title="Opens on ' + esc(n.source) + ' in a new tab">' : '<a>';
        return '<li>' + open + '<span class="lg-nthumb"><img src="' + esc(n.image) + '" alt="" loading="lazy" data-ph="' + esc(n.ph) + '" referrerpolicy="no-referrer"></span>' +
          '<div><em>' + (n.sample ? 'Sample · ' : '') + esc(n.category) + '</em><strong>' + esc(n.headline) + '</strong><time>' + esc(n.source) + (n.sample ? '' : ' · ' + ago(n.time)) + '</time></div></a></li>';
      }).join('');
    });
  }

  /* pictures that fail to load fall back to a Dosh picture */
  document.addEventListener('error', function (e) { var t = e.target; if (t && t.tagName === 'IMG' && t.dataset.ph && t.getAttribute('src') !== t.dataset.ph) t.src = t.dataset.ph; }, true);
  if (document.querySelector('ol.lg-news[data-news]')) load(render);
})();
