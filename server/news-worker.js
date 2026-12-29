/* Dosh Capital news server (Cloudflare Worker).
   Fetches the top financial stories from Finnhub, keeps them for 15 minutes, and returns the top 3 as JSON
   for site/assets/news.js (Latest News on the legal and blog pages; each story opens on the publisher's site). The API key is a Worker secret (FINNHUB_KEY), never in the site's pages.

   Set up (Dusty owns the accounts; a developer can help):
     1. Make a free Finnhub account at finnhub.io and copy the API key.
     2. In Cloudflare: Workers & Pages > Create > Worker, paste this file, then Settings > Variables and Secrets >
        add a Secret named FINNHUB_KEY with the key. Deploy.
     3. Put the Worker's address (https://<name>.<account>.workers.dev) in NEWS_URL at the top of site/assets/news.js.
   To use Marketaux instead, swap the fetch and the mapping marked MARKETAUX below (secret MARKETAUX_KEY). */

const ALLOWED = ['https://dustyarcher.github.io', 'https://doshcapital.com.au', 'https://www.doshcapital.com.au'];
const TTL = 900;   // seconds the stories are kept

const https = u => (typeof u === 'string' && /^https:\/\/[^\s"'<>]+$/i.test(u)) ? u : '';

export default {
  async fetch(req, env, ctx) {
    const origin = req.headers.get('Origin') || '';
    const cors = { 'Access-Control-Allow-Origin': ALLOWED.includes(origin) ? origin : ALLOWED[0], 'Vary': 'Origin' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: { ...cors, 'Access-Control-Allow-Methods': 'GET', 'Access-Control-Max-Age': '86400' } });
    if (req.method !== 'GET') return new Response('Method not allowed', { status: 405, headers: cors });

    const cache = caches.default, key = new Request('https://dosh-news.internal/top3');
    let res = await cache.match(key);
    if (!res) {
      let items = [];
      try {
        const r = await fetch('https://finnhub.io/api/v1/news?category=general', { headers: { 'X-Finnhub-Token': env.FINNHUB_KEY } });
        if (!r.ok) throw new Error('news service ' + r.status);
        const list = await r.json();
        items = (Array.isArray(list) ? list : []).filter(n => n && n.headline && https(n.url)).slice(0, 3).map(n => ({
          id: String(n.id), headline: String(n.headline), summary: String(n.summary || ''), source: String(n.source || ''),
          url: https(n.url), image: https(n.image), time: (+n.datetime || 0) * 1000,
          category: (n.category && n.category !== 'top news' && n.category !== 'general') ? n.category.replace(/\b\w/g, c => c.toUpperCase()) : 'Markets' }));
        /* MARKETAUX: const r = await fetch('https://api.marketaux.com/v1/news/all?language=en&filter_entities=true&limit=3&api_token=' + env.MARKETAUX_KEY);
           items = (await r.json()).data.map(n => ({ id: n.uuid, headline: n.title, summary: n.description || n.snippet || '', source: n.source,
             url: https(n.url), image: https(n.image_url), time: Date.parse(n.published_at), category: 'Markets' })); */
      } catch (e) {
        return new Response(JSON.stringify({ error: 'News is unavailable right now.' }), { status: 502, headers: { ...cors, 'Content-Type': 'application/json' } });
      }
      res = new Response(JSON.stringify({ updated: Date.now(), items }), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=' + TTL } });
      if (items.length) ctx.waitUntil(cache.put(key, res.clone()));
    }
    const out = new Response(res.body, res);
    Object.entries(cors).forEach(([k, v]) => out.headers.set(k, v));
    out.headers.set('X-Content-Type-Options', 'nosniff');
    return out;
  }
};
