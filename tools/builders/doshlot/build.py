"""Build doshlot.html: DoshLot, a free weekly prediction game for members (mock-up, 2 Dec).
Pick the 7 currency pairs (of 35) that rise the most this week and the top 3 stocks (of 21).
Layout follows the Powerball entry page Dusty shared: week bar with "select no. of games",
a ticket that slides to the next one when it's full, rows of all tickets before entering,
the last 5 weeks of results, prize divisions and a leaderboard.
Same page format as the Contact / FAQ pages (doshcoin.html template, black page, slate panels, 992px).
Usage: python3 build.py [output path]"""
import pathlib, re, sys, json
from collections import Counter

SITE = pathlib.Path('/home/claude/dosh-capital/site')
PAGES = pathlib.Path('/home/claude/work/pages/build.py').read_text()
BASE_CSS = re.search(r"BASE_CSS = r'''(.*?)'''", PAGES, re.S).group(1)
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'

# 1-28 are every pairing of the 8 major currencies; 29-35 are USD against other currencies.
PAIRS = ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CHF', 'AUD/USD', 'NZD/USD', 'USD/CAD', 'EUR/GBP', 'EUR/JPY', 'EUR/CHF',
         'EUR/AUD', 'EUR/NZD', 'EUR/CAD', 'GBP/JPY', 'GBP/CHF', 'GBP/AUD', 'GBP/NZD', 'GBP/CAD', 'AUD/JPY', 'AUD/NZD',
         'AUD/CAD', 'AUD/CHF', 'NZD/JPY', 'NZD/CAD', 'NZD/CHF', 'CAD/JPY', 'CAD/CHF', 'CHF/JPY', 'USD/SGD', 'USD/MXN',
         'USD/ZAR', 'USD/NOK', 'USD/SEK', 'USD/CNH', 'USD/PLN']
# last week's move, sample figures
PCT = [-0.42, 0.18, 1.10, 0.35, 0.52, 0.47, -0.21, -0.61, 1.62, -0.08,
       -0.96, -0.88, 0.21, 2.31, 0.83, -0.33, -0.27, 0.95, 1.98, 0.06,
       -0.71, 0.88, 1.85, -0.75, 0.81, 1.40, 0.58, 0.74, 0.12, -0.54,
       1.21, 0.31, 0.27, 0.09, -0.18]
STOCKS = [('AAPL', 'Apple', 1.9), ('MSFT', 'Microsoft', 0.8), ('NVDA', 'Nvidia', 6.8), ('AMZN', 'Amazon', 2.4),
          ('GOOGL', 'Alphabet', -0.6), ('META', 'Meta', 3.1), ('TSLA', 'Tesla', -4.2), ('NFLX', 'Netflix', 1.2),
          ('AMD', 'AMD', 4.9), ('JPM', 'JPMorgan', 0.4), ('BHP', 'BHP', -1.3), ('CBA', 'CommBank', 0.9),
          ('CSL', 'CSL', -2.1), ('WES', 'Wesfarmers', 1.1), ('NAB', 'NAB', 0.3), ('FMG', 'Fortescue', -3.4),
          ('RIO', 'Rio Tinto', -0.9), ('XRO', 'Xero', 5.6), ('WDS', 'Woodside', 0.7), ('WTC', 'WiseTech', 2.8), ('TLS', 'Telstra', 0.6)]

# the last 5 weeks: (week, dates, top 7 pairs in finishing order, top 3 stocks) -- sample figures
HISTORY = [(48, '23–27 Nov', [14, 19, 23, 9, 26, 31, 3], [3, 18, 9]),
           (47, '16–20 Nov', [14, 9, 3, 19, 15, 1, 26], [18, 6, 3]),
           (46, '9–13 Nov', [16, 14, 2, 18, 15, 17, 19], [4, 3, 20]),
           (45, '2–6 Nov', [9, 14, 3, 26, 23, 28, 19], [3, 9, 1]),
           (44, '26–30 Oct', [11, 12, 1, 9, 13, 10, 14], [12, 18, 2])]
# prize divisions: (match, last week's winners) -- sample figures
DIVS = [('7 pairs + 3 stocks', 'Jackpot 1', 0), ('7 pairs + 2 stocks', 'Jackpot 2', 0), ('7 pairs + 1 stock', 'Jackpot 3', 0),
        ('7 pairs', '', 0), ('6 pairs + 1 or more stocks', '', 2), ('6 pairs', '', 5),
        ('5 pairs + 1 or more stocks', '', 31), ('4 pairs + 1 or more stocks', '', 164), ('3 pairs + 2 or more stocks', '', 297)]
# season leaderboard: (code, tier, points, weeks played, best week, move) -- member codes only, sample
LEADERS = [('D203', 'Gold', 312, 9, 71, 1), ('D115', 'Silver', 298, 9, 64, -1), ('D311', 'Bronze', 287, 8, 68, 3),
           ('D207', 'Gold', 264, 9, 57, 0), ('D104', 'Silver', 251, 7, 62, 2), ('D118', 'Bronze', 240, 9, 49, -2),
           ('D226', 'Gold', 233, 6, 66, 1)]

def pct(v): return f'<b class="{"up" if v >= 0 else "dn"}">{"+" if v >= 0 else "−"}{abs(v):.2f}%</b>'

def strength():
    """Count how often each currency was the stronger (first) or weaker (second) side of a top-7 pair."""
    c = Counter()
    for _, _, top, _ in HISTORY:
        for n in top:
            a, b = PAIRS[n - 1].split('/'); c[a] += 1; c[b] -= 1
    best, worst = max(c, key=c.get), min(c, key=c.get)
    freq = Counter(n for _, _, top, _ in HISTORY for n in top).most_common(1)[0]
    return best, worst, freq

def main():
    pairs = ''.join(f'<button type="button" class="dl-it" data-k="p{i + 1}"><i>{i + 1}</i><span>{p}</span>{pct(PCT[i])}</button>' for i, p in enumerate(PAIRS))
    stocks = ''.join(f'<button type="button" class="dl-it" data-k="s{i + 1}"><i>{i + 1}</i><span>{t}<small>{n}</small></span>{pct(v)}</button>' for i, (t, n, v) in enumerate(STOCKS))
    games = ''.join(f'<option value="{n}"{" selected" if n == 5 else ""}>{n} game{"s" if n > 1 else ""}</option>' for n in range(1, 6))
    hist = ''.join(f'''<div class="dl-hrow{' last' if k == 0 else ''}"><div class="dl-hwk"><b>Week {w}</b><small>{d}</small>{'<em>Last week</em>' if k == 0 else ''}</div>
      <div class="dl-hballs">{''.join(f'<span class="dl-hb"><i>{n}</i><small>{PAIRS[n - 1]}</small></span>' for n in top)}<span class="dl-hgap"></span>{''.join(f'<span class="dl-hb s"><i>{n}</i><small>{STOCKS[n - 1][0]}</small></span>' for n in st)}</div></div>'''
                   for k, (w, d, top, st) in enumerate(HISTORY))
    best, worst, (fn, fc) = strength()
    divs = ''.join(f'<tr><td>{k + 1}</td><td>{m}{f" <em>{j}</em>" if j else ""}</td><td class="pz">To confirm</td><td>{w:,}</td></tr>' for k, (m, j, w) in enumerate(DIVS))
    pod = ''
    for place in (1, 0, 2):   # 2nd, 1st, 3rd
        c, t, p, wk, bw, mv = LEADERS[place]
        pod += f'''<div class="dl-pod p{place + 1}"><span class="dl-medal">{place + 1}</span><span class="dl-av t-{t.lower()}">{c}</span>
          <b>{p} pts</b><small>{t} · {wk} weeks · best {bw}</small></div>'''
    mv = lambda m: f'<span class="mv up">▲{m}</span>' if m > 0 else f'<span class="mv dn">▼{-m}</span>' if m < 0 else '<span class="mv">–</span>'
    rest = ''.join(f'<li><em>{k + 4}</em><span class="dl-av sm t-{t.lower()}">{c[1:]}</span><span class="nm">{c}<small>{t} · best week {bw}</small></span>{mv(m)}<b>{p} pts</b></li>'
                   for k, (c, t, p, wk, bw, m) in enumerate(LEADERS[3:]))
    return f'''<main class="pg dl">
  <section class="pg-head pg-w">
    <span class="pg-eyebrow">Members’ game · Free to play</span>
    <h1>DoshLot</h1>
    <p class="pg-lead">Pick the 7 currency pairs you think will rise the most this week, plus the 3 stocks that will top the 21. Points every week, a leaderboard all season, three jackpots, and prizes from DoshCapital.</p>
  </section>

  <section class="pg-w dl-week pg-panel">
    <div><small>This week</small><b>Week <span id="dlWk">50</span> · <span id="dlDates">7–11 Dec</span></b></div>
    <div><small>Entries close</small><b id="dlClose">Monday 12:00 pm</b><em id="dlCount"></em></div>
    <div><small>Results</small><b id="dlRes">Saturday</b></div>
    <div><small>Select no. of games</small><label class="dl-sel"><select id="dlGames" aria-label="Number of games">{games}</select></label></div>
  </section>

  <section class="pg-w dl-play">
    <aside class="dl-list dl-lp"><div class="dl-h"><h2>Currency pairs</h2><span>1–35</span></div>
      <div class="dl-sw"><div class="pg-panel dl-scroll" id="dlListP">{pairs}</div></div></aside>
    <div class="dl-mid">
      <div class="dl-h dl-tnav"><button type="button" class="dl-arr" data-go="-1" aria-label="Previous ticket">‹</button><h2 id="dlTTitle">Ticket 1 of 5</h2><button type="button" class="dl-arr" data-go="1" aria-label="Next ticket">›</button></div>
      <div class="dl-car" id="dlCar"><div class="dl-ctrack" id="dlTrack"></div></div>
    </div>
    <aside class="dl-list dl-ls"><div class="dl-h"><h2>Stocks</h2><span>1–21</span></div>
      <div class="dl-sw"><div class="pg-panel dl-scroll" id="dlListS">{stocks}</div></div></aside>
    <p class="pg-note dl-lnote">Moves shown are last week’s, sample figures. Tap a name to add it to the ticket, or tap the numbers.</p>
  </section>

  <section class="pg-w dl-hist">
    <div class="dl-h"><h2>The last 5 weeks</h2><span>Top 7 pairs and top 3 stocks · sample figures</span></div>
    <div class="pg-panel dl-hpanel">{hist}</div>
    <p class="dl-sig"><span>Last 5 weeks:</span> strongest currency <b>{best}</b> · weakest <b>{worst}</b> · <b>{PAIRS[fn - 1]}</b> in the top 7 in <b>{fc} of 5</b> weeks. <small>Information from past results, not advice.</small></p>
  </section>

  <section class="pg-w dl-how">
    <h2>How points work</h2>
    <div class="dl-three">
      <div class="pg-panel"><span class="dl-ball p">7</span><h3>Currency pairs</h3><p>Each of your pairs that finishes in the week’s top 7 scores <b>10 points</b>. Top 14 scores <b>3 points</b>.</p></div>
      <div class="pg-panel"><span class="dl-ball s">3</span><h3>The stocks</h3><p>Each of your stocks that finishes in the week’s top 3 scores <b>10 points</b>. Top 6 scores <b>3 points</b>.</p></div>
      <div class="pg-panel"><span class="dl-ball w">100</span><h3>Win the week</h3><p>Your best ticket counts. Most points wins the week and climbs the season leaderboard. A perfect 100 earns the <b>Perfect Week</b> badge.</p></div>
    </div>
  </section>

  <section class="pg-w dl-prizes">
    <div class="dl-h"><h2>Prizes</h2><span>Last week’s winners · sample figures · {TODO('Prizes to confirm')}</span></div>
    <div class="pg-panel dl-tbl"><table><thead><tr><th>Div</th><th>Match</th><th>Prize</th><th>Winners</th></tr></thead><tbody>{divs}</tbody></table></div>
    <p class="pg-note">Plus the week’s points winner. Prizes are paid by DoshCapital. Nobody pays to play.</p>
  </section>

  <section class="pg-w dl-lead">
    <div class="dl-h"><h2>Season leaderboard</h2><span>Member codes only · sample figures</span></div>
    <div class="pg-panel dl-lbp">
      <div class="dl-podium">{pod}</div>
      <ol class="dl-lbl">{rest}</ol>
    </div>
  </section>

  <section class="pg-w dl-rules">
    <p class="pg-note"><b>The rules in short.</b> Free to enter for members, no purchase needed. Up to 5 tickets per member each week. A pair’s move is its percentage change as quoted (for example, EUR/USD up means the euro rose against the US dollar) from Monday’s open to Friday’s close. A stock’s move is Monday’s open to Friday’s close on its own exchange. Prices from {TODO('price source to confirm')}. Ties are decided by the higher combined move of the tied tickets’ stocks, then the earliest entry. DoshCapital staff and the AI crew can’t enter. DoshLot is a game of skill based on real market moves. It isn’t gambling, and nothing here is financial advice. {TODO('Draft rules: our lawyer will review them, AutoFill, and the prize terms, before launch')}</p>
  </section>
</main>'''

CSS = r'''
.dl, .dl * { font-variant-numeric: lining-nums; }
.dl .pg-head { margin-bottom: 26px; }
.dl h2 { margin: 0; color: #f2f5f9; font: 700 17px 'Manrope', sans-serif; letter-spacing: -.01em; }
.dl-h { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin: 0 0 12px; }
.dl-h span { color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.dl b.up { color: #5fd39a; } .dl b.dn { color: #ff8a7a; }
@keyframes dlIn { from { opacity: 0; transform: scale(.7); } to { opacity: 1; transform: none; } }

/* week: four boxes */
.dl-week { display: grid; grid-template-columns: repeat(4, 1fr); padding: 0; margin-bottom: 34px; }
.dl-week > div { padding: 16px 20px; border-left: 1px solid rgba(255,255,255,.1); }
.dl-week > div:first-child { border-left: 0; }
.dl-week small { display: block; margin-bottom: 6px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.dl-week b { color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.dl-week em { display: block; margin-top: 3px; color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; font-style: normal; }
.dl-week .dl-sel select { height: 34px; width: 100%; min-width: 0; margin-top: -4px; font-size: 14px; }
html.light .dl-week b { color: #15191f; } html.light .dl-week small { color: #5d6470; } html.light .dl-week em { color: #9a7220; }
html.light .dl-week > div { border-left-color: #ece8df; }
/* old week bar */
.dl-bar { padding: 18px 22px; margin-bottom: 30px; }
.dl-bar1 { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; padding-bottom: 14px; border-bottom: 1px solid rgba(255,255,255,.1); }
.dl .dl-wk { font: 500 30px/1 'Cormorant Garamond', serif; letter-spacing: 0; }
.dl-wk b { font-weight: 600; }
.dl-dates { color: #f2f5f9; font: 700 16px 'Manrope', sans-serif; }
.dl-bar2 { display: flex; align-items: center; gap: 28px; flex-wrap: wrap; padding-top: 14px; }
.dl-sel { display: flex; align-items: center; gap: 12px; color: #aab4c3; font: 700 13px 'Manrope', sans-serif; }
.dl-sel select { height: 40px; min-width: 130px; padding: 0 36px 0 14px; border: 1px solid rgba(255,255,255,.2); border-radius: 6px; background: rgba(0,0,0,.25) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5l5 5 5-5' fill='none' stroke='%238ec5ff' stroke-width='1.8'/%3E%3C/svg%3E") no-repeat right 13px center; color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; -webkit-appearance: none; appearance: none; cursor: pointer; transition: border-color .4s ease; }
.dl-sel select:hover, .dl-sel select:focus { border-color: #8ec5ff; outline: none; }
.dl-sel select option { color: #15191f; }
.dl-close { display: flex; align-items: baseline; gap: 8px; color: #8f9aab; font: 600 13px 'Manrope', sans-serif; }
.dl-close b { color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; }
.dl-close em { color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; font-style: normal; }

/* three columns: pairs | ticket | stocks */
.dl-play { display: grid; grid-template-columns: 270px minmax(0, 1fr) 270px; grid-template-areas: "p t s" "n n n"; gap: 0 22px; align-items: stretch; }
.dl-lp { grid-area: p; } .dl-mid { grid-area: t; min-width: 0; } .dl-ls { grid-area: s; } .dl-lnote { grid-area: n; margin: 8px 0 22px; } .dl-acts { grid-area: g; }
.dl-list { display: flex; flex-direction: column; min-height: 440px; }
.dl-sw { position: relative; flex: 1; }
.dl-scroll { position: absolute; inset: 0; overflow-y: auto; padding: 6px; scrollbar-width: thin; scrollbar-color: rgba(255,255,255,.2) transparent; }
.dl-it { display: flex; align-items: center; gap: 10px; width: 100%; padding: 10px 8px; border: 0; border-radius: 6px; background: none; color: #f2f5f9; text-align: left; font: 700 13.5px 'Manrope', sans-serif; cursor: pointer; transition: background .45s ease; }
.dl-it:hover { background: rgba(255,255,255,.07); }
.dl-it i { flex: none; display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; border: 1.5px solid rgba(255,255,255,.28); font: 700 11.5px 'Manrope', sans-serif; font-style: normal; transition: background .45s ease, border-color .45s ease, color .45s ease; }
.dl-it span { flex: 1; min-width: 0; line-height: 1.15; } .dl-it span small { display: block; margin-top: -1px; line-height: 1.1; color: #8f9aab; font: 500 11px 'Manrope', sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.dl-it b { font: 700 12.5px 'Manrope', sans-serif; }
.dl-it.on { background: rgba(201,209,220,.12); } .dl-it.on i { background: #cfd6df; border-color: #cfd6df; color: #0f1724; }
#dlListS .dl-it.on { background: rgba(212,168,60,.13); } #dlListS .dl-it.on i { background: #d4a83c; border-color: #d4a83c; color: #1a1206; }

/* ticket carousel */
.dl-mid { display: flex; flex-direction: column; }
.dl-tnav { justify-content: center; align-items: center; gap: 14px; }
.dl-arr { width: 30px; height: 30px; border: 1px solid rgba(255,255,255,.2); border-radius: 50%; background: none; color: #f2f5f9; font: 400 20px/1 'Manrope', sans-serif; cursor: pointer; transition: opacity .4s ease, background .4s ease; }
.dl-arr:hover { background: rgba(255,255,255,.08); } .dl-arr:disabled { opacity: .25; cursor: default; }
.dl-car { flex: 1; overflow: hidden; border-radius: 10px; }
.dl-ctrack { display: flex; height: 100%; transition: transform .7s cubic-bezier(.22,.8,.3,1); }
.dl-t { flex: 0 0 100%; min-width: 0; overflow: hidden; box-sizing: border-box; display: flex; flex-direction: column; border-radius: 10px; border: 1px solid rgba(212,168,60,.5); background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); }
.dl-t.full { border-color: rgba(95,211,154,.5); }
.dl-th { display: flex; align-items: center; justify-content: center; gap: 6px; padding: 18px 16px 6px; }
.dl-cnt { padding: 4px 10px; border-radius: 999px; background: rgba(0,0,0,.22); color: #aab4c3; font: 700 11.5px 'Manrope', sans-serif; transition: background .5s ease, color .5s ease; }
.dl-cnt.full { background: rgba(212,168,60,.18); color: #e8c46a; }
.dl-in { flex: 1; display: grid; justify-content: center; align-content: center; gap: 24px; padding: 14px 16px 24px; }
.dl-lab { margin: 0 0 12px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.dl-grid { display: grid; grid-template-columns: repeat(7, 40px); gap: 11px 10px; }
.dl-n { position: relative; width: 40px; height: 40px; padding: 0; border-radius: 50%; border: 1.5px solid rgba(255,255,255,.28); background: rgba(0,0,0,.16); color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease, border-color .4s ease, color .4s ease, opacity .4s ease; }
.dl-n:hover { border-color: rgba(255,255,255,.6); }
.dl-n.on { background: #cfd6df; border-color: #cfd6df; color: #0f1724; }
.dl-grid.s .dl-n.on { background: #d4a83c; border-color: #d4a83c; color: #1a1206; }
.dl-n:disabled { opacity: .35; cursor: default; }
.dl-n::after { content: attr(data-tip); position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translate(-50%, 4px); padding: 4px 8px; border-radius: 6px; background: #0b0f15; color: #f2f5f9; font: 700 11.5px 'Manrope', sans-serif; white-space: nowrap; opacity: 0; pointer-events: none; transition: opacity .3s ease, transform .3s ease; z-index: 2; }
@media (hover: hover) { .dl-n:hover::after { opacity: 1; transform: translate(-50%, 0); } }
.dl-tfoot { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid rgba(255,255,255,.1); }
.dl-tfoot button { display: flex; align-items: center; justify-content: center; gap: 8px; height: 50px; border: 0; background: none; color: #aab4c3; font: 700 13.5px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease, color .4s ease; }
.dl-tfoot button + button { border-left: 1px solid rgba(255,255,255,.1); }
.dl-tfoot button:hover { background: rgba(255,255,255,.05); color: #f2f5f9; }
.dl-tfoot.one { grid-template-columns: 1fr; } .dl-tfoot button:disabled { opacity: .35; cursor: default; background: none; }
.dl-tfoot .dl-af { color: #8ec5ff; } .dl-tfoot .dl-af:hover { color: #b9dcff; }
.dl-tfoot svg { width: 15px; height: 15px; }
.dl-t:first-child .dl-tfoot button:first-child { border-bottom-left-radius: 10px; }

/* ticket circles only: a rounded, 3D look (the last 5 weeks stay flat) */
.dl .dl-n.on, .dl .dl-row i:not(.s):not(.e) { background: radial-gradient(circle at 34% 28%, #f6f8fa 0%, #dce2e9 30%, #b3bdca 70%, #929dad 100%); border-color: #b3bdca; color: #0f1724; box-shadow: inset 0 -2px 3px rgba(15,23,36,.18), 0 2px 4px rgba(0,0,0,.35); }
.dl .dl-grid.s .dl-n.on, .dl .dl-row i.s { background: radial-gradient(circle at 34% 28%, #fff3c4 0%, #f5c542 38%, #d4a83c 72%, #a87a22 100%); border-color: #d4a83c; color: #1a1206; box-shadow: inset 0 -2px 3px rgba(90,60,10,.25), 0 2px 4px rgba(0,0,0,.35); }
html.light .dl .dl-n.on, html.light .dl .dl-row i:not(.s):not(.e) { background: radial-gradient(circle at 34% 28%, #fbfcfd 0%, #e2e7ed 30%, #bcc5d1 70%, #9da8b7 100%); border-color: #bcc5d1; box-shadow: inset 0 -2px 3px rgba(15,23,36,.12), 0 2px 4px rgba(15,23,36,.16); }
html.light .dl .dl-grid.s .dl-n.on, html.light .dl .dl-row i.s { box-shadow: inset 0 -2px 3px rgba(90,60,10,.2), 0 2px 4px rgba(15,23,36,.16); }
/* the last slide: all tickets in rows, then enter */
.dl-rev .dl-rin { flex: 1; display: flex; flex-direction: column; justify-content: center; padding: 8px 10px 18px; }
.dl-rev .dl-rows { border-radius: 8px; background: rgba(0,0,0,.18); padding: 4px 0; margin-bottom: 18px; }
html.light .dl-rev .dl-rows { background: #f7f5f0; }
.dl-rev .pg-note { margin: 10px 0 0; text-align: center; }
/* your tickets: one row each */
.dl-acts { padding-top: 26px; }
.dl-afall { border: 0; background: none; color: #8ec5ff; font: 700 12.5px 'Manrope', sans-serif; cursor: pointer; }
.dl-afall:disabled { opacity: .35; cursor: default; }
.dl-rows { padding: 4px 0; }
.dl-row { display: flex; align-items: center; gap: 4px; width: 100%; padding: 10px 8px; border: 0; background: none; color: #f2f5f9; cursor: pointer; transition: background .45s ease; }
.dl-row + .dl-row { border-top: 1px solid rgba(255,255,255,.08); }
.dl-row:hover { background: rgba(255,255,255,.04); }
.dl-row.cur { background: rgba(212,168,60,.08); }
.dl-row > em { width: 20px; flex: none; color: #8f9aab; font: 800 13px 'Manrope', sans-serif; font-style: normal; text-align: left; }
.dl-row.cur > em { color: #d4a83c; }
.dl-row i { display: grid; place-items: center; width: 27px; height: 27px; border-radius: 50%; background: #cfd6df; border-color: #cfd6df; color: #0f1724; border: 0; font: 800 11.5px 'Manrope', sans-serif; font-style: normal; animation: dlIn .45s ease both; }
.dl-row i.s { background: #d4a83c; color: #1a1206; }
.dl-row i.gap { margin-left: 8px; }
.dl-row i.e { background: none; border: 1.5px solid rgba(255,255,255,.2); color: transparent; animation: none; box-shadow: none; }
.dl-row .ok { margin-left: auto; padding-left: 4px; color: #5fd39a; font: 800 15px 'Manrope', sans-serif; }
.dl-submit { margin-top: 14px; }
.dl-go { width: 100%; height: 48px; border: 0; border-radius: 6px; background: rgba(255,255,255,.1); color: #8f9aab; font: 800 15px 'Manrope', sans-serif; cursor: default; transition: background .5s ease, color .5s ease; }
.dl-go:not(:disabled) { background: #fff; color: #0f1724; cursor: pointer; }
.dl-go.sent { background: #2f7a55; color: #fff; }

/* last 5 weeks */
.dl-hist { margin-top: 56px; }
.dl-hpanel { padding: 6px 0; }
.dl-hrow { display: flex; align-items: center; gap: 18px; padding: 12px 20px; }
.dl-hrow + .dl-hrow { border-top: 1px solid rgba(255,255,255,.08); }
.dl-hrow.last { background: rgba(201,209,220,.06); }
.dl-hwk { width: 104px; flex: none; }
.dl-hwk b { display: block; color: #f2f5f9; font: 800 14px 'Manrope', sans-serif; }
.dl-hwk small { color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.dl-hwk em { display: block; margin-top: 3px; color: #c9d1dc; font: 700 10.5px 'Manrope', sans-serif; font-style: normal; letter-spacing: .1em; text-transform: uppercase; }
.dl-hballs { display: flex; align-items: flex-start; gap: 6px; flex: 1; }
.dl-hb { display: flex; flex-direction: column; align-items: center; gap: 5px; width: 58px; }
.dl-hb i { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 50%; background: #cfd6df; border-color: #cfd6df; color: #0f1724; font: 800 13px 'Manrope', sans-serif; font-style: normal; }
.dl-hb.s i { background: #d4a83c; color: #1a1206; }
.dl-hb small { color: #aab4c3; font: 700 10px 'Manrope', sans-serif; white-space: nowrap; }
.dl-hgap { width: 10px; }
.dl-sig { margin: 12px 0 0; color: #aab4c3; font: 500 13.5px/1.6 'Manrope', sans-serif; }
.dl-sig span { color: #8f9aab; } .dl-sig b { color: #f2f5f9; } .dl-sig small { color: #8f9aab; font-size: 12px; }

/* how points work */
.dl-how { margin-top: 56px; }
.dl-how > h2 { margin-bottom: 14px; }
.dl-three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.dl-three > div { padding: 20px; }
.dl-three h3 { margin: 14px 0 6px; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.dl-three p { margin: 0; color: #aab4c3; font: 400 14px/1.6 'Manrope', sans-serif; }
.dl-three p b { color: #f2f5f9; }
.dl-ball { display: grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; font: 800 14px 'Manrope', sans-serif; }
.dl-ball.p { background: #cfd6df; border-color: #cfd6df; color: #0f1724; } .dl-ball.s { background: #d4a83c; color: #1a1206; } .dl-ball.w { background: #fff; color: #0f1724; }

/* prizes */
.dl-prizes { margin-top: 56px; }
.dl-tbl { padding: 0; overflow: hidden; }
.dl-tbl table { width: 100%; border-collapse: collapse; font: 600 14px 'Manrope', sans-serif; color: #f2f5f9; }
.dl-tbl th { padding: 14px 20px; background: rgba(0,0,0,.2); color: #aab4c3; font: 800 12.5px 'Manrope', sans-serif; text-align: left; }
.dl-tbl td { padding: 14px 20px; border-top: 1px solid rgba(255,255,255,.08); }
.dl-tbl th:nth-child(n+3), .dl-tbl td:nth-child(n+3) { text-align: right; }
.dl-tbl td:first-child { width: 40px; color: #8f9aab; font-weight: 800; }
.dl-tbl td em { margin-left: 8px; padding: 3px 9px; border-radius: 999px; background: rgba(212,168,60,.18); color: #e8c46a; font: 800 10.5px 'Manrope', sans-serif; font-style: normal; letter-spacing: .08em; text-transform: uppercase; }
.dl-tbl td.pz { color: #8f9aab; font-weight: 500; white-space: nowrap; }
.dl-tbl tbody tr:nth-child(-n+3) td:first-child { color: #d4a83c; }
.dl-prizes .pg-note { margin-top: 10px; }

/* leaderboard */
.dl-lead { margin-top: 56px; }
.dl-lbp { padding: 26px 24px 10px; }
.dl-podium { display: grid; grid-template-columns: 1fr 1.15fr 1fr; align-items: end; gap: 14px; max-width: 620px; margin: 0 auto 18px; }
.dl-pod { position: relative; display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 22px 12px 18px; border-radius: 10px; background: rgba(0,0,0,.2); text-align: center; }
.dl-pod.p1 { padding-top: 30px; padding-bottom: 26px; background: linear-gradient(180deg, rgba(212,168,60,.22), rgba(212,168,60,.05)); border: 1px solid rgba(212,168,60,.4); }
.dl-pod.p2 { border: 1px solid rgba(200,208,220,.25); } .dl-pod.p3 { border: 1px solid rgba(205,127,50,.3); }
.dl-medal { position: absolute; top: -14px; left: 50%; transform: translateX(-50%); display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; font: 800 13px 'Manrope', sans-serif; color: #1a1206; background: #d4a83c; box-shadow: 0 4px 12px rgba(0,0,0,.35); }
.dl-pod.p2 .dl-medal { background: #c8d0dc; } .dl-pod.p3 .dl-medal { background: #cd7f32; }
.dl-av { display: grid; place-items: center; width: 58px; height: 58px; border-radius: 50%; color: #0f1724; font: 800 13px 'Manrope', sans-serif; }
.dl-pod.p1 .dl-av { width: 70px; height: 70px; font-size: 15px; }
.dl-av.t-gold { background: linear-gradient(135deg, #f1d27a, #b8862a); } .dl-av.t-silver { background: linear-gradient(135deg, #eef2f7, #9aa6b6); } .dl-av.t-bronze { background: linear-gradient(135deg, #e6a66a, #9a5a24); }
.dl-pod b { color: #f2f5f9; font: 800 17px 'Manrope', sans-serif; }
.dl-pod.p1 b { font-size: 20px; color: #e8c46a; }
.dl-pod small { color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; }
.dl-lbl { list-style: none; margin: 0; padding: 0; }
.dl-lbl li { display: flex; align-items: center; gap: 12px; padding: 12px 4px; border-top: 1px solid rgba(255,255,255,.08); color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; }
.dl-lbl li em { width: 22px; color: #8f9aab; font: 800 13px 'Manrope', sans-serif; font-style: normal; text-align: center; }
.dl-av.sm { width: 34px; height: 34px; font-size: 11px; }
.dl-lbl .nm { flex: 1; } .dl-lbl .nm small { display: block; color: #8f9aab; font: 500 11.5px 'Manrope', sans-serif; }
.dl-lbl .mv { width: 40px; color: #8f9aab; font: 700 12px 'Manrope', sans-serif; text-align: right; }
.dl-lbl .mv.up { color: #5fd39a; } .dl-lbl .mv.dn { color: #ff8a7a; }
.dl-lbl b { width: 70px; text-align: right; font: 800 14px 'Manrope', sans-serif; }

.dl-rules { margin-top: 30px; }
.dl-rules .pg-note { max-width: 860px; line-height: 1.7; }
.dl-rules b { color: #dfe5ee; }
.dl-toast { position: fixed; left: 50%; bottom: 28px; z-index: 9999; transform: translate(-50%, 20px); padding: 12px 18px; border-radius: 8px; background: #fff; color: #0f1724; font: 700 14px 'Manrope', sans-serif; box-shadow: 0 10px 30px rgba(0,0,0,.35); opacity: 0; pointer-events: none; transition: opacity .45s ease, transform .45s ease; }
.dl-toast.on { opacity: 1; transform: translate(-50%, 0); }

/* light */
html.light .dl h2, html.light .dl-dates, html.light .dl-close b, html.light .dl-it, html.light .dl-n, html.light .dl-arr, html.light .dl-row, html.light .dl-hwk b, html.light .dl-sig b, html.light .dl-three h3, html.light .dl-three p b, html.light .dl-tbl table, html.light .dl-pod b, html.light .dl-lbl li, html.light .dl-rules b, html.light .dl-sel select { color: #15191f; }
html.light .dl-bar1, html.light .dl-tfoot, html.light .dl-tfoot button + button { border-color: #ece8df; }
html.light .dl-sel, html.light .dl-close, html.light .dl-three p, html.light .dl-sig, html.light .dl-hb small { color: #4a515c; }
html.light .dl-h span, html.light .dl-lab, html.light .dl-it span small, html.light .dl-hwk small, html.light .dl-sig span, html.light .dl-sig small, html.light .dl-row > em, html.light .dl-pod small, html.light .dl-lbl .nm small, html.light .dl-lbl li em, html.light .dl-tbl td.pz, html.light .dl-tbl td:first-child { color: #5d6470; }
html.light .dl-sel select { background-color: #faf9f6; border-color: #d4cfc4; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5l5 5 5-5' fill='none' stroke='%232f6fb0' stroke-width='1.8'/%3E%3C/svg%3E"); }
html.light .dl-close em { color: #9a7220; }
html.light .dl-arr { border-color: #d4cfc4; } html.light .dl-arr:hover { background: #f1efea; }
html.light .dl-t { background: #fff; border-color: rgba(176,130,30,.5); } html.light .dl-t.full { border-color: rgba(31,138,85,.5); }
html.light .dl-cnt { background: #f1efea; color: #4a515c; } html.light .dl-cnt.full { background: rgba(212,168,60,.18); color: #8a6414; }
html.light .dl-n { background: #faf9f6; border-color: #d4cfc4; } html.light .dl-n:hover { border-color: #8a909a; }
html.light .dl-n.on, html.light .dl-it.on i, html.light .dl-row i, html.light .dl-hb i, html.light .dl-ball.p { background: #d2d8e0; border-color: #d2d8e0; color: #0f1724; box-shadow: none; }
html.light .dl-row i.s, html.light .dl-hb.s i, html.light #dlListS .dl-it.on i { background: #d4a83c; border-color: #d4a83c; color: #1a1206; box-shadow: none; }
html.light .dl-row i.e { background: none; border-color: #d4cfc4; box-shadow: none; }
html.light .dl-it:hover, html.light .dl-row:hover { background: #f4f2ed; }
html.light .dl-it.on { background: rgba(110,122,140,.1); } html.light #dlListS .dl-it.on { background: rgba(212,168,60,.12); }
html.light .dl-it i { border-color: #d4cfc4; }
html.light .dl-scroll { scrollbar-color: #d4cfc4 transparent; }
html.light .dl-tfoot button { color: #4a515c; } html.light .dl-tfoot button:hover { background: #f7f5f0; color: #15191f; }
html.light .dl-tfoot .dl-af, html.light .dl-afall { color: #2f6fb0; }
html.light .dl-row + .dl-row, html.light .dl-hrow + .dl-hrow, html.light .dl-tbl td, html.light .dl-lbl li { border-color: #ece8df; }
html.light .dl-row.cur { background: rgba(212,168,60,.1); }
html.light .dl-go { background: #efece6; color: #8a909a; } html.light .dl-go:not(:disabled) { background: #15191f; color: #fff; } html.light .dl-go.sent { background: #2f7a55; color: #fff; }
html.light .dl-hrow.last { background: rgba(110,122,140,.07); } html.light .dl-hwk em { color: #5d6470; }
html.light .dl b.up, html.light .dl-lbl .mv.up { color: #1f8a55; } html.light .dl b.dn, html.light .dl-lbl .mv.dn { color: #c8452f; }
html.light .dl-ball.w { background: #15191f; color: #fff; }
html.light .dl-tbl th { background: #f6f4ef; color: #4a515c; }
html.light .dl-tbl td em { color: #8a6414; }
html.light .dl-pod { background: #faf9f6; } html.light .dl-pod.p1 { background: linear-gradient(180deg, rgba(212,168,60,.2), rgba(212,168,60,.04)); } html.light .dl-pod.p1 b { color: #8a6414; }
html.light .dl-toast { background: #15191f; color: #fff; }

/* phone */
@media (max-width: 760px) {
  .dl-bar { padding: 16px; }
  .dl .dl-wk { font-size: 26px; }
  .dl-bar2 { gap: 12px 20px; }
  .dl-sel { width: 100%; justify-content: space-between; }
  .dl-sel select { min-width: 150px; }
  .dl-week { grid-template-columns: 1fr 1fr; margin-bottom: 26px; }
  .dl-week > div { padding: 12px 14px; }
  .dl-week > div:nth-child(3) { border-left: 0; }
  .dl-week > div:nth-child(n+3) { border-top: 1px solid rgba(255,255,255,.1); }
  html.light .dl-week > div:nth-child(n+3) { border-top-color: #ece8df; }
  .dl-week .dl-sel { width: auto; }
  .dl-hist .dl-h, .dl-prizes .dl-h, .dl-lead .dl-h { flex-direction: column; align-items: flex-start; gap: 4px; }
  .dl-play { grid-template-columns: 1fr 1fr; grid-template-areas: "p s" "n n" "t t"; gap: 0 10px; }
  .dl-list { min-height: 0; }
  .dl-list .dl-h { margin-bottom: 8px; }
  .dl-sw { flex: none; height: 300px; }
  .dl-scroll { padding: 3px; }
  .dl-it { gap: 6px; padding: 7px 5px; font-size: 12.5px; letter-spacing: -.01em; }
  .dl-it i { width: 22px; height: 22px; font-size: 10.5px; }
  .dl-it span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .dl-it span small { font-size: 10.5px; }
  .dl-it b { font-size: 11px; }
  .dl-lnote { margin: 10px 0 22px; }
  .dl-in { justify-content: stretch; padding: 8px 12px 12px; }
  .dl-grid { grid-template-columns: repeat(7, 1fr); gap: 7px; }
  .dl-n { width: 100%; height: auto; aspect-ratio: 1; max-width: 44px; justify-self: center; }
  .dl-row { gap: 4px; padding: 9px 10px; }
  .dl-row > em { width: 18px; }
  .dl-row i { width: 25px; height: 25px; font-size: 10.5px; }
  .dl-row i.gap { margin-left: 5px; }
  .dl-row .ok { display: none; }
  .dl-afall { font-size: 12px; }
  .dl-hrow { flex-direction: column; align-items: flex-start; gap: 8px; padding: 12px 14px; }
  .dl-hwk { width: auto; display: flex; align-items: baseline; gap: 8px; } .dl-hwk em { margin: 0; }
  .dl-hballs { gap: 4px; width: 100%; }
  .dl-hb { width: auto; flex: 1; } .dl-hb i { width: 27px; height: 27px; font-size: 11px; }
  .dl-hb small { display: none; }
  .dl-hgap { width: 4px; flex: none; }
  .dl-three { grid-template-columns: 1fr; }
  .dl-tbl th, .dl-tbl td { padding: 12px; font-size: 13px; }
  .dl-tbl td em { display: inline-block; margin: 4px 0 0; }
  .dl-lbp { padding: 26px 12px 6px; }
  .dl-podium { gap: 8px; }
  .dl-pod { padding: 20px 6px 14px; } .dl-pod.p1 { padding: 26px 6px 18px; }
  .dl-av { width: 48px; height: 48px; font-size: 11.5px; } .dl-pod.p1 .dl-av { width: 58px; height: 58px; font-size: 13px; }
  .dl-pod b { font-size: 15px; } .dl-pod.p1 b { font-size: 17px; }
  .dl-pod small { font-size: 10.5px; }
  .dl-lbl .mv { width: 32px; } .dl-lbl b { width: 60px; font-size: 13px; }
  .dl-go { height: 50px; }
}
/* dark mode: the home page hero navy and soft blue glow on the week panel and the ticket (6 Dec) */
.dl-week { background: radial-gradient(60% 120% at 80% 0%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }
.dl-t { background: radial-gradient(60% 55% at 70% 40%, rgba(110,160,220,.14), transparent 70%), #0f1724; }
.dl-tfoot { background: #2a3749; }
html.light .dl-week { background: #fff; } html.light .dl-t { background: #fff; } html.light .dl-tfoot { background: none; }
'''

JS = r'''
(function () {
  const $ = id => document.getElementById(id);
  const PAIRS = __PAIRS__, STOCKS = __STOCKS__, NP = 7, NS = 3, MAXT = 5;
  const BOLT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>';
  const BIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13M10 11v5M14 11v5"/></svg>';
  const isMember = () => { try { return !!window.DOSH_MEMBER || !!sessionStorage.getItem('dosh-member') || /[?&]member\b/.test(location.search); } catch (e) { return !!window.DOSH_MEMBER; } };

  /* this week: entries close Monday 12:00 pm Sydney time, results on Saturday */
  const SYD = 11 * 3600e3;   /* AEDT (summer); the server should use the real Sydney time zone */
  const now = new Date(), syd = new Date(now.getTime() + SYD);
  const mon = new Date(Date.UTC(syd.getUTCFullYear(), syd.getUTCMonth(), syd.getUTCDate() + ((8 - syd.getUTCDay()) % 7 || 7), 12) - SYD);
  const d = (t, o) => new Date(t.getTime() + SYD + o * 864e5);
  const fmt = (t, o) => d(t, o).toLocaleDateString('en-AU', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' }).replace(/,/g, '');
  const dm = (t, o) => d(t, o).toLocaleDateString('en-AU', { day: 'numeric', month: 'short', timeZone: 'UTC' });
  const wk = (() => { const t = d(mon, 0), x = new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), t.getUTCDate())); x.setUTCDate(x.getUTCDate() + 4 - (x.getUTCDay() || 7));
    return Math.ceil(((x - Date.UTC(x.getUTCFullYear(), 0, 1)) / 864e5 + 1) / 7); })();
  $('dlWk').textContent = wk; $('dlDates').textContent = `${d(mon, 0).getUTCDate()}–${dm(mon, 4)}`;
  $('dlClose').textContent = `${fmt(mon, 0)}, 12:00 pm`; $('dlRes').textContent = fmt(mon, 5);
  function tick() { const s = Math.max(0, mon - Date.now()) / 1000, dd = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
    $('dlCount').textContent = s ? `in ${dd ? dd + 'd ' : ''}${h}h ${m}m` : 'Closed'; }
  tick(); setInterval(tick, 30000);

  /* tickets */
  let T, N = 5, cur = 0, advTimer;
  try { const sv = JSON.parse(sessionStorage.getItem('doshlot-v2') || 'null'); if (sv && Array.isArray(sv.T)) { T = sv.T; N = sv.N; } } catch (e) {}
  if (!T) T = [];
  const blank = () => ({ p: [], s: [] });
  function size() { N = Math.min(MAXT, Math.max(1, N)); while (T.length < N) T.push(blank()); T.length = N; if (cur >= N) cur = N - 1; }
  size(); $('dlGames').value = N;
  const save = () => { try { sessionStorage.setItem('doshlot-v2', JSON.stringify({ N, T })); } catch (e) {} };
  const done = t => t.p.length === NP && t.s.length === NS;
  const firstOpen = () => T.findIndex(t => !done(t));

  function ticketHTML(t, k) {
    const g = (n, kind) => Array.from({ length: n }, (_, i) => { const tip = kind === 'p' ? PAIRS[i] : STOCKS[i][0];
      return `<button type="button" class="dl-n" data-n="${kind}${i + 1}" data-tip="${tip}" aria-label="${i + 1}, ${tip}">${i + 1}</button>`; }).join('');
    return `<div class="dl-t" data-t="${k}">
      <div class="dl-th"><span class="dl-cnt" data-c="p"></span><span class="dl-cnt" data-c="s"></span></div>
      <div class="dl-in"><div><p class="dl-lab">Currency pairs · pick 7</p><div class="dl-grid">${g(35, 'p')}</div></div>
        <div><p class="dl-lab">Stocks · pick 3</p><div class="dl-grid s">${g(21, 's')}</div></div></div>
      <div class="dl-tfoot"><button type="button" data-clear>${BIN}Clear</button><button type="button" class="dl-af" data-af>${BOLT}AutoFill</button></div></div>`; }
  const REV = () => `<div class="dl-t dl-rev" data-rev><div class="dl-th"><span class="dl-cnt" id="dlRevCnt"></span></div>
      <div class="dl-rin"><div class="dl-rows" id="dlRows"></div><button type="button" class="dl-go" id="dlGo" disabled>Enter my tickets</button><p class="pg-note" id="dlGoNote"></p></div>
      <div class="dl-tfoot one"><button type="button" class="dl-af" id="dlAfAll">${BOLT}AutoFill remaining tickets</button></div></div>`;
  function build() { $('dlTrack').innerHTML = T.map(ticketHTML).join('') + REV(); T.forEach((_, k) => paint(k)); }
  function paint(k) { const t = T[k], el = $('dlTrack').children[k]; if (!el) return;
    el.querySelectorAll('.dl-n').forEach(b => { const kind = b.dataset.n[0], v = +b.dataset.n.slice(1), arr = kind === 'p' ? t.p : t.s, on = arr.includes(v);
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.disabled = !on && arr.length >= (kind === 'p' ? NP : NS); });
    const cp = el.querySelector('[data-c="p"]'), cs = el.querySelector('[data-c="s"]');
    cp.textContent = `Pairs ${t.p.length}/${NP}`; cp.classList.toggle('full', t.p.length === NP);
    cs.textContent = `Stocks ${t.s.length}/${NS}`; cs.classList.toggle('full', t.s.length === NS);
    el.classList.toggle('full', done(t)); }
  function rows() {
    const b = (arr, cls, n) => [...arr].sort((x, y) => x - y).map((v, j) => `<i class="${cls}${j === 0 && cls === 's' ? ' gap' : ''}" title="${cls ? STOCKS[v - 1][0] : PAIRS[v - 1]}">${v}</i>`).join('')
      + Array(n - arr.length).fill(0).map((_, j) => `<i class="e${cls === 's' && arr.length + j === 0 ? ' gap' : ''}"></i>`).join('');
    $('dlRows').innerHTML = T.map((t, k) => `<button type="button" class="dl-row${k === cur ? ' cur' : ''}" data-row="${k}" aria-label="Ticket ${k + 1}"><em>${k + 1}.</em>${b(t.p, '', NP)}${b(t.s, 's', NS)}${done(t) ? '<span class="ok">✓</span>' : ''}</button>`).join('');
    const all = T.every(done), ready = T.filter(done).length;
    $('dlGo').disabled = !all; $('dlGo').classList.remove('sent');
    $('dlGo').textContent = N > 1 ? `Enter my ${N} tickets` : 'Enter my ticket';
    $('dlGoNote').textContent = all ? 'Members only, free to play. You can change your tickets until entries close.' : 'Fill all your tickets to enter. Members only, free to play.';
    $('dlAfAll').disabled = all; $('dlRevCnt').textContent = `${ready} of ${N} tickets filled`; $('dlRevCnt').classList.toggle('full', all); }
  function lists() { const t = T[cur];
    document.querySelectorAll('#dlListP .dl-it').forEach(b => b.classList.toggle('on', t.p.includes(+b.dataset.k.slice(1))));
    document.querySelectorAll('#dlListS .dl-it').forEach(b => b.classList.toggle('on', t.s.includes(+b.dataset.k.slice(1)))); }
  let view = 0;   /* 0..N-1 = a ticket, N = all tickets */
  function go(k) { view = Math.max(0, Math.min(N, k)); if (view < N) cur = view; $('dlTrack').style.transform = `translateX(${-view * 100}%)`;
    $('dlTTitle').textContent = view === N ? (N > 1 ? `Your ${N} tickets` : 'Your ticket') : `Ticket ${view + 1} of ${N}`;
    document.querySelector('[data-go="-1"]').disabled = view === 0; document.querySelector('[data-go="1"]').disabled = view === N;
    rows(); lists(); }
  function changed(k) { paint(k); rows(); lists(); save(); clearTimeout(advTimer);
    if (done(T[k])) { const nx = firstOpen(); advTimer = setTimeout(() => go(nx > -1 ? nx : N), 700); } }

  function pick(kind, v) { if (view === N) go(firstOpen() > -1 ? firstOpen() : N - 1); const t = T[cur], arr = kind === 'p' ? t.p : t.s, max = kind === 'p' ? NP : NS, i = arr.indexOf(v);
    if (i > -1) arr.splice(i, 1); else if (arr.length < max) arr.push(v); else return toast(kind === 'p' ? '7 pairs picked. Tap one to swap it out.' : '3 stocks picked. Tap one to swap it out.');
    changed(cur); }
  function rnd(arr, n, max) { while (arr.length < n) { const v = 1 + Math.floor(Math.random() * max); if (!arr.includes(v)) arr.push(v); } }
  function autofill(k) { rnd(T[k].p, NP, 35); rnd(T[k].s, NS, 21); }

  $('dlTrack').addEventListener('click', e => {
    const n = e.target.closest('[data-n]'); if (n) return pick(n.dataset.n[0], +n.dataset.n.slice(1));
    if (e.target.closest('[data-clear]')) { T[cur] = blank(); changed(cur); return; }
    if (e.target.closest('[data-af]') && !e.target.closest('#dlAfAll')) { autofill(cur); changed(cur); return; }
    if (e.target.closest('#dlAfAll')) { T.forEach((t, k) => { if (!done(t)) { autofill(k); paint(k); } }); rows(); lists(); save(); toast(`All ${N} tickets filled. Check them, then enter.`); return; }
    const rw = e.target.closest('[data-row]'); if (rw) { clearTimeout(advTimer); go(+rw.dataset.row); return; }
    if (e.target.closest('#dlGo')) enter(); });
  document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => { clearTimeout(advTimer); go(view + +b.dataset.go); }));
  $('dlGames').addEventListener('change', e => { N = +e.target.value; size(); build(); go(firstOpen() > -1 ? firstOpen() : 0); save(); });
  document.querySelectorAll('.dl-scroll').forEach(l => l.addEventListener('click', e => { const it = e.target.closest('.dl-it'); if (it) pick(it.dataset.k[0], +it.dataset.k.slice(1)); }));
  /* swipe between tickets on a phone */
  let x0 = null, y0 = null;
  $('dlCar').addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  $('dlCar').addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { clearTimeout(advTimer); go(view + (dx < 0 ? 1 : -1)); } }, { passive: true });

  function enter() {
    if (!isMember()) { save(); toast('Members only: log in to enter. Your tickets are saved.'); setTimeout(() => { location.href = 'dashboard-app.html'; }, 1500); return; }
    /* the server stores the entry for this week; one entry per member, up to 5 tickets */
    $('dlGo').classList.add('sent'); $('dlGo').textContent = `Entered: ${N} ticket${N > 1 ? 's' : ''} for Week ${wk}`;
    $('dlGoNote').textContent = 'Good luck! Results on ' + fmt(mon, 5) + '. You can change your tickets until entries close.'; }

  let tt; function toast(m) { let el = $('dlToast'); if (!el) { el = document.createElement('div'); el.id = 'dlToast'; el.className = 'dl-toast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
    el.textContent = m; el.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => el.classList.remove('on'), 2600); }
  build(); go(firstOpen() > -1 ? firstOpen() : 0);
})();
'''

def build(dest=None):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>DoshLot — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="DoshLot: a free weekly game for Dosh Capital members. Pick the 7 currency pairs and 3 stocks that rise the most this week.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    js = JS.replace('__PAIRS__', json.dumps(PAIRS)).replace('__STOCKS__', json.dumps([[s[0], s[1]] for s in STOCKS]))
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{BASE_CSS}{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / 'doshlot.html'
    out.write_text(t); print('wrote', out, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else None)
