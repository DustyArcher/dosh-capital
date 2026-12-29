/* ═════════ DOSH NEWS: top financial stories for Latest News and the News page ═════════
   Developer: set NEWS_URL to the news server's address (server/news-worker.js in this repo, e.g. a Cloudflare Worker).
   The news service's API key lives on that server as a secret, never in this file or any page.
   Until NEWS_URL is set, the sample stories below are shown, labelled as samples. */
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
 },
 {
  "id": "sample-4",
  "category": "Stocks",
  "ago": 4,
  "image": "assets/news/sample-4.jpg",
  "headline": "Tech stocks lead gains as earnings season gets under way",
  "summary": "Technology shares led the market higher as the first company results of the season came in, with investors watching closely for comments on the year ahead.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 },
 {
  "id": "sample-5",
  "category": "Commodities",
  "ago": 5,
  "image": "assets/news/sample-5.jpg",
  "headline": "Gold stays near recent highs as investors look for safety",
  "summary": "Gold held close to its recent highs as some investors moved money into assets they see as safer while the economic outlook remains uncertain.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 },
 {
  "id": "sample-6",
  "category": "Economy",
  "ago": 6,
  "image": "assets/news/sample-6.jpg",
  "headline": "Central banks signal a careful approach for the year ahead",
  "summary": "Several central banks said they would move carefully in the months ahead, watching inflation and jobs data before making any big changes.\n\nThis is a sample story for the preview. Live headlines from our news service will appear here once the news feed is connected."
 }
];
  var CACHE = 'dosh-news', PICK = 'dosh-news-pick', FRESH = 15 * 60 * 1000;
  var PH = function (i) { return 'assets/news/sample-' + ((i % 6) + 1) + '.jpg'; };   /* picture when a story has none */

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function okUrl(u) { return typeof u === 'string' && /^https?:\/\/[^\s"'<>]+$/i.test(u) ? u : ''; }
  function clean(list, sample) {
    return (Array.isArray(list) ? list : []).filter(function (n) { return n && n.headline; }).slice(0, 6).map(function (n, i) {
      var id = String(n.id || i).replace(/[^a-z0-9-]/gi, '').slice(0, 40) || String(i);
      return { id: id, headline: String(n.headline).slice(0, 220), summary: String(n.summary || '').slice(0, 2400),
        source: String(n.source || (sample ? 'Sample news' : 'News')).slice(0, 60), category: String(n.category || 'Markets').slice(0, 30),
        url: sample ? '' : okUrl(n.url), image: sample ? n.image : (okUrl(n.image) || PH(i)), ph: PH(i),
        time: +n.time || (Date.now() - (n.ago || 1) * 3600000), sample: !!sample };
    });
  }
  function samples() { return clean(SAMPLES, true); }
  function ago(t) { var m = Math.max(1, Math.round((Date.now() - t) / 60000));
    if (m < 60) return m + (m === 1 ? ' minute ago' : ' minutes ago'); var h = Math.round(m / 60);
    if (h < 24) return h + (h === 1 ? ' hour ago' : ' hours ago'); var d = Math.round(h / 24); return d + (d === 1 ? ' day ago' : ' days ago'); }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var MONL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function longDate(t) { var d = new Date(t); return MONL[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear(); }
  function link(n) { return 'news.html?id=' + encodeURIComponent(n.id); }
  function img(n, cls) { return '<img' + (cls ? ' class="' + cls + '"' : '') + ' src="' + esc(n.image) + '" alt="" loading="lazy" data-ph="' + esc(n.ph) + '" referrerpolicy="no-referrer">'; }

  /* stories: from the news server (kept for 15 minutes in this visit), or the samples */
  function load(cb) {
    if (!NEWS_URL) { cb(samples(), false); return; }
    var c = null; try { c = JSON.parse(sessionStorage.getItem(CACHE) || 'null'); } catch (e) {}
    if (c && c.items && c.items.length && Date.now() - c.t < FRESH) { cb(clean(c.items), true); return; }
    fetch(NEWS_URL, { credentials: 'omit' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      var items = clean(d && d.items); if (!items.length) throw 0;
      try { sessionStorage.setItem(CACHE, JSON.stringify({ t: Date.now(), items: d.items.slice(0, 6) })); } catch (e) {}
      cb(items, true);
    }).catch(function () { cb(samples(), false); });
  }

  /* Latest News in the sidebar: the top 3 stories */
  function sidebar(items, curId) {
    [].forEach.call(document.querySelectorAll('ol.lg-news[data-news]'), function (ol) {
      ol.innerHTML = items.slice(0, 3).map(function (n) {
        return '<li><a href="' + link(n) + '" data-nid="' + esc(n.id) + '"' + (n.id === curId ? ' aria-current="page"' : '') + '><span class="lg-nthumb">' + img(n) + '</span>' +
          '<div><em>' + (n.sample ? 'Sample · ' : '') + esc(n.category) + '</em><strong>' + esc(n.headline) + '</strong><time>' + esc(n.source) + ' · ' + ago(n.time) + '</time></div></a></li>';
      }).join('');
    });
  }

  var IC_SRC = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.4 3.6 5.2 3.6 8.5s-1.2 6.1-3.6 8.5M12 3.5C9.6 5.9 8.4 8.7 8.4 12s1.2 6.1 3.6 8.5"/></svg>';
  var IC_CLK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>';
  var IC_GO = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 7l10 10M17 9v8H9"/></svg>';
  function card(n, on) {
    var d = new Date(n.time);
    return '<a class="bc' + (on ? ' on" aria-current="page' : '') + '" href="' + link(n) + '" data-nid="' + esc(n.id) + '" data-tags="' + esc(n.category.toLowerCase()) + '" data-text="' + esc((n.headline + ' ' + n.summary).toLowerCase()) + '">' +
      '<div class="bc-top"><div class="bc-img">' + img(n) + '<span class="bc-date"><b>' + ('0' + d.getDate()).slice(-2) + '</b>' + MON[d.getMonth()].toUpperCase() + '</span></div>' +
      '<h3 class="bc-title">' + esc(n.headline) + '</h3>' +
      '<div class="bc-meta"><span><i>' + IC_SRC + '</i>' + esc(n.source) + '</span><span><i>' + IC_CLK + '</i>' + ago(n.time) + '</span></div></div>' +
      '<div class="bc-foot"><span class="bc-tag">' + (n.sample ? 'Sample' : esc(n.category)) + '</span><span class="bc-go">' + IC_GO + '</span></div></a>';
  }
  function byline(n) { return '<div class="bp-by">From ' + esc(n.source) + ' <span class="bp-dash">–</span> ' + esc(n.category) + (n.sample ? ' <span class="bp-sample">Sample story</span>' : '') + '</div>'; }
  function paras(t) { return t.split(/\n\s*\n/).map(function (p) { return '<p>' + esc(p.trim()) + '</p>'; }).join(''); }
  function more(n) {
    return n.url ? '<a class="bp-more" href="' + esc(n.url) + '" target="_blank" rel="noopener nofollow">Read the full story on ' + esc(n.source) + ' <span aria-hidden="true">→</span></a>'
                 : '<p class="nw-wait">' + (n.sample ? 'The link to the full story appears here once live news is connected.' : 'The full story is on the ' + esc(n.source) + ' website.') + '</p>';
  }
  var GI = '<p class="bp-gi">Headlines and summaries come from our news service, and the full story is on the publisher’s site. General information only, not financial advice.</p>';

  /* the News page: the top story and two more, or one story to read, then the six cards */
  function page(items, live) {
    var main = document.getElementById('nwMain'); if (!main) return;
    var id = new URLSearchParams(location.search).get('id'), cur = null;
    if (id) { cur = items.filter(function (n) { return n.id === id; })[0];
      if (!cur) { try { var p = JSON.parse(sessionStorage.getItem(PICK) || 'null'); if (p && p.id === id) cur = clean([p], p.sample)[0]; } catch (e) {} }
      if (cur && items.indexOf(cur) < 0) items = [cur].concat(items).slice(0, 6); }
    if (cur) {
      document.title = cur.headline + ' — Market News — Dosh Capital';
      main.innerHTML = '<article class="bp"><div class="bp-cover">' + img(cur) + '<time class="bp-date">' + longDate(cur.time) + '</time></div><div class="bp-in">' +
        '<h1 class="bp-title">' + esc(cur.headline) + '</h1>' + byline(cur) + '<div class="bp-text">' + paras(cur.summary || cur.headline) + '</div>' + more(cur) + GI + '</div></article>';
    } else {
      var lead = items[0];
      main.innerHTML = '<article class="bl-feature"><a class="bp-cover" href="' + link(lead) + '" data-nid="' + esc(lead.id) + '">' + img(lead) + '<span class="bp-date">' + longDate(lead.time) + '</span></a><div class="bp-in">' +
        '<h2 class="bp-title"><a href="' + link(lead) + '" data-nid="' + esc(lead.id) + '">' + esc(lead.headline) + '</a></h2>' + byline(lead) +
        '<div class="bp-text">' + paras((lead.summary || '').split(/\n\s*\n/)[0] || lead.headline) + '</div><a class="bp-more" href="' + link(lead) + '" data-nid="' + esc(lead.id) + '">Read the story <span aria-hidden="true">→</span></a></div></article>' +
        '<div class="bl-rows">' + items.slice(1, 3).map(function (n) {
          return '<a class="bl-row" href="' + link(n) + '" data-nid="' + esc(n.id) + '"><span class="bp-cover">' + img(n) + '</span><div><em>' + esc(n.category) + ' · ' + esc(n.source) + ' · ' + ago(n.time) + '</em><h3>' + esc(n.headline) + '</h3><p>' + esc((n.summary || '').split(/\n\s*\n/)[0]) + '</p></div></a>';
        }).join('') + '</div>';
    }
    document.getElementById('bcGrid').innerHTML = items.map(function (n) { return card(n, cur && n.id === cur.id); }).join('');
    var note = document.getElementById('nwNote'); if (note) note.hidden = !!live;
    document.body.setAttribute('data-blog', cur ? 'post' : 'news');
    return cur;
  }

  /* pictures that fail to load fall back to a Dosh picture; remember the story that was opened */
  document.addEventListener('error', function (e) { var t = e.target; if (t && t.tagName === 'IMG' && t.dataset.ph && t.getAttribute('src') !== t.dataset.ph) t.src = t.dataset.ph; }, true);
  var ALL = [];
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[data-nid]'); if (!a) return;
    var n = ALL.filter(function (x) { return x.id === a.dataset.nid; })[0]; if (n) try { sessionStorage.setItem(PICK, JSON.stringify(n)); } catch (x) {} }, true);

  load(function (items, live) {
    ALL = items;
    var cur = page(items, live);
    sidebar(items, cur && cur.id);
    var js = document.getElementById('blJs');   /* News page: start the card slider and the slow slide once the cards are in */
    if (js && !js.dataset.done) { js.dataset.done = '1'; var s = document.createElement('script'); s.textContent = js.textContent; document.body.appendChild(s); }
  });
})();
