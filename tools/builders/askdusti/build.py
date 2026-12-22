"""Build ask-dusti.html: the Ask Dusti page (concept, 17 Dec).
The member names a market; Dusti fetches the live chart; six AIs read it side by side (Dosh, Dash, Dasha,
Dusti and two partner slots); the member chooses buy, sell or do nothing, sets the stop, target and risk with
sliders, and the guardrails (same rules as dosh-agents/risk) check it live.
Layout ideas from Dusty's Bullynx analysis (verdict, trigger, invalid-if, scenarios, evidence, key levels,
indicators, news, past results), built in the Dosh house style. Everything on the page is sample data.
Usage: python3 build.py [output path]"""
import json, pathlib, random, re, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
SITE = REPO / 'site'
BASE_CSS = re.search(r"BASE_CSS = r'''(.*?)'''", (HERE.parent / 'pages' / 'build.py').read_text(), re.S).group(1)

# ───────────────────────── sample gold series (1-hour candles) ─────────────────────────
def ema(xs, n):
    k = 2 / (n + 1); e = xs[0]; out = []
    for x in xs:
        e = x * k + e * (1 - k); out.append(e)
    return out

def series():
    r = random.Random(7); pts = []; p = 3772.0
    for i in range(225):
        tgt = 3772 - (3772 - 3646) * (i / 225) ** 0.9
        p += (tgt - p) * 0.12 + r.gauss(0, 4.2); pts.append(p)
    for i in range(35):
        tgt = 3646 + (3679.2 - 3646) * ((i + 1) / 35) ** 0.8
        p += (tgt - p) * 0.25 + r.gauss(0, 3.2); pts.append(p)
    pts[-1] = 3678.8
    r2 = random.Random(70); o = [pts[0]] + pts[:-1]
    hi = [max(a, b) + abs(r2.gauss(0, 2.6)) for a, b in zip(o, pts)]
    lo = [min(a, b) - abs(r2.gauss(0, 2.6)) for a, b in zip(o, pts)]
    return o, hi, lo, pts

O, H, L, C = series()
E50, E200 = ema(C, 50), ema(C, 200)
Y0, Y1 = 3628, 3752          # price range shown
# two drawings of the same chart: wide for desktop, narrower for phones (keeps the labels readable)
VIEWS = {'': (720, 330, 90), 'P': (380, 250, 46)}   # suffix: (width, height, candles)
PADR = 62

def chart_svg(sfx):
    W, HT, N = VIEWS[sfx]
    def y(p): return round(8 + (Y1 - p) / (Y1 - Y0) * (HT - 16), 1)
    s = len(C) - N; step = (W - PADR - 12) / N; out = []
    for v in range(3640, 3751, 20):   # grid
        out.append(f'<line class="ad-grid" x1="0" x2="{W - PADR}" y1="{y(v)}" y2="{y(v)}"/><text class="ad-ax" x="{W - PADR + 6}" y="{y(v) + 3.5}">{v:,}</text>')
    for i in range(N):
        k = s + i; x = round(8 + i * step + step / 2, 1); up = C[k] >= O[k]; cl = 'ad-up' if up else 'ad-dn'
        t, b = sorted([y(O[k]), y(C[k])]); hgt = max(1.2, round(b - t, 1))
        out.append(f'<line class="{cl}" x1="{x}" x2="{x}" y1="{y(H[k])}" y2="{y(L[k])}"/><rect class="{cl}" x="{round(x - step * .32, 1)}" y="{t}" width="{round(step * .64, 1)}" height="{hgt}"/>')
    for arr, cl in ((E50, 'ad-e50'), (E200, 'ad-e200')):
        pts = ' '.join(f'{round(8 + i * step + step / 2, 1)},{y(arr[s + i])}' for i in range(N))
        out.append(f'<polyline class="{cl}" points="{pts}"/>')
    out.append(f'<rect class="ad-zone" x="0" width="{W - PADR}" y="{y(3681)}" height="{round(y(3677) - y(3681), 1)}"/>')
    for k, cls, lab in (('Tp', 'ad-lt', 'Target'), ('En', 'ad-le', 'Entry'), ('Sl', 'ad-ls', 'Stop')):
        out.append(f'<g data-l="{k}" class="{cls}"><line x1="0" x2="{W - PADR}" y1="0" y2="0"/><rect x="{W - PADR + 2}" y="-9" width="{PADR - 4}" height="18" rx="3"/><text x="{W - PADR + 6}" y="4">{lab}</text></g>')
    last = f'<circle class="ad-last" cx="{round(8 + (N - 1) * step + step / 2, 1)}" cy="{y(C[-1])}" r="3.2"/>'
    return f'<svg class="ad-svg{sfx}" data-h="{HT}" viewBox="0 0 {W} {HT}" aria-label="Sample gold chart, 1-hour candles">{"".join(out)}{last}</svg>'

def rsi(c, n=14):
    g = l = 0
    for i in range(1, n + 1):
        d = c[i] - c[i - 1]; g += max(d, 0); l += max(-d, 0)
    g /= n; l /= n
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]; g = (g * (n - 1) + max(d, 0)) / n; l = (l * (n - 1) + max(-d, 0)) / n
    return 100 - 100 / (1 + g / l)

def macd_hist(c):
    m = [a - b for a, b in zip(ema(c, 12), ema(c, 26))]
    return m[-1] - ema(m, 9)[-1]

def atr(n=14):
    tr = [max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1])) for i in range(1, len(C))]
    a = sum(tr[:n]) / n
    for t in tr[n:]: a = (a * (n - 1) + t) / n
    return a

IND = [('RSI (14)', f'{rsi(C):.1f}', 'neutral', 'Above 50 and rising, but not stretched.'),
       ('MACD', f'+{macd_hist(C):.2f}', 'bullish', 'Histogram just turned positive.'),
       ('EMA 50', f'{E50[-1]:,.1f}', 'bullish', 'Price is above the 50-hour average.'),
       ('EMA 200', f'{E200[-1]:,.1f}', 'bearish', 'Price is still below the 200-hour average.'),
       ('ATR (14)', f'{atr():.1f}', 'neutral', 'A normal hourly move is about $7.')]

# ───────────────────────── the six AIs (sample answers) ─────────────────────────
AIS = [
 dict(k='dosh', n='Dosh', b='Claude · SDK', av='D', v='buy', lean=.72, e=3679, s=3658, t=3711,
      why='The 9 EMA has crossed above the 21 and price holds above the 50 EMA. Buys a close above 3,681; the 200 EMA near 3,689 is the first hurdle.', rec=(120, 58)),
 dict(k='dash', n='Dash', b='Hermes · GPT', av='Da', v='buy', lean=.48, e=3680, s=3656, t=3711,
      why='Momentum is turning up after a higher low at 3,641. Would trade smaller until the 200 EMA breaks.', rec=(96, 52)),
 dict(k='dasha', n='Dasha', b='Hermes · Gemini', av='Ds', v='buy', lean=.40, e=3678, s=3657, t=3705,
      why='Higher lows since the 3,641 base and a quiet news window. US inflation data later this week is the main risk.', rec=(38, 55)),
 dict(k='dusti', n='Dusti', b='Claude · SDK', av='Du', v='buy', lean=.30, e=3679, s=3650, t=3711,
      why='62% of the proven traders Dusti follows are long gold this week, most with stops under 3,650.', rec=(64, 53)),
 dict(k='pa', n='Partner AI A', b='Partner slot · pending', av='A', v='wait', lean=.04, e=None, s=None, t=None,
      why='Price is stuck between the 50 and 200 EMA. Waits for a close above 3,690 or below 3,655.', rec=None),
 dict(k='pb', n='Partner AI B', b='Partner slot · pending', av='B', v='sell', lean=-.36, e=3679, s=3699, t=3646,
      why='Still below the 200 EMA in a falling trend. Sees this bounce as a chance to sell under 3,690.', rec=None),
]

TICK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
CHEV = '<svg class="ad-chev" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg>'
MARKETS = [('XAUUSD', 'Gold'), ('EURUSD', 'EUR/USD'), ('AUDUSD', 'AUD/USD'), ('USDJPY', 'USD/JPY'), ('NAS100', 'Nasdaq 100')]

def main():
    chips = ''.join(f'<button type="button" class="ad-chip{" on" if k == "XAUUSD" else ""}" data-m="{k}">{n}</button>' for k, n in MARKETS)
    tfs = ''.join(f'<button type="button" class="{"on" if t == "1H" else ""}" data-tf="{t}">{t}</button>' for t in ('15m', '1H', '4H', '1D'))
    levels = ''.join(f'<tr><td>{p}</td><td><span class="ad-lvt {t}">{t}</span></td><td>{s}</td></tr>' for p, t, s in (
        ('3,742', 'resistance', 'strong'), ('3,711', 'resistance', 'moderate'), ('3,689', 'resistance', 'moderate · 200 EMA'),
        ('3,658', 'support', 'moderate'), ('3,641', 'support', 'strong · the base')))
    inds = ''.join(f'<div class="ad-ind"><span class="ad-tag {s}">{s}</span><b>{n}</b><em>{v}</em><p>{d}</p></div>' for n, v, s, d in IND)
    cal = ''.join(f'<li><span class="ad-imp {i.lower()}">{i}</span><div><b>{t}</b><small>{w}</small></div></li>' for t, w, i in (
        ('US inflation (CPI)', 'In 2 days · 12:30 am Sydney', 'High'),
        ('US Fed speakers', 'Tonight · 2:00 am Sydney', 'Medium'),
        ('RBA meeting minutes', 'Tuesday · 11:30 am Sydney', 'Medium')))
    recs = ''.join(f'<tr><td><span class="ad-av ad-av-{a["k"]}">{a["av"]}</span>{a["n"]}</td>' + (
        f'<td>{a["rec"][0]}</td><td><i class="ad-mini"><b style="width:{a["rec"][1]}%"></b></i>{a["rec"][1]}%</td></tr>' if a['rec'] else
        '<td>—</td><td class="ad-pend">Starts once connected</td></tr>') for a in AIS)
    return f'''<main class="pg ad">
  <section class="pg-head ad-w">
    <span class="pg-eyebrow">Ask Dusti</span>
    <h1>Name the market. Six AIs read it.</h1>
    <p class="pg-lead">Dusti fetches the live chart and six AIs read it side by side. You decide whether to buy, sell or wait, and your limits check every trade before it goes anywhere.</p>
    <p class="ad-sample">Members · paid add-on. Sample results: live charts and AI answers arrive with the server.</p>
  </section>

  <section class="ad-w ad-ctl">
    <div class="ad-chips" id="adMk">{chips}</div>
    <div class="ad-seg" id="adTf" aria-label="Timeframe">{tfs}</div>
    <form class="ad-askbar" id="adForm" autocomplete="off"><span class="ad-sym"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg><input id="adSymIn" type="text" value="XAUUSD" placeholder="Type a symbol, e.g. EURUSD" aria-label="Market symbol" spellcheck="false"></span><button type="submit" class="ad-go" id="adGo">Ask Dusti</button></form>
  </section>

  <section class="ad-w ad-top">
    <div class="pg-panel ad-chart">
      <div class="ad-ch"><div><b id="adSym">XAU/USD</b><span>Gold · <i id="adTfl">1 hour</i></span></div><span class="ad-status idle" id="adStatus"><i></i><em>Waiting for a chart</em></span></div>
      <div class="ad-svgbox" id="adBox">{chart_svg('')}{chart_svg('P')}<img class="ad-user" id="adImg" alt="Your chart">
        <label class="ad-drop" id="adDrop"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M7 15.5l3.2-3.6 2.6 2.4 4.2-5.3"/><path d="M12 1.8v4.4M9.8 4l2.2-2.2L14.2 4"/></svg><b>Drag and drop a chart image here</b><span>or <u>browse</u>, or press Ask Dusti and Dusti fetches it</span><input type="file" id="adFile" accept="image/png,image/jpeg,image/webp" hidden></label>
        <div class="ad-fetch"><span></span><em>Dusti is fetching the chart…</em></div></div>
      <div class="ad-leg"><span class="l50">EMA 50</span><span class="l200">EMA 200</span><span class="lEn">Entry</span><span class="lSl">Stop</span><span class="lTp">Target</span><em>Fetched by Dusti from live prices · sample</em></div>
    </div>
    <div class="pg-panel ad-verdict">
      <span class="ad-k">The verdict</span>
      <div class="ad-big" id="adBig">Buy</div>
      <p class="ad-count" id="adCount">4 of 6 AIs lean buy · 1 waits · 1 sells</p>
      <div class="ad-lean ad-lean-lg"><i></i><b id="adMark"></b><span>Sell</span><span>Wait</span><span>Buy</span></div>
      <div class="ad-lv">
        <div><span>Entry</span><b>3,677–3,681</b></div><div><span>Stop</span><b class="ad-red">3,658</b></div>
        <div><span>Target 1</span><b class="ad-grn">3,711</b></div><div><span>Target 2</span><b class="ad-grn">3,742</b></div>
      </div>
      <p class="ad-tx"><b>Trigger:</b> a 1-hour close above 3,681 that holds the 50 EMA.</p>
      <p class="ad-tx"><b>Invalid if:</b> a close below 3,658. The 200 EMA at 3,689 is the first hurdle.</p>
    </div>
  </section>

  <section class="ad-w ad-sec">
    <div class="ad-sh"><h2>What each AI says</h2><p>Tap an AI for its reasons. Same chart, same prices, same rules for all six.</p></div>
    <div class="pg-panel ad-ais" id="adAis"></div>
  </section>

  <section class="ad-w ad-sec" id="adPlanSec">
    <div class="ad-sh"><h2>Your call</h2><p>Choose buy, sell or wait, then set your stop, target and risk. The guardrails check it as you go.</p></div>
    <div class="pg-panel ad-plan">
      <div class="ad-pl">
        <div class="ad-seg ad-side" id="adSide"><button type="button" class="on" data-s="buy">Buy</button><button type="button" data-s="sell">Sell</button><button type="button" data-s="none">Do nothing</button></div>
        <div class="ad-sliders" id="adSliders">
          <div class="ad-acc"><label for="adAcc">Practice account (US$)</label><input id="adAcc" type="number" min="100" step="100" value="10000" inputmode="decimal"></div>
          <div class="ad-rg"><div><label for="adSl">Stop loss</label><b id="adSlV"></b></div><input type="range" id="adSl"></div>
          <div class="ad-rg"><div><label for="adTp">Take profit</label><b id="adTpV"></b></div><input type="range" id="adTp"></div>
          <div class="ad-rg"><div><label for="adRk">Risk per trade</label><b id="adRkV"></b></div><input type="range" id="adRk" min="0.25" max="3" step="0.25" value="1"></div>
          <p class="ad-entry">Entry <b id="adEnV">3,679</b> · the AIs' entry zone, filled at the next price</p>
        </div>
        <div class="ad-wait" id="adWait"><b>Waiting is a decision too.</b><p>We'll save this to your journal with the AIs' calls, so you can see later how waiting worked out.</p></div>
      </div>
      <div class="ad-pr">
        <div class="ad-out" id="adOut">
          <div><span>Size</span><b id="oLots"></b></div><div><span>At risk</span><b id="oRisk"></b></div>
          <div><span>At target</span><b id="oWin"></b></div><div><span>Reward to risk</span><b id="oRR"></b></div>
        </div>
        <div class="ad-gh"><span>Guardrails</span><em class="ad-badge" id="adBadge">PASS</em></div>
        <ul class="ad-gr" id="adGr"></ul>
        <div class="ad-acts"><button type="button" class="ad-go" id="adSend">Send to practice account</button><button type="button" class="ad-ghost" id="adSave">Save to journal</button></div>
        <p class="ad-small">Practice money only until your licensed broker account is linked. Real-money orders will need your confirmation every time.</p>
      </div>
    </div>
  </section>

  <section class="ad-w ad-sec ad-two">
    <div class="pg-panel ad-sc ad-bull"><span class="ad-k">Bullish scenario</span><p>A close above 3,689 (the 200 EMA) opens 3,711, the recent swing high, then 3,742.</p><small>Model estimate from the chart, not a forecast.</small></div>
    <div class="pg-panel ad-sc ad-bear"><span class="ad-k">Bearish scenario</span><p>A rejection under 3,689 and a close below 3,658 points back to the 3,641 base.</p><small>Model estimate from the chart, not a forecast.</small></div>
  </section>

  <section class="ad-w ad-sec ad-two">
    <div class="pg-panel ad-box"><span class="ad-k">Key levels</span><table class="ad-tbl"><thead><tr><th>Price</th><th>Type</th><th>Strength</th></tr></thead><tbody>{levels}</tbody></table>
      <p class="ad-ev"><b>Evidence:</b> price at 3,678.8 is above the 50 EMA ({E50[-1]:,.1f}) but below the 200 EMA ({E200[-1]:,.1f}). A falling trend is trying to turn.</p></div>
    <div class="pg-panel ad-box"><span class="ad-k">Indicators</span><div class="ad-inds">{inds}</div></div>
  </section>

  <section class="ad-w ad-sec ad-two">
    <div class="pg-panel ad-box"><span class="ad-k">News &amp; calendar</span><ul class="ad-cal">{cal}</ul>
      <p class="ad-ev">News blackout: no new trades from 60 minutes before high-impact news. Context only, not a forecast.</p></div>
    <div class="pg-panel ad-box"><span class="ad-k">How each AI has done on gold</span>
      <table class="ad-tbl ad-rec"><thead><tr><th>AI</th><th>Checks</th><th>Hit target 1</th></tr></thead><tbody>{recs}</tbody></table>
      <p class="ad-ev">When 4 or more agreed: 61 checks, 59% hit target 1. Scored every night from real prices. Past results don't promise future ones.</p></div>
  </section>

  <section class="ad-w ad-sec ad-how">
    <h2>How Ask Dusti keeps it fair</h2>
    <div class="ad-four">
      <div class="pg-panel"><h3>Same chart for all</h3><p>Every AI gets the same chart, the same live prices and the same instructions, at the same time.</p></div>
      <div class="pg-panel"><h3>Your limits decide</h3><p>No AI can place a trade. Your stop, target and risk go through the guardrails, and you confirm every order.</p></div>
      <div class="pg-panel"><h3>Honest records</h3><p>Every answer is scored each night from real prices, wins and misses, so you can see which AI has earned your trust.</p></div>
      <div class="pg-panel"><h3>Partners by agreement</h3><p>Outside AIs only join through an agreed connection. Until then their slots stay empty and unnamed.</p></div>
    </div>
  </section>

  <div class="ad-pay" id="adPay" role="dialog" aria-modal="true" aria-labelledby="adPayT" hidden>
    <div class="ad-payin mp">
      <button type="button" class="ad-payx" id="adPayX" aria-label="Close">×</button>
      <div class="mp-head">
        <div class="mp-eyebrow">Ask Dusti</div>
        <h2 class="mp-title" id="adPayT">Choose Your Plan</h2>
        <div class="mp-sub">Come straight back after checkout · Cancel anytime</div>
      </div>
      <div class="mp-track"><div class="mp-card mp-bronze">
          <div class="mp-tier">Starter</div><div class="mp-price"><span class="mp-dollar">$</span><span class="mp-amt">9.95</span><span class="mp-per">/m</span></div><div class="mp-billed">Billed monthly</div>
          <div class="mp-div"></div>
          <ul class="mp-feats"><li class="mp-feat"><span class="mp-ic">✓</span>20 Asks a Month</li><li class="mp-feat"><span class="mp-ic">✓</span>All Six AIs</li><li class="mp-feat"><span class="mp-ic">✓</span>Drag &amp; Drop Charts</li><li class="mp-feat off"><span class="mp-ic">○</span>AI Scorecards</li><li class="mp-feat off"><span class="mp-ic">○</span>Saved History</li><li class="mp-feat off"><span class="mp-ic">○</span>Alerts When AIs Agree</li></ul>
          <button type="button" class="mp-cta" data-tier="starter">Get Started</button>
        </div><div class="mp-card mp-silver">
          <div class="mp-tier">Trader</div><div class="mp-price"><span class="mp-dollar">$</span><span class="mp-amt">24.95</span><span class="mp-per">/m</span></div><div class="mp-billed">Billed monthly</div>
          <div class="mp-div"></div>
          <ul class="mp-feats"><li class="mp-feat"><span class="mp-ic">✓</span>100 Asks a Month</li><li class="mp-feat"><span class="mp-ic">✓</span>All Six AIs</li><li class="mp-feat"><span class="mp-ic">✓</span>Drag &amp; Drop Charts</li><li class="mp-feat"><span class="mp-ic">✓</span>AI Scorecards</li><li class="mp-feat"><span class="mp-ic">✓</span>Saved History</li><li class="mp-feat off"><span class="mp-ic">○</span>Alerts When AIs Agree</li></ul>
          <button type="button" class="mp-cta" data-tier="trader">Get Started</button>
        </div><div class="mp-card mp-gold"><div class="mp-badge">Most Popular</div>
          <div class="mp-tier">Pro</div><div class="mp-price"><span class="mp-dollar">$</span><span class="mp-amt">49.95</span><span class="mp-per">/m</span></div><div class="mp-billed">Billed monthly</div>
          <div class="mp-div"></div>
          <ul class="mp-feats"><li class="mp-feat"><span class="mp-ic">✓</span>20 Asks a Day</li><li class="mp-feat"><span class="mp-ic">✓</span>All Six AIs</li><li class="mp-feat"><span class="mp-ic">✓</span>Drag &amp; Drop Charts</li><li class="mp-feat"><span class="mp-ic">✓</span>AI Scorecards</li><li class="mp-feat"><span class="mp-ic">✓</span>Saved History</li><li class="mp-feat"><span class="mp-ic">✓</span>Alerts When AIs Agree</li></ul>
          <button type="button" class="mp-cta" data-tier="pro">Get Started</button>
        </div></div>
      <div class="mp-ref">Members only · prices include GST · your guardrails come with every plan · <span class="todo" title="To be confirmed before launch">Sample prices, to be set before launch</span></div>
    </div>
  </div>

  <section class="ad-w ad-rules">
    <p class="pg-note"><b>Disclaimer:</b> General information only, not financial advice. It doesn't consider your objectives, financial situation or needs. Trading forex, gold and indices carries a high risk of loss, and past results don't promise future ones. AI readings are model estimates, not forecasts.</p>
    <p class="ad-todo"><span class="todo" title="To be confirmed before launch">Add-on price, daily limits and wording to be checked by our compliance adviser before launch</span></p>
  </section>
</main>'''

CSS = r'''
.ad .ad-w { width: calc(100% - 48px); max-width: 1240px; margin-left: auto; margin-right: auto; box-sizing: border-box; }   /* same width as the footer */
.ad h2 { margin: 0; color: #f2f5f9; font: 700 16px 'Manrope', sans-serif; }
.ad-k { display: block; margin-bottom: 10px; color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .16em; text-transform: uppercase; }
.ad-sec { margin-top: 48px; }
.ad-sh { display: flex; align-items: center; justify-content: space-between; gap: 20px; margin-bottom: 16px; }
.ad-sh p { margin: 0; max-width: 620px; color: #8f9aab; font: 500 12.5px/1.6 'Manrope', sans-serif; text-align: right; }

/* head + controls, same format as the $1,000 board */
.ad.pg h1 { font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }
.ad .pg-lead { max-width: 1000px; }
.ad .pg-head { margin-bottom: 10px; }
.ad-sample { margin: 40px 0 0; color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; }
.ad-ctl { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 18px; }
.ad-sym { display: flex; flex: 1; min-width: 0; align-items: center; gap: 10px; height: 33px; padding: 0 8px 0 14px; color: #8f9aab; }
.ad-sym input { flex: 1; min-width: 0; height: 100%; border: 0; background: none; outline: none; color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; letter-spacing: .06em; text-transform: uppercase; }
.ad-sym input::placeholder { color: #6f7b8c; font-weight: 600; letter-spacing: 0; text-transform: none; }
/* market picks and timeframe: the Build your portfolio pill (Services), white highlight glides */
.ad-chips, .ad-seg { position: relative; display: inline-flex; gap: 2px; padding: 3px; border-radius: 999px; background: #0f1724; border: 1px solid rgba(255,255,255,.16);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.06), 0 10px 26px rgba(0,0,0,.35); }
.ad-chip, .ad-seg button { position: relative; z-index: 1; min-width: 62px; padding: 6px 18px; border: 0; border-radius: 999px; background: none; color: #b9c6d6;
  font: 700 10px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; white-space: nowrap; cursor: pointer; transition: color .55s ease; -webkit-tap-highlight-color: transparent; }
.ad-chip.on-ind, .ad-seg button.on-ind { color: #0b1019; }
.ad-chip { min-width: 74px; height: 33px; padding: 0 22px; font-size: 11px; }   /* market picks a little bigger */
#adTf { gap: 8px; padding: 0; background: none; border: 0; box-shadow: none; border-radius: 0; }   /* four circles, no pill */
#adTf button { flex: none; width: 41px; height: 41px; min-width: 0; padding: 0; border-radius: 50%; font-size: 10px; letter-spacing: .04em; background: #0f1724; border: 1px solid rgba(255,255,255,.16); color: #b9c6d6; transition: background .5s ease, color .5s ease, border-color .5s ease; }
#adTf button:hover { border-color: rgba(255,255,255,.4); }
#adTf button.on { background: #fff; border-color: #fff; color: #0b1019; }
.tg-ind { position: absolute; top: 3px; bottom: 3px; left: 3px; width: 0; border-radius: 999px; background: #fff; z-index: 0; pointer-events: none;
  transition: left .6s cubic-bezier(.22,.8,.3,1), width .6s cubic-bezier(.22,.8,.3,1), background-color .5s ease; }
.ad-askbar { display: flex; align-items: center; gap: 4px; margin-left: auto; width: 380px; padding: 3px; box-sizing: border-box; border-radius: 999px; background: #0f1724; border: 1px solid rgba(255,255,255,.16);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.06), 0 10px 26px rgba(0,0,0,.35); transition: border-color .5s ease; }
.ad-askbar:focus-within { border-color: rgba(212,168,60,.7); }
.ad-askbar .ad-go { flex: none; height: 33px; padding: 0 18px; border-radius: 999px; }
.ad-go { height: 41px; padding: 0 20px; border: 0; border-radius: 0; background: linear-gradient(135deg, #d4a83c, #c8924a); color: #101827; font: 700 10.8px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; cursor: pointer; transition: opacity .5s ease; }
.ad-go:hover { filter: brightness(1.06); box-shadow: 0 10px 26px -8px rgba(212,168,60,.6); }
.ad-go:disabled { opacity: .35; cursor: not-allowed; }

/* chart + verdict */
.ad-top { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 18px; margin-top: 26px; }
.ad-chart { padding: 18px 18px 14px; min-width: 0; }
.ad-ch { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; }
.ad-ch b { margin-right: 10px; color: #f2f5f9; font: 800 17px 'Manrope', sans-serif; }
.ad-ch span { color: #8f9aab; font: 600 13px 'Manrope', sans-serif; } .ad-ch i { font-style: normal; }
.ad-status { display: inline-flex; align-items: center; gap: 8px; height: 28px; padding: 0 12px; border-radius: 14px; background: rgba(79,211,160,.1); }
.ad-status i { width: 7px; height: 7px; border-radius: 50%; background: #4fd3a0; }
.ad-status em { font-style: normal; color: #9fe6c7; font: 700 12px 'Manrope', sans-serif; }
.ad-status.busy { background: rgba(243,212,138,.1); } .ad-status.busy i { background: #f3d48a; animation: adPulse 1s ease-in-out infinite; } .ad-status.busy em { color: #f3d48a; }
@keyframes adPulse { 50% { opacity: .25; } }
.ad-svgbox { position: relative; border-radius: 8px; background: rgba(0,0,0,.26); overflow: hidden; }
.ad-svgbox > svg { display: block; width: 100%; height: auto; transition: opacity .9s ease; }
.ad-svgbox:not(.has-chart) > svg, .ad-svgbox.has-img > svg { opacity: 0; }
.ad-user { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: contain; opacity: 0; transition: opacity .9s ease; pointer-events: none; }
.ad-svgbox.has-img .ad-user { opacity: 1; }
.ad-drop { position: absolute; left: 14px; right: 14px; top: 14px; bottom: 14px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; text-align: center; padding: 0 20px;
  border: 1.5px dashed rgba(255,255,255,.18); border-radius: 8px; color: #6f7b8c; cursor: pointer; transition: opacity .7s ease, border-color .5s ease, background .5s ease, color .5s ease; }
.ad-drop svg { flex: none; margin-bottom: 4px; }
.ad-drop b { color: #aab4c3; font: 700 15px 'Manrope', sans-serif; } .ad-drop span { font: 500 13px/1.5 'Manrope', sans-serif; } .ad-drop u { color: #c8d0da; text-underline-offset: 3px; }
.ad-drop:hover, .ad-svgbox.over .ad-drop { border-color: rgba(212,168,60,.7); background: rgba(212,168,60,.05); color: #c8a24f; }
.ad-svgbox.has-chart .ad-drop, .ad-svgbox.loading .ad-drop { opacity: 0; pointer-events: none; }
.ad-status.idle { background: rgba(255,255,255,.06); } .ad-status.idle i { background: #6f7b8c; } .ad-status.idle em { color: #8f9aab; }
.ad-svgP { display: none !important; }
.ad-fetch { position: absolute; left: 0; right: 0; top: 0; bottom: 0; display: flex; align-items: center; justify-content: center; gap: 10px; color: #f3d48a; font: 700 13px 'Manrope', sans-serif; opacity: 0; pointer-events: none; transition: opacity .6s ease; }
.ad-fetch em { font-style: normal; }
.ad-fetch span { width: 16px; height: 16px; border-radius: 50%; border: 2px solid rgba(243,212,138,.3); border-top-color: #f3d48a; animation: adSpin .9s linear infinite; }
@keyframes adSpin { to { transform: rotate(360deg); } }
.ad-svgbox.loading > svg { opacity: .12; } .ad-svgbox.loading .ad-fetch { opacity: 1; }
.ad-grid { stroke: rgba(255,255,255,.06); stroke-width: 1; } .ad-ax { fill: #6f7b8c; font: 600 10px 'Manrope', sans-serif; }
.ad-up { fill: #4fd3a0; stroke: #4fd3a0; stroke-width: 1; } .ad-dn { fill: #e0707a; stroke: #e0707a; stroke-width: 1; }
.ad-e50 { fill: none; stroke: #8ec5ff; stroke-width: 1.4; } .ad-e200 { fill: none; stroke: #c39bff; stroke-width: 1.4; }
.ad-zone { fill: rgba(243,212,138,.12); }
.ad-le line, .ad-ls line, .ad-lt line { stroke-width: 1.2; stroke-dasharray: 5 4; }
.ad-le line { stroke: #f2f5f9; } .ad-ls line { stroke: #e0707a; } .ad-lt line { stroke: #4fd3a0; }
.ad-le rect { fill: #f2f5f9; } .ad-ls rect { fill: #e0707a; } .ad-lt rect { fill: #4fd3a0; }
.ad-le text, .ad-ls text, .ad-lt text { fill: #0f1724; font: 800 9.5px 'Manrope', sans-serif; }
.ad-le, .ad-ls, .ad-lt { transition: transform .8s ease, opacity .6s ease; }
.ad-last { fill: #f3d48a; }
.ad-leg { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; margin-top: 12px; color: #aab4c3; font: 600 12px 'Manrope', sans-serif; }
.ad-leg span::before { content: ''; display: inline-block; width: 14px; height: 2px; margin-right: 6px; vertical-align: middle; background: currentColor; }
.ad-leg .l50 { color: #8ec5ff; } .ad-leg .l200 { color: #c39bff; } .ad-leg .lEn { color: #f2f5f9; } .ad-leg .lSl { color: #e0707a; } .ad-leg .lTp { color: #4fd3a0; }
.ad-leg em { margin-left: auto; font-style: normal; color: #6f7b8c; }
.ad-verdict { padding: 24px 24px 20px; display: flex; flex-direction: column; }
.ad-big { color: #4fd3a0; font: 500 54px/1 'Cormorant Garamond', serif; transition: color .8s ease; }
.ad-big.sell { color: #e0707a; } .ad-big.wait { color: #f3d48a; }
.ad-count { margin: 8px 0 18px; color: #c8d0da; font: 600 14px 'Manrope', sans-serif; }
.ad-lean { position: relative; height: 26px; }
.ad-lean i { position: absolute; left: 0; right: 0; top: 7px; height: 6px; border-radius: 3px; background: linear-gradient(90deg, #e0707a, #4a5566 42%, #4a5566 58%, #4fd3a0); }
.ad-lean b { position: absolute; top: 2px; width: 16px; height: 16px; margin-left: -8px; border-radius: 50%; background: #fff; border: 3px solid #0f1724; box-shadow: 0 1px 6px rgba(0,0,0,.5); left: 50%; transition: left 1.4s cubic-bezier(.2,.8,.2,1); }
.ad-lean span { position: absolute; top: 18px; color: #6f7b8c; font: 700 9.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-lean span:nth-of-type(1) { left: 0; } .ad-lean span:nth-of-type(2) { left: 50%; margin-left: -12px; } .ad-lean span:nth-of-type(3) { right: 0; }
.ad-lean-lg { height: 34px; margin-bottom: 18px; } .ad-lean-lg span { top: 22px; font-size: 10.5px; }
.ad-lv { display: grid; grid-template-columns: 1fr 1fr; gap: 1px; border-radius: 8px; overflow: hidden; background: rgba(255,255,255,.08); margin-bottom: 14px; }
.ad-lv div { padding: 10px 12px; background: #1d2736; }
.ad-lv span { display: block; color: #8f9aab; font: 700 10px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-lv b { color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.ad-lv b.ad-grn { color: #4fd3a0; } .ad-lv b.ad-red { color: #f08f98; }
.ad-tx { margin: 0 0 8px; color: #aab4c3; font: 400 13.5px/1.6 'Manrope', sans-serif; } .ad-tx b { color: #f2f5f9; }

/* AI rows */
.ad-ais { padding: 6px 0; }
.ad-ai { border-top: 1px solid rgba(255,255,255,.07); } .ad-ai:first-child { border-top: 0; }
.ad-ai summary { display: grid; grid-template-columns: 220px minmax(0, 1fr) 92px 210px 18px; align-items: center; gap: 22px; padding: 16px 22px; cursor: pointer; list-style: none; }
.ad-ai summary::-webkit-details-marker { display: none; }
.ad-who { display: flex; align-items: center; gap: 12px; min-width: 0; }
.ad-who b { display: block; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; } .ad-who small { display: block; color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.ad-av { display: inline-grid; place-items: center; flex: none; width: 34px; height: 34px; border-radius: 50%; background: #2a3749; color: #f2f5f9; font: 800 12px 'Manrope', sans-serif; }
.ad-av-dosh { background: linear-gradient(180deg, #ffd76a, #d4a83c); color: #1a1407; }
.ad-av-dash { background: #2f6fe0; } .ad-av-dasha { background: #0f7a55; } .ad-av-dusti { background: #8a5cd6; }
.ad-av-pa, .ad-av-pb { background: none; border: 1px dashed rgba(255,255,255,.3); color: #8f9aab; }
.ad-vd { justify-self: start; height: 26px; padding: 0 12px; border-radius: 13px; font: 800 11px/26px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-vd.buy { background: rgba(79,211,160,.14); color: #4fd3a0; } .ad-vd.sell { background: rgba(224,112,122,.14); color: #f08f98; } .ad-vd.wait { background: rgba(243,212,138,.12); color: #f3d48a; }
.ad-vd.reading { background: rgba(255,255,255,.06); color: #8f9aab; }
.ad-lvl { color: #aab4c3; font: 600 12.5px 'Manrope', sans-serif; white-space: nowrap; } .ad-lvl b { color: #f2f5f9; }
.ad-chev { color: #6f7b8c; transition: transform .5s ease; } .ad-ai[open] .ad-chev { transform: rotate(180deg); }
.ad-why { padding: 0 22px 18px 268px; color: #c8d0da; font: 400 14px/1.65 'Manrope', sans-serif; }
.ad-why small { display: block; margin-top: 6px; color: #8f9aab; font-size: 12.5px; }
.ad-ai.wait-in .ad-lean b { opacity: 0; } .ad-ai .ad-lean b { transition: left 1.4s cubic-bezier(.2,.8,.2,1), opacity .6s ease; }
.ad-ai.pend .ad-who b { color: #c8d0da; }
.ad-ai .ad-lvl { transition: opacity .6s ease; } .ad-ai.wait-in .ad-lvl { opacity: .2; }

/* plan */
.ad-plan { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0; }
.ad-pl { padding: 26px; border-right: 1px solid rgba(255,255,255,.08); }
.ad-pr { padding: 26px; }
.ad-side { display: flex; width: 100%; margin-bottom: 22px; }
.ad-side { display: flex; width: 100%; box-sizing: border-box; gap: 0; padding: 4px; border-radius: 999px; border: 1px solid rgba(255,255,255,.16); background: #0f1724; box-shadow: none; }
.ad-side button { flex: 1; height: 36px; padding: 0 18px; border: 0; border-radius: 999px; background: none; color: #aab4c3; font: 700 13.5px 'Manrope', sans-serif; letter-spacing: 0; text-transform: none; transition: background .5s ease, color .5s ease; }
.ad-side button.on { color: #fff; }
.ad-side button.on[data-s=buy] { background: #0f7a55; } .ad-side button.on[data-s=sell] { background: #b2434f; } .ad-side button.on[data-s=none] { background: #5a5030; }
.ad-acc { display: flex; justify-content: space-between; align-items: center; gap: 14px; margin-bottom: 18px; }
.ad-acc label, .ad-rg label { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.ad-acc input { width: 130px; height: 40px; padding: 0 12px; border-radius: 6px; border: 1px solid rgba(255,255,255,.14); background: rgba(0,0,0,.2); color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; text-align: right; outline: none; }
.ad-rg { margin-bottom: 18px; }
.ad-rg > div { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }
.ad-rg b { color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.ad-rg input { width: 100%; accent-color: #d4a83c; }
.ad-entry { margin: 4px 0 0; color: #8f9aab; font: 400 13px/1.6 'Manrope', sans-serif; } .ad-entry b { color: #f2f5f9; }
.ad-wait { display: none; padding: 18px; border-radius: 8px; background: rgba(243,212,138,.07); border: 1px solid rgba(243,212,138,.2); }
.ad-wait b { color: #f3d48a; font: 700 15px 'Manrope', sans-serif; } .ad-wait p { margin: 6px 0 0; color: #c8d0da; font: 400 14px/1.6 'Manrope', sans-serif; }
.ad-plan.none .ad-sliders { display: none; } .ad-plan.none .ad-wait { display: block; }
.ad-plan.none .ad-out, .ad-plan.none .ad-gh, .ad-plan.none .ad-gr, .ad-plan.none #adSend { display: none; }
.ad-out { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 22px; }
.ad-out div { padding: 12px 14px; border-radius: 8px; background: rgba(0,0,0,.2); }
.ad-out span { display: block; color: #8f9aab; font: 700 10px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-out b { color: #f2f5f9; font: 700 18px 'Manrope', sans-serif; }
.ad-gh { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.ad-gh span { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .16em; text-transform: uppercase; }
.ad-badge { font-style: normal; height: 24px; padding: 0 10px; border-radius: 12px; font: 800 11px/24px 'Manrope', sans-serif; letter-spacing: .14em; background: rgba(79,211,160,.15); color: #4fd3a0; transition: background .6s ease, color .6s ease; }
.ad-badge.block { background: rgba(224,112,122,.16); color: #f08f98; }
.ad-gr { list-style: none; margin: 0 0 20px; padding: 0; }
.ad-gr li { display: flex; gap: 10px; padding: 7px 0; color: #c8d0da; font: 400 13.5px/1.5 'Manrope', sans-serif; transition: color .6s ease; }
.ad-gr li i { flex: none; display: grid; place-items: center; width: 20px; height: 20px; border-radius: 50%; background: rgba(79,211,160,.14); color: #4fd3a0; font-style: normal; transition: background .6s ease, color .6s ease; }
.ad-gr li.no { color: #f2c4c8; } .ad-gr li.no i { background: rgba(224,112,122,.16); color: #f08f98; }
.ad-gr li.no i svg { display: none; } .ad-gr li.no i::after { content: '×'; font: 800 14px/1 'Manrope', sans-serif; }
.ad-acts { display: flex; flex-wrap: wrap; gap: 10px; }
.ad-acts .ad-ghost { display: inline-flex; align-items: center; height: 41px; padding: 0 20px; border-radius: 0; border: 1px solid rgba(255,255,255,.4); background: transparent; color: #fff; cursor: pointer;
  font: 700 10.8px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; transition: background .4s, color .4s; }
.ad-acts .ad-ghost:hover { background: #fff; color: #101827; }
.ad-small { margin: 12px 0 0; color: #8f9aab; font: 400 12.5px/1.6 'Manrope', sans-serif; }

/* lower panels */
.ad-two { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.ad-two + .ad-two { margin-top: 18px; }
.ad-sc, .ad-box { padding: 22px 24px; }
.ad-sc p { margin: 0 0 8px; color: #f2f5f9; font: 500 20px/1.4 'Cormorant Garamond', serif; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; } .ad-sc small { color: #8f9aab; font: 400 12.5px 'Manrope', sans-serif; }
.ad-bull { border-left: 3px solid #4fd3a0; } .ad-bear { border-left: 3px solid #e0707a; }
.ad-tbl { width: 100%; border-collapse: collapse; font: 600 13.5px 'Manrope', sans-serif; color: #c8d0da; }
.ad-tbl th { padding: 0 0 8px; text-align: left; color: #6f7b8c; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-tbl td { padding: 9px 0; border-top: 1px solid rgba(255,255,255,.07); }
.ad-tbl td:first-child { color: #f2f5f9; font-weight: 700; }
.ad-lvt { font-size: 12px; font-weight: 700; } .ad-lvt.resistance { color: #f08f98; } .ad-lvt.support { color: #4fd3a0; }
.ad-rec td:first-child { display: flex; align-items: center; gap: 10px; } .ad-rec .ad-av { width: 26px; height: 26px; font-size: 10px; }
.ad-mini { display: inline-block; width: 70px; height: 5px; margin-right: 10px; border-radius: 3px; background: rgba(255,255,255,.08); vertical-align: middle; overflow: hidden; }
.ad-mini b { display: block; height: 100%; background: #4fd3a0; }
.ad-pend { color: #6f7b8c !important; font-weight: 600 !important; }
.ad-ev { margin: 14px 0 0; color: #8f9aab; font: 400 13px/1.6 'Manrope', sans-serif; } .ad-ev b { color: #c8d0da; }
.ad-inds { display: grid; gap: 2px; }
.ad-ind { display: grid; grid-template-columns: 72px 82px 80px minmax(0, 1fr); align-items: center; gap: 12px; padding: 8px 0; border-top: 1px solid rgba(255,255,255,.07); }
.ad-ind:first-child { border-top: 0; }
.ad-ind b { color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; } .ad-ind em { font-style: normal; color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; }
.ad-ind p { margin: 0; color: #8f9aab; font: 400 12.5px/1.45 'Manrope', sans-serif; }
.ad-tag { justify-self: start; font: 800 9.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-tag.bullish { color: #4fd3a0; } .ad-tag.bearish { color: #f08f98; } .ad-tag.neutral { color: #aab4c3; }
.ad-cal { list-style: none; margin: 0; padding: 0; }
.ad-cal li { display: flex; align-items: center; gap: 14px; padding: 10px 0; border-top: 1px solid rgba(255,255,255,.07); } .ad-cal li:first-child { border-top: 0; }
.ad-cal b { display: block; color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; } .ad-cal small { color: #8f9aab; font: 600 12.5px 'Manrope', sans-serif; }
.ad-imp { flex: none; width: 64px; text-align: center; height: 22px; border-radius: 11px; font: 800 9.5px/22px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.ad-imp.high { background: rgba(224,112,122,.15); color: #f08f98; } .ad-imp.medium { background: rgba(243,212,138,.12); color: #f3d48a; }
.ad-disc { margin-top: 40px !important; color: #6f7b8c; font: 400 12.5px/1.7 'Manrope', sans-serif; }
.ad-toast { position: fixed; left: 50%; bottom: 28px; z-index: 60; max-width: min(520px, 100% - 40px); padding: 14px 20px; border-radius: 8px; background: #1d2736; border: 1px solid rgba(255,255,255,.14); color: #f2f5f9; font: 600 14px/1.5 'Manrope', sans-serif; box-shadow: 0 10px 30px rgba(0,0,0,.4); transform: translate(-50%, 20px); opacity: 0; pointer-events: none; transition: opacity .6s ease, transform .6s ease; }
.ad-toast.show { opacity: 1; transform: translate(-50%, 0); }

.ad-how h2 { margin-bottom: 14px; }
.ad-four { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.ad-four > div { padding: 18px; }
.ad-four h3 { margin: 0 0 6px; color: #f2f5f9; font: 700 14.5px 'Manrope', sans-serif; }
.ad-four p { margin: 0; color: #aab4c3; font: 400 13px/1.6 'Manrope', sans-serif; }
.ad-rules { margin-top: 36px; } .ad-rules b { color: #f2f5f9; }
.ad-todo { margin: 12px 0 0; }


/* pricing pop-up over the blurred page, cards in the membership format (home page "Choose Your Plan") */
.ad-pay { position: fixed; left: 0; top: 0; right: 0; bottom: 0; z-index: 80; display: flex; align-items: center; justify-content: center; padding: 24px; box-sizing: border-box; overflow-y: auto;
  background: rgba(4,8,14,.55); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); opacity: 0; transition: opacity .7s ease; }
.ad-pay[hidden] { display: none; } .ad-pay.on { opacity: 1; }
.ad-payin { position: relative; width: min(1000px, 100%); margin: auto; padding: 44px 40px 34px; box-sizing: border-box; background: #000; border: 1px solid rgba(255,255,255,.1);
  box-shadow: 0 30px 80px rgba(0,0,0,.6); transform: translateY(14px); transition: transform .8s cubic-bezier(.2,.8,.2,1); }
.ad-pay.on .ad-payin { transform: none; }
.ad-payx { position: absolute; top: 14px; right: 16px; z-index: 3; width: 36px; height: 36px; border: 0; border-radius: 50%; background: rgba(255,255,255,.07); color: #c8d0da; font: 400 22px/1 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease; }
.ad-payx:hover { background: rgba(255,255,255,.16); }
.ad-payin.mp { --mp-card: #161b27; --mp-text: #f0f2f8; --mp-text2: #9aa0b8; --mp-muted: #C48870; --mp-accent: #C48870; --mp-line: rgba(255,255,255,.07);
  --basic: #8a92a8; --bronze: #c8924a; --silver: #b0bcd0; --gold: #d4a83c; --mp-head: 'Cormorant Garamond', Georgia, serif; --mp-body: 'Montserrat', 'Manrope', sans-serif; color: var(--mp-text); font-family: var(--mp-body); }
.mp-head { text-align: center; margin-bottom: 30px; }
.mp-eyebrow { font-size: 10px; font-weight: 600; letter-spacing: .25em; text-transform: uppercase; color: var(--mp-accent); margin-bottom: 14px; }
.ad .ad-payin .mp-title { margin: 0 0 14px; font-family: var(--mp-head); font-size: clamp(28px, 4vw, 44px); font-weight: 500; line-height: 1.15; color: var(--mp-text); }
.mp-sub { font-size: 11px; font-weight: 500; letter-spacing: .18em; text-transform: uppercase; color: var(--mp-muted); }
.mp-track { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; align-items: stretch; text-align: left; }
.mp-card { position: relative; display: flex; flex-direction: column; background: var(--mp-card); border: 1px solid rgba(255,255,255,.05); padding: 28px 28px 32px; overflow: hidden; transition: transform .3s, box-shadow .3s, border-color .3s; }
.mp-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px; }
.mp-bronze::before { background: linear-gradient(90deg, transparent, var(--bronze), transparent); }
.mp-silver::before { background: linear-gradient(90deg, transparent, var(--silver), transparent); }
.mp-gold::before { background: linear-gradient(90deg, transparent, var(--gold), transparent); }
.mp-card::after { content: ''; position: absolute; top: -80px; left: 50%; transform: translateX(-50%); width: 200px; height: 200px; border-radius: 50%; filter: blur(70px); opacity: .1; pointer-events: none; }
.mp-bronze::after { background: var(--bronze); } .mp-silver::after { background: var(--silver); } .mp-gold::after { background: var(--gold); }
@media (hover: hover) {
  .mp-bronze:hover { border-color: rgba(200,146,74,.4); box-shadow: 0 24px 60px rgba(200,146,74,.1); }
  .mp-silver:hover { border-color: rgba(176,188,208,.4); box-shadow: 0 24px 60px rgba(176,188,208,.1); }
  .mp-gold:hover { border-color: rgba(212,168,60,.45); box-shadow: 0 24px 60px rgba(212,168,60,.12); }
}
.mp-badge { position: absolute; top: 0; right: 24px; z-index: 2; font-size: 8px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: #0e1018; background: var(--gold);
  padding: 6px 7px 18px; writing-mode: vertical-lr; -webkit-clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 85%, 0 100%); clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 85%, 0 100%); line-height: 1; }
.mp-tier { font-family: var(--mp-head); font-size: 26px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; text-align: center; height: 46px; display: flex; align-items: center; justify-content: center; }
.mp-bronze .mp-tier { color: var(--bronze); } .mp-silver .mp-tier { color: var(--silver); } .mp-gold .mp-tier { color: var(--gold); }
.mp-price { height: 80px; display: flex; align-items: center; justify-content: center; gap: 2px; }
.mp-dollar { font-family: var(--mp-head); font-size: 20px; color: var(--mp-text2); align-self: flex-start; margin-top: 10px; }
.mp-amt { font-family: var(--mp-head); font-size: 60px; font-weight: 300; letter-spacing: -.03em; line-height: 1; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }
.mp-per { font-size: 13px; color: #9ba0a8; align-self: flex-end; margin-bottom: 12px; }
.mp-billed { height: 32px; display: flex; align-items: center; justify-content: center; font-size: 11px; color: #9ba0a8; text-align: center; }
.mp-div { height: 1px; background: var(--mp-line); margin: 16px 0 20px; }
.mp-feats { list-style: none; display: flex; flex-direction: column; gap: 14px; flex: 1; margin: 0 0 32px; padding: 0; }
.mp-feat { display: flex; align-items: center; gap: 12px; font-size: 11.5px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: #d3d6db; }
.mp-feat.off { color: #5d626a; }
.mp-ic { width: 18px; flex: none; font-size: 13px; }
.mp-feat.off .mp-ic { font-size: 10px; color: #5d626a !important; }
.mp-bronze .mp-ic { color: var(--bronze); } .mp-silver .mp-ic { color: var(--silver); } .mp-gold .mp-ic { color: var(--gold); }
.mp-cta { display: block; width: 100%; margin-top: auto; padding: 14px 20px; border: 0; border-radius: 0; text-align: center; background: #f0f2f8; color: #0e1018; font: 700 11px var(--mp-body); letter-spacing: .18em; text-transform: uppercase; cursor: pointer; outline-offset: -5px; transition: background-color .28s, color .28s; }
.mp-bronze .mp-cta { outline: 1px solid var(--bronze); } .mp-silver .mp-cta { outline: 1px solid var(--silver); } .mp-gold .mp-cta { outline: 1px solid var(--gold); }
.mp-bronze .mp-cta:hover { background: var(--bronze); } .mp-silver .mp-cta:hover { background: var(--silver); } .mp-gold .mp-cta:hover { background: var(--gold); }
.mp-ref { text-align: center; margin-top: 28px; font-size: 12px; font-weight: 500; letter-spacing: .06em; color: var(--mp-text2); line-height: 1.6; }
html.light .ad-pay { background: rgba(242,240,234,.55); }
html.light .ad-payin { background: #f7f5f0; border-color: #e2ded4; box-shadow: 0 30px 80px rgba(0,0,0,.18); }   /* like the home page: ivory around, cards stay black */
html.light .ad-payin.mp { --mp-card: #0d1017; }
html.light .ad .ad-payin .mp-title { color: #15191f; } html.light .mp-ref { color: #5c6168; }
html.light .mp-card { border-color: rgba(0,0,0,.6); box-shadow: 0 18px 40px rgba(20,24,34,.18); }
html.light .ad-payx { background: #e9e6df; color: #15191f; }
@media (max-width: 860px) { .mp-track { grid-template-columns: 1fr; max-width: 400px; margin: 0 auto; } .ad-payin { padding: 40px 18px 26px; } .ad-pay { align-items: flex-start; padding: 14px; }
  .mp-card { padding: 24px 20px 28px; } .mp-tier { font-size: 22px; } .mp-amt { font-size: 52px; } .mp-feat { font-size: 11px; } }

/* chart, verdict and the six AI answers: navy panels, as on Checkout and Contact (dark mode; light mode keeps white panels) */
.ad-chart.pg-panel, .ad-verdict.pg-panel, .ad-ais.pg-panel { background: radial-gradient(60% 80% at 80% 10%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }
.ad-verdict .ad-lv { background: rgba(255,255,255,.07); } .ad-verdict .ad-lv div { background: rgba(255,255,255,.035); }
.ad-chart .ad-svgbox { background: rgba(0,0,0,.32); }
html.light .ad-chart.pg-panel, html.light .ad-verdict.pg-panel, html.light .ad-ais.pg-panel { background: #fff; border-color: #ece8df; }
html.light .ad-verdict .ad-lv { background: #ece8df; } html.light .ad-verdict .ad-lv div { background: #f7f5f0; }
html.light .ad-chart .ad-svgbox { background: #fbfaf7; }

/* light */
html.light .ad h2, html.light .ad-ch b, html.light .ad-who b, html.light .ad-lv b, html.light .ad-tx b, html.light .ad-rg b, html.light .ad-out b, html.light .ad-entry b,
html.light .ad-tbl td:first-child, html.light .ad-ind b, html.light .ad-ind em, html.light .ad-cal b, html.light .ad-sc p { color: #15191f; }
html.light .ad-sample { color: #9a7220; }
html.light .ad-askbar { background: #fff; border-color: #d4cfc4; box-shadow: 0 6px 18px rgba(0,0,0,.06); } html.light .ad-sym input { color: #15191f; } html.light .ad-askbar:focus-within { border-color: #a07a1c; }
html.light .ad-acts .ad-ghost { border-color: #15191f; color: #15191f; } html.light .ad-acts .ad-ghost:hover { background: #15191f; color: #fff; }
html.light .ad-drop { border-color: #d6d1c6; color: #8a909a; } html.light .ad-drop b { color: #4a515c; } html.light .ad-drop u { color: #15191f; }
html.light .ad-drop:hover, html.light .ad-svgbox.over .ad-drop { border-color: #a07a1c; background: #fbf6e7; color: #8a6d1c; }
html.light .ad-status.idle { background: #eeece6; } html.light .ad-status.idle em { color: #5d6470; } html.light .ad-status.idle i { background: #8a909a; }
html.light .ad-chips, html.light .ad-seg { background: #fff; border-color: #d4cfc4; box-shadow: 0 6px 18px rgba(0,0,0,.06); } html.light .ad-chip, html.light .ad-seg button { color: #4a515c; }
html.light .tg-ind { background: #15191f; }
html.light #adTf { background: none; box-shadow: none; } html.light #adTf button { background: #fff; border-color: #d4cfc4; color: #4a515c; } html.light #adTf button.on { background: #15191f; border-color: #15191f; color: #fff; } html.light .ad-chip.on-ind, html.light .ad-seg button.on-ind { color: #fff; }
html.light .ad-side { background: #fff; border-color: #d4cfc4; box-shadow: none; } html.light .ad-side button { color: #4a515c; } html.light .ad-side button.on { color: #fff; }
html.light .ad-four h3, html.light .ad-rules b, html.light .ad-ev b { color: #15191f; } html.light .ad-four p { color: #4a515c; }
html.light .ad-side button.on[data-s=buy] { background: #0f7a55; } html.light .ad-side button.on[data-s=sell] { background: #b2434f; } html.light .ad-side button.on[data-s=none] { background: #8a6d1c; }
html.light .ad-svgbox { background: #fbfaf7; border: 1px solid #ece8df; }
html.light .ad-grid { stroke: rgba(0,0,0,.06); } html.light .ad-ax { fill: #8a909a; }
html.light .ad-up { fill: #1f9d6b; stroke: #1f9d6b; } html.light .ad-dn { fill: #d0505c; stroke: #d0505c; }
html.light .ad-e50 { stroke: #2f6fe0; } html.light .ad-e200 { stroke: #8a5cd6; }
html.light .ad-le line { stroke: #15191f; } html.light .ad-le rect { fill: #15191f; } html.light .ad-le text { fill: #fff; }
html.light .ad-ls line { stroke: #d0505c; } html.light .ad-ls rect { fill: #d0505c; } html.light .ad-ls text { fill: #fff; }
html.light .ad-lt line { stroke: #1f9d6b; } html.light .ad-lt rect { fill: #1f9d6b; } html.light .ad-lt text { fill: #fff; }
html.light .ad-zone { fill: rgba(212,168,60,.14); } html.light .ad-last { fill: #a07a1c; }
html.light .ad-leg { color: #5d6470; } html.light .ad-leg .l50 { color: #2f6fe0; } html.light .ad-leg .l200 { color: #8a5cd6; } html.light .ad-leg .lEn { color: #15191f; }
html.light .ad-leg .lSl { color: #d0505c; } html.light .ad-leg .lTp { color: #1f9d6b; }
html.light .ad-big { color: #0f7a55; } html.light .ad-big.sell { color: #b2434f; } html.light .ad-big.wait { color: #a07a1c; }
html.light .ad-count, html.light .ad-why, html.light .ad-gr li { color: #2b313c; }
html.light .ad-tx, html.light .ad-lvl, html.light .ad-tbl { color: #4a515c; }
html.light .ad-lvl b { color: #15191f; } html.light .ad-ai.pend .ad-who b { color: #4a515c; }
html.light .ad-lean i { background: linear-gradient(90deg, #d0505c, #d7d3ca 42%, #d7d3ca 58%, #1f9d6b); }
html.light .ad-lean b { border-color: #fff; background: #15191f; }
html.light .ad-lv { background: #ece8df; } html.light .ad-lv div { background: #f7f5f0; }
html.light .ad-lv b.ad-grn { color: #0f7a55; } html.light .ad-lv b.ad-red { color: #b2434f; }
html.light .ad-ai { border-color: #f0ece4; } html.light .ad-tbl td, html.light .ad-ind, html.light .ad-cal li { border-color: #f0ece4; }
html.light .ad-av { background: #e6e9ee; color: #15191f; } html.light .ad-av-dosh { background: linear-gradient(180deg, #ffd76a, #d4a83c); color: #1a1407; }
html.light .ad-av-dash { background: #2f6fe0; color: #fff; } html.light .ad-av-dasha { background: #0f7a55; color: #fff; } html.light .ad-av-dusti { background: #8a5cd6; color: #fff; }
html.light .ad-av-pa, html.light .ad-av-pb { background: none; border-color: #c9c3b6; color: #8a909a; }
html.light .ad-vd.buy { background: #e3f4ec; color: #0f7a55; } html.light .ad-vd.sell { background: #fbe7e9; color: #b2434f; } html.light .ad-vd.wait { background: #f8f0da; color: #8a6d1c; }
html.light .ad-pl { border-color: #ece8df; }
html.light .ad-acc input { background: #fff; border-color: #ddd8ce; color: #15191f; }
html.light .ad-out div { background: #f7f5f0; }
html.light .ad-badge { background: #e3f4ec; color: #0f7a55; } html.light .ad-badge.block { background: #fbe7e9; color: #b2434f; }
html.light .ad-gr li i { background: #e3f4ec; color: #0f7a55; } html.light .ad-gr li.no { color: #8f2f39; } html.light .ad-gr li.no i { background: #fbe7e9; color: #b2434f; }
html.light .ad-wait { background: #fbf6e7; border-color: #efe1b5; } html.light .ad-wait b { color: #8a6d1c; } html.light .ad-wait p { color: #4a515c; }
html.light .ad-status { background: #e3f4ec; } html.light .ad-status em { color: #0f7a55; } html.light .ad-status i { background: #1f9d6b; }
html.light .ad-status.busy { background: #f8f0da; } html.light .ad-status.busy em { color: #8a6d1c; } html.light .ad-status.busy i { background: #a07a1c; }
html.light .ad-fetch { color: #8a6d1c; }
html.light .ad-mini { background: #ece8df; } html.light .ad-mini b { background: #1f9d6b; }
html.light .ad-lvt.resistance, html.light .ad-tag.bearish { color: #b2434f; } html.light .ad-lvt.support, html.light .ad-tag.bullish { color: #0f7a55; }
html.light .ad-imp.high { background: #fbe7e9; color: #b2434f; } html.light .ad-imp.medium { background: #f8f0da; color: #8a6d1c; }
html.light .ad-bull { border-left-color: #1f9d6b; } html.light .ad-bear { border-left-color: #d0505c; }
html.light .ad-toast { background: #15191f; }

/* phone */
@media (max-width: 1240px) { .ad-askbar { margin-left: 0; } }
@media (max-width: 1000px) {
  .ad-four { grid-template-columns: 1fr 1fr; gap: 10px; }
  .ad-top, .ad-plan, .ad-two { grid-template-columns: 1fr; }
  .ad-pl { border-right: 0; border-bottom: 1px solid rgba(255,255,255,.08); }
  html.light .ad-pl { border-bottom-color: #ece8df; }
  .ad-ai summary { grid-template-columns: minmax(0, 1fr) auto 18px; gap: 10px 14px; padding: 14px 18px; }
  .ad-ai summary .ad-lean { grid-column: 1 / -1; grid-row: 2; }
  .ad-ai summary .ad-lvl { grid-column: 1 / -1; grid-row: 3; white-space: normal; }
  .ad-why { padding: 0 18px 16px; }
  .ad-sh { display: block; } .ad-sh p { margin-top: 6px; text-align: left; }
}
@media (max-width: 600px) {
  .ad .ad-w { width: calc(100% - 28px); }
  .ad-askbar { width: 100%; }
  .ad-chips { display: flex; flex-wrap: nowrap; width: 100%; box-sizing: border-box; overflow-x: auto; scrollbar-width: none; -webkit-overflow-scrolling: touch; } .ad-chips::-webkit-scrollbar { display: none; } .ad-chip { flex: 1 0 auto; min-width: 0; padding: 7px 12px; }
  .ad-side button { padding: 0 8px; font-size: 13px; }
  .ad-four { grid-template-columns: 1fr; }
  .ad-svg { display: none !important; } .ad-svgP { display: block !important; }
  .ad-ch { flex-wrap: wrap; } .ad-status { white-space: nowrap; }
  .ad-ai summary .ad-lvl { margin-top: 4px; }
  .ad-leg em { margin-left: 0; width: 100%; }
  .ad-big { font-size: 46px; }
  .ad-pl, .ad-pr { padding: 22px 18px; }
  .ad-ind { grid-template-columns: 64px 72px minmax(0, 1fr); } .ad-ind p { grid-column: 1 / -1; }
  .ad-sec { margin-top: 44px; }
  .ad-acts .ad-go, .ad-acts .ad-ghost { flex: 1 1 100%; justify-content: center; }
}
'''

JS = r'''
(() => {
  const D = __DATA__, $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString('en-AU', { maximumFractionDigits: 0 });
  const money = n => 'US$' + n.toLocaleString('en-AU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const leanPct = l => (50 + l * 46).toFixed(1) + '%';
  const VD = { buy: 'Buy', sell: 'Sell', wait: 'Wait' };
  let toastT;
  const toast = m => { let t = document.querySelector('.ad-toast'); if (!t) { t = document.createElement('div'); t.className = 'ad-toast'; document.body.appendChild(t); }
    t.textContent = m; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), 3800); };

  /* the six AI rows */
  const CHEV = '<svg class="ad-chev" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg>';
  $('adAis').innerHTML = D.ais.map(a => {
    const lv = a.e ? `Entry <b>${fmt(a.e)}</b> · Stop <b>${fmt(a.s)}</b> · Target <b>${fmt(a.t)}</b>` : 'No trade: waits for a break';
    const rec = a.rec ? `Gold record: ${a.rec[1]}% hit target 1 over ${a.rec[0]} checks (sample).` : 'Not connected yet. Shown so you can see where a partner AI would sit.';
    return `<details class="ad-ai${a.k === 'pa' || a.k === 'pb' ? ' pend' : ''}" data-k="${a.k}"><summary>
      <div class="ad-who"><span class="ad-av ad-av-${a.k}">${a.av}</span><div><b>${a.n}</b><small>${a.b}</small></div></div>
      <div class="ad-lean"><i></i><b style="left:${leanPct(a.lean)}"></b><span>Sell</span><span>Wait</span><span>Buy</span></div>
      <span class="ad-vd ${a.v}">${VD[a.v]}</span><span class="ad-lvl">${lv}</span>${CHEV}</summary>
      <div class="ad-why">${a.why}<small>${rec}</small></div></details>`;
  }).join('');
  const avg = D.ais.reduce((s, a) => s + a.lean, 0) / D.ais.length;
  $('adMark').style.left = leanPct(avg);

  /* chart lines follow the plan */
  const place = (k, p) => document.querySelectorAll(`#adBox g[data-l="${k}"]`).forEach(g => {
    const h = +g.ownerSVGElement.dataset.h; g.setAttribute('transform', `translate(0 ${(8 + (D.y1 - p) / (D.y1 - D.y0) * (h - 16)).toFixed(1)})`); });

  /* the plan */
  const P = { buy: { e: 3679, sl: [3630, 3676, 3658], tp: [3684, 3760, 3711] }, sell: { e: 3679, sl: [3682, 3730, 3699], tp: [3600, 3676, 3646] } };
  let side = 'buy';
  const setRange = (el, r) => { el.min = r[0]; el.max = r[1]; el.step = 1; el.value = r[2]; };
  const loadSide = s => { side = s; $('adPlanSec').querySelector('.ad-plan').classList.toggle('none', s === 'none');
    if (s !== 'none') { setRange($('adSl'), P[s].sl); setRange($('adTp'), P[s].tp); }
    document.querySelectorAll('.ad-le, .ad-ls, .ad-lt').forEach(g => g.style.opacity = s === 'none' ? 0 : 1);
    calc(); };
  const NEWS_MIN = 160, TODAY = -0.4;   // sample: next high-impact news in 160 minutes; today's P/L -0.4%
  function calc() {
    if (side === 'none') return;
    const e = P[side].e, sl = +$('adSl').value, tp = +$('adTp').value, rk = +$('adRk').value;
    const acc = Math.max(0, +$('adAcc').value || 0);
    const perLot = Math.abs(e - sl) * 100;                       // gold: 100 oz a lot
    const budget = acc * Math.min(rk, 2) / 100;
    const lots = Math.floor(budget / perLot / 0.01 + 1e-9) * 0.01;
    const risk = lots * perLot, win = lots * Math.abs(tp - e) * 100, rr = Math.abs(tp - e) / Math.abs(e - sl);
    $('adSlV').textContent = fmt(sl) + ' · $' + Math.abs(e - sl) + '/oz'; $('adTpV').textContent = fmt(tp) + ' · $' + Math.abs(tp - e) + '/oz';
    $('adRkV').textContent = rk.toFixed(2).replace(/0$/, '') + '%' + (rk > 2 ? ' (cap 2%)' : '');
    $('oLots').textContent = lots ? lots.toFixed(2) + ' lots' : '—'; $('oRisk').textContent = money(risk); $('oWin').textContent = money(win);
    $('oRR').textContent = rr.toFixed(2).replace(/\.?0+$/, '') + ' : 1';
    const G = [
      [true, side === 'buy' ? 'Stop is below the entry' : 'Stop is above the entry'],
      [true, side === 'buy' ? 'Target is above the entry' : 'Target is below the entry'],
      [rr >= 1.5, rr >= 1.5 ? 'Reward to risk is at least 1.5 : 1' : `Reward to risk is ${rr.toFixed(2)} : 1. The minimum is 1.5 : 1`],
      [rk <= 2, rk <= 2 ? `Risk is ${rk}% of the account. The cap is 2%` : `${rk}% is above the 2% cap per trade`],
      [lots >= 0.01, lots >= 0.01 ? `Size ${lots.toFixed(2)} lots, rounded down` : 'The stop is too far for this account, even at 0.01 lots'],
      [NEWS_MIN > 60, `No high-impact news in the next 60 minutes (US inflation in 2 days)`],
      [TODAY > -3, `Today's result ${TODAY}%. The daily loss limit is 3%`],
      [true, 'Practice account. Real money stays off until you switch it on']
    ];
    $('adGr').innerHTML = G.map(([ok, t]) => `<li class="${ok ? '' : 'no'}"><i>${ok ? D.tick : ''}</i>${t}</li>`).join('');
    const pass = G.every(g => g[0]);
    $('adBadge').textContent = pass ? 'PASS' : 'BLOCK'; $('adBadge').classList.toggle('block', !pass); $('adSend').disabled = !pass;
    place('En', e); place('Sl', sl); place('Tp', tp);
  }
  ['input', 'change'].forEach(ev => { ['adSl', 'adTp', 'adRk', 'adAcc'].forEach(id => $(id).addEventListener(ev, calc)); });
  document.querySelectorAll('#adSide button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('#adSide button').forEach(x => x.classList.toggle('on', x === b)); loadSide(b.dataset.s); }));
  $('adSend').addEventListener('click', () => toast('Sample only. Practice trading opens once your broker account is linked.'));
  $('adSave').addEventListener('click', () => toast('Saved to your journal (sample). You\'ll see how it played out in your scorecard.'));

  /* market, timeframe and the Ask Dusti run */
  const TF = { '15m': '15 minutes', '1H': '1 hour', '4H': '4 hours', '1D': '1 day' };
  let market = 'XAUUSD', tf = '1H', busy = false;
  const KNOWN = ['XAUUSD', 'EURUSD', 'AUDUSD', 'GBPUSD', 'USDJPY', 'USDCAD', 'USDCHF', 'NZDUSD', 'NAS100'];
  const ALIAS = { GOLD: 'XAUUSD', XAU: 'XAUUSD', NASDAQ: 'NAS100', US100: 'NAS100', USTEC: 'NAS100' };
  const norm = v => { const k = (v || '').toUpperCase().split('.')[0].replace(/[^A-Z0-9]/g, ''); return ALIAS[k] || k; };
  const markChip = m => document.querySelectorAll('#adMk .ad-chip').forEach(x => x.classList.toggle('on', x.dataset.m === m));
  document.querySelectorAll('#adMk .ad-chip').forEach(b => b.addEventListener('click', () => {
    market = b.dataset.m; $('adSymIn').value = market; markChip(market); }));
  $('adSymIn').addEventListener('input', () => { market = norm($('adSymIn').value); markChip(market); });
  $('adForm').addEventListener('submit', e => { e.preventDefault(); run('fetch'); });
  /* drag and drop, or browse for, your own chart image */
  const box = $('adBox');
  const useFile = f => { if (!f) return; if (!/^image\/(png|jpeg|webp)$/.test(f.type)) return toast('Please use a PNG, JPG or WebP chart image.');
    if (f.size > 5 * 1024 * 1024) return toast('That image is over 5 MB. Please use a smaller one.');
    const r = new FileReader(); r.onload = () => { $('adImg').src = r.result; run('upload'); }; r.readAsDataURL(f); };
  ['dragenter', 'dragover'].forEach(ev => box.addEventListener(ev, e => { e.preventDefault(); box.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => box.addEventListener(ev, e => { e.preventDefault(); box.classList.remove('over'); }));
  box.addEventListener('drop', e => useFile(e.dataTransfer.files[0]));
  $('adFile').addEventListener('change', e => useFile(e.target.files[0]));
  document.querySelectorAll('#adTf button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('#adTf button').forEach(x => x.classList.toggle('on', x === b)); tf = b.dataset.tf; }));
  const status = (t, on) => { $('adStatus').classList.toggle('busy', on); $('adStatus').querySelector('em').textContent = t; };
  /* the pricing pop-up: shown until the member has the add-on; checkout brings them back here and the ask runs */
  const subscribed = () => { try { return !!sessionStorage.getItem('dosh-askdusti'); } catch (e) { return false; } };
  const pay = $('adPay');
  const openPay = src => {
    if (src === 'upload') try { sessionStorage.setItem('dosh-askdusti-img', $('adImg').src); } catch (e) {}   /* too big to keep: they drop it again */
    pay.dataset.src = src; pay.hidden = false; requestAnimationFrame(() => requestAnimationFrame(() => pay.classList.add('on')));
    document.documentElement.style.overflow = 'hidden'; setTimeout(() => pay.querySelector('.mp-gold .mp-cta').focus({ preventScroll: true }), 400);
  };
  const closePay = () => { pay.classList.remove('on'); document.documentElement.style.overflow = ''; setTimeout(() => { pay.hidden = true; }, 700); };
  $('adPayX').addEventListener('click', closePay);
  pay.addEventListener('click', e => { if (e.target === pay) closePay(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !pay.hidden) closePay(); });
  pay.querySelectorAll('[data-tier]').forEach(b => b.addEventListener('click', () => {
    const back = 'ask-dusti.html?resume=1&m=' + encodeURIComponent(market) + '&tf=' + encodeURIComponent(tf) + '&src=' + (pay.dataset.src || 'fetch');
    location.href = 'checkout.html?addon=askdusti&tier=' + b.dataset.tier + '&back=' + encodeURIComponent(back);
  }));

  function run(src) {
    if (busy) return;
    if (src === 'fetch') {
      market = norm($('adSymIn').value);
      if (!market) { $('adSymIn').focus(); return toast('Type a symbol first, like XAUUSD or EURUSD.'); }
      if (!KNOWN.includes(market)) return toast(`We don't cover ${market} yet. Try gold, the main currency pairs or the Nasdaq 100.`);
      if (!subscribed()) return openPay(src);
      if (market !== 'XAUUSD' || tf !== '1H') toast('In this preview Dusti\'s sample is gold on the 1-hour chart. Live markets arrive with the server.');
      box.classList.remove('has-img');
    } else { if (!subscribed()) return openPay(src); toast('In this preview the AI answers are the gold sample. Real readings of your chart arrive with the server.'); }
    busy = true; $('adGo').disabled = true;
    box.querySelector('.ad-fetch em').textContent = src === 'fetch' ? 'Dusti is fetching the chart…' : 'Reading your chart…';
    $('adTfl').textContent = TF['1H'];
    const rows = [...document.querySelectorAll('.ad-ai')];
    rows.forEach(r => { r.open = false; r.classList.add('wait-in'); const v = r.querySelector('.ad-vd'); v.dataset.v = v.className; v.className = 'ad-vd reading'; v.textContent = 'Reading'; r.querySelector('.ad-lean b').style.left = '50%'; });
    $('adMark').style.left = '50%'; $('adBig').className = 'ad-big wait'; $('adBig').textContent = '…'; $('adCount').textContent = 'Waiting for the AIs';
    $('adBox').classList.add('loading'); status(src === 'fetch' ? 'Fetching the chart…' : 'Reading your chart…', true);
    if (innerWidth < 1000) $('adBox').scrollIntoView({ behavior: 'smooth', block: 'center' });
    $('adStatus').classList.remove('idle');
    setTimeout(() => { $('adBox').classList.remove('loading'); $('adBox').classList.add('has-chart'); if (src === 'upload') $('adBox').classList.add('has-img'); status('Sending to 6 AIs…', true); }, 1400);
    D.ais.forEach((a, i) => setTimeout(() => {
      const r = rows[i], v = r.querySelector('.ad-vd'); r.classList.remove('wait-in');
      v.className = 'ad-vd ' + a.v; v.textContent = VD[a.v]; r.querySelector('.ad-lean b').style.left = leanPct(a.lean);
      status(`${i + 1} of 6 AIs done…`, true);
    }, 2100 + i * 650));
    setTimeout(() => {
      $('adMark').style.left = leanPct(avg); $('adBig').className = 'ad-big'; $('adBig').textContent = 'Buy';
      $('adCount').textContent = '4 of 6 AIs lean buy · 1 waits · 1 sells';
      const t = new Date(); status('Read by 6 AIs · ' + t.toLocaleTimeString('en-AU', { hour: 'numeric', minute: '2-digit' }), false);
      busy = false; $('adGo').disabled = false;
    }, 2100 + 6 * 650 + 300);
  }

  /* market picks and timeframe: the highlight glides to the one you point at, and back to the chosen one */
  document.querySelectorAll('#adMk').forEach(bar => {
    const btns = [...bar.querySelectorAll('button')]; const ind = document.createElement('span'); ind.className = 'tg-ind'; ind.setAttribute('aria-hidden', 'true'); bar.prepend(ind);
    const to = b => { if (!b) { ind.style.width = '0px'; btns.forEach(x => x.classList.remove('on-ind')); return; }
      ind.style.left = b.offsetLeft + 'px'; ind.style.top = b.offsetTop + 'px'; ind.style.bottom = 'auto'; ind.style.height = b.offsetHeight + 'px'; ind.style.width = b.offsetWidth + 'px'; btns.forEach(x => x.classList.toggle('on-ind', x === b)); };
    const cur = () => bar.querySelector('.on');
    btns.forEach(b => { b.addEventListener('mouseenter', () => to(b)); b.addEventListener('focus', () => to(b)); b.addEventListener('click', () => setTimeout(() => to(cur()), 0)); });
    bar.addEventListener('mouseleave', () => to(cur()));
    const isOn = c => /(^| )on( |$)/.test(c || '');
    new MutationObserver(ms => { if (ms.some(m => m.target !== bar && isOn(m.target.className) !== isOn(m.oldValue))) to(cur()); }).observe(bar, { subtree: true, attributes: true, attributeFilter: ['class'], attributeOldValue: true });
    const go = () => { ind.style.transition = 'none'; to(cur()); ind.offsetWidth; ind.style.transition = ''; };
    go(); addEventListener('resize', go); if (document.fonts) document.fonts.ready.then(go);
  });

  /* back from checkout: put the request back and run it */
  (() => { let q; try { q = new URLSearchParams(location.search); } catch (e) { return; }
    if (!q.get('resume') || !subscribed()) return;
    const m = norm(q.get('m')); if (KNOWN.includes(m)) { market = m; $('adSymIn').value = m; markChip(m); }
    const t = q.get('tf'); const tb = document.querySelector(`#adTf button[data-tf="${t}"]`); if (tb) tb.click();
    try { history.replaceState(null, '', location.pathname); } catch (e) {}
    let src = q.get('src') === 'upload' ? 'upload' : 'fetch';
    if (src === 'upload') { let img = null; try { img = sessionStorage.getItem('dosh-askdusti-img'); sessionStorage.removeItem('dosh-askdusti-img'); } catch (e) {}
      if (img) $('adImg').src = img; else { src = 'fetch'; toast('Welcome back. Please drop your chart again, it was too large to keep while you paid.'); return; } }
    setTimeout(() => { toast('Welcome back. Dusti is running your request.'); run(src); }, 700);
  })();

  /* go */
  loadSide('buy');
})();
'''

def build(dest=None):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>Ask Dusti — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Ask Dusti: name a market, Dusti fetches the live chart and six AIs read it side by side. You decide, and your limits check every trade.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    data = {'ais': AIS, 'y0': Y0, 'y1': Y1, 'tick': TICK}
    js = JS.replace('__DATA__', json.dumps(data, separators=(',', ':')))
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{BASE_CSS}{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / 'ask-dusti.html'
    out.write_text(t); print('wrote', out, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else None)
