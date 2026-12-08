"""Build compare.html: "The $1,000 board" (mock-up v3, 4 Dec).
Every Dosh offering side by side on a level playing field: same amount, same period, after fees.
v3: full width like the home hero (1500px max), category colours (pools dark blue, property dark green,
pre-made silver, agents gold), pool returns from How DoshCoin works (51/56/68/50% a year), thinner lines with a
fading area, bars measured against the amount (full bar = +100%), 'For comparison' on top, equal row heights,
labelled pie (members' money / markets traded) instead of the even-split donut.
Real: pool yearly returns (doshcoin.html), 15 pre-made 'since Jan 25' totals and DH04 targets + capital (services.html).
Everything else is sample.  Usage: python3 build.py [output path]"""
import pathlib, re, sys, json, math, random

SITE = pathlib.Path('/home/claude/dosh-capital/site')
PAGES = pathlib.Path('/home/claude/work/pages/build.py').read_text()
BASE_CSS = re.search(r"BASE_CSS = r'''(.*?)'''", PAGES, re.S).group(1)
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'
SVC = (SITE / 'services.html').read_text()
DC = (SITE / 'doshcoin.html').read_text()
N = 23   # months: 1 Jan 2025 -> now (start of Dec 2026)
MONTHS = [f"{m} {y}" for y in ('25', '26') for m in 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()][:N + 1]

def pools():
    """Pool yearly returns from the How DoshCoin works calculator."""
    out = re.findall(r"\{ id: '(D[0-3]00)', who: '([^']*)', ret: (\d+) \}", DC)
    assert len(out) == 4, out
    return [(c, w, int(r)) for c, w, r in out]

def premade():
    """The 15 pre-made portfolios on Services: real 'since Jan 25' returns."""
    fam = {'DB': 'Dosh Bots', 'D1': 'D1 Combo', 'D0': 'D0 Combo', 'DM': 'Markets', 'DP': 'Property'}
    out = []
    for m in re.finditer(r'([A-Z0-9]{2})-(\d{4}) &mdash; Since Jan 25\s*</[^>]+>\s*<[^>]+>\s*[^<]+<[^>]*>\s*<[^>]+>\s*&#x2191; ([\d.]+)%', SVC):
        f, size, pct = m.group(1), int(m.group(2)), float(m.group(3))
        out.append((f, f'{f}-{size}', fam[f], f'{fam[f]} · min. ${size:,}', pct))
    assert len(out) == 15, len(out)
    return out

def dh04():
    out = []
    for m in re.finditer(r"'(DH04\.0\d)': \{ name:'([^']*)', [^}]*?capital:([\d.]+), targetReturn:([\d.]+), exampleReturn:\d+, months:(\d+) \}", SVC):
        out.append((m.group(1), m.group(2), float(m.group(3)), float(m.group(4)), int(m.group(5))))
    assert len(out) == 6, out
    return out

def bridge(rnd, a, b, steps, sigma):
    """Monthly path from value a to value b in `steps` months, with seeded ups and downs."""
    lr = [sigma * rnd.gauss(0, 1) for _ in range(steps)]
    c = (math.log(b / a) - sum(lr)) / steps
    v = [a]
    for x in lr:
        v.append(v[-1] * math.exp(x + c))
    v[-1] = b
    return v

def walk(seed, total, sigma):
    """From 1.0 to 1 + total/100 over the whole period (sample shape, last 12 months a fair share)."""
    if sigma == 0:
        return [round((1 + total / 100) ** (i / N), 5) for i in range(N + 1)]
    for k in range(200):
        v = bridge(random.Random(f'{seed}{k}'), 1.0, 1 + total / 100, N, sigma)
        share = math.log(v[-1] / v[-13]) / math.log(v[-1])
        if .42 <= share <= .62:
            break
    return [round(x, 5) for x in v]

def yearly(seed, r, sigma):
    """Exactly r% over the last 12 months, and the same pace before that (sample shape)."""
    rnd = random.Random(seed)
    mid = (1 + r / 100) ** ((N - 12) / 12)
    v = bridge(rnd, 1.0, mid, N - 12, sigma) + bridge(rnd, mid, mid * (1 + r / 100), 12, sigma)[1:]
    return [round(x, 5) for x in v]

def rows():
    r = []
    add = lambda g, code, name, sub, v, tag='Live', fam='', w=0: r.append(dict(g=g, code=code, name=name, sub=sub, v=v, tag=tag, fam=fam, w=w))
    add('bench', 'BANK', 'Bank savings', 'High-interest savings account', walk('BANK', (1.046 ** (N / 12) - 1) * 100, 0), 'Benchmark')
    add('bench', 'ASX', 'ASX 200', 'Australian shares index', walk('ASX', 18, .035), 'Benchmark')
    for code, who, ret in pools():
        add('pools', code, code, who.split(' · ')[0] if 'Master' in who else f'Pool · {who.split(" · ")[0]}', yearly(code, ret, .04), w=5000)
    sig = {'DB': .05, 'D1': .04, 'D0': .035, 'DM': .03, 'DP': .025}
    share = {'DB': 32, 'D1': 24, 'D0': 18, 'DM': 14, 'DP': 12}    # sample: members' money by family
    for f, code, fam, sub, pct in premade():
        add('made', code, code, sub, walk(code, pct, sig[f]), fam=fam, w=share[f] / 3)
    for code, name, capital, target, months in dh04():
        y = (1 + target / 100) ** (12 / months) - 1
        add('prop', code, f'{code} · {name}', f'Build · target {target:g}% over {months} months · money locked',
            [round((1 + y) ** (i / 12), 5) for i in range(N + 1)], 'Projected', w=capital)
    add('ai', 'DOSH', 'Dosh', 'AI Agent', yearly('DOSH', 42, .035), w=52)
    add('ai', 'DASH', 'Dash', 'AI Agent · Dosh’s twin', yearly('DASH', 39, .045), w=30)
    add('ai', 'DUSTI', 'Dusti', 'AI Copy Trader', yearly('DUSTI', 69, .03), 'Back-tested', w=18)
    return r

# sample: what each kind of investment trades or holds
MARKETS = {
    'all': [['Forex', 36], ['Gold', 21], ['Stock indices', 17], ['Property builds', 15], ['Shares & ETFs', 11]],
    'pools': [['Forex', 58], ['Gold', 27], ['Stock indices', 15]],
    'made': [['Forex', 34], ['Gold', 20], ['Stock indices', 18], ['Shares & ETFs', 16], ['Property', 12]],
    'prop': [['Land', 31], ['Construction', 56], ['Fees & contingency', 13]],
    'ai': [['Forex', 47], ['Gold', 31], ['Stock indices', 22]],
}

def main():
    amounts = ''.join(f'<option value="{a}"{" selected" if a == 1000 else ""}>${a:,}</option>' for a in (1000, 5000, 10000, 25000, 50000, 100000))
    return f'''<main class="pg cb">
  <section class="pg-head pg-w">
    <span class="pg-eyebrow">The $1,000 board</span>
    <h1>What would $1,000 do?</h1>
    <p class="pg-lead">Every way to invest with Dosh, side by side on a level playing field: the same amount, the same period, after fees. Next to each return is its worst drop, so you see the risk as well as the reward.</p>
    <p class="cb-sample">Sample figures. Real results will be loaded from our records before launch.</p>
  </section>

  <section class="pg-w cb-ctrl">
    <div class="cb-seg" aria-label="Period"><button type="button" class="on" data-p="12">Last 12 months</button><button type="button" data-p="0">Since Jan 2025</button></div>
    <label class="cb-amt"><span>If you invested</span><select id="cbAmt" aria-label="Amount">{amounts}</select></label>
  </section>

  <section class="pg-w cb-topics" id="cbTopics"></section>

  <section class="pg-w cb-charts">
    <div class="pg-panel cb-pie">
      <div class="cb-phead"><div><h2 id="cbPieT">Where members’ money is</h2><p class="cb-cap" id="cbPieS"></p></div>
        <div class="cb-seg cb-pseg" aria-label="Pie chart"><button type="button" class="on" data-k="money">Members</button><button type="button" data-k="mkt">Markets</button></div></div>
      <div class="cb-pplot" id="cbPie"></div>
    </div>
    <div class="pg-panel cb-line">
      <div class="cb-lhead"><div><h2 id="cbLineT">Growth of $1,000</h2><p class="cb-cap" id="cbLineS"></p></div><ul class="cb-lleg" id="cbLineLeg"></ul></div>
      <div class="cb-plot" id="cbPlot"><div class="cb-tip" id="cbTip"></div></div>
    </div>
  </section>

  <section class="pg-w">
    <div class="cb-thead">
      <h2 id="cbTableT">Every offering</h2>
      <div class="cb-seg cb-ord" aria-label="Order"><button type="button" class="on" data-o="set">In order</button><button type="button" data-o="top">Top-Bottom</button></div>
    </div>
    <div class="pg-panel cb-board">
      <div id="cbRows"></div>
    </div>
    <div class="cb-key">
      <span><b class="t live">Live</b> real results</span><span><b class="t bt">Back-tested</b> simulated on past prices</span><span><b class="t pj">Projected</b> a target, not a result</span><span><b class="t bm">Benchmark</b> for comparison</span>
    </div>
  </section>

  <section class="pg-w cb-how">
    <h2>How we keep it fair</h2>
    <div class="cb-four">
      <div class="pg-panel"><h3>Same period</h3><p>Every row uses the same dates. Property targets are turned into a yearly figure so they can sit beside the rest.</p></div>
      <div class="pg-panel"><h3>After fees</h3><p>Returns are what a member would actually have received, after DoshCapital’s fees.</p></div>
      <div class="pg-panel"><h3>Risk shown too</h3><p>The worst drop is the biggest fall from a high point along the way. A bigger return usually comes with bigger drops.</p></div>
      <div class="pg-panel"><h3>Honest labels</h3><p>Live, back-tested and projected figures are clearly marked. Property money is locked in until the build is sold.</p></div>
    </div>
  </section>

  <section class="pg-w cb-rules">
    <p class="pg-note"><b>Disclaimer:</b> Past performance is not a reliable indicator of future performance. Back-tested results are simulated and projected returns are targets, not promises. All investments can lose money, including the amount you put in. This is general information, not financial advice, and doesn’t take your situation into account.</p>
    <p class="cb-todo">{TODO('Figures, method and wording to be checked by our compliance adviser before launch')}</p>
  </section>
</main>'''

CSS = r'''
.cb, .cb * { font-variant-numeric: lining-nums; }
.cb.pg h1, html.light .cb.pg h1 { font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }   /* after the font shorthand, which resets it */
.cb { --pools: #2f6bd8; --made: #c9d1dc; --prop: #0f9a6c; --ai: #d4a83c; --bench: #7d8796; }
html.light .cb { --made: #9aa6b6; }
.cb .pg-w { width: calc(100% - 48px); max-width: 1240px; }   /* same width as the footer */
.cb .pg-lead { max-width: 1000px; }   /* two lines on desktop */
.cb .pg-head { margin-bottom: 10px; }   /* sample line sits close to the toggle */
.cb h2 { margin: 0; color: #f2f5f9; font: 700 16px 'Manrope', sans-serif; }
.cb-cap { margin: 4px 0 0; color: #8f9aab; font: 500 12.5px 'Manrope', sans-serif; }
.cb-sample { margin: 40px 0 0; color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; }

/* controls */
.cb-ctrl { display: flex; align-items: center; gap: 14px 22px; flex-wrap: wrap; margin-bottom: 40px; }
.cb-seg { display: inline-flex; padding: 4px; border-radius: 999px; border: 1px solid rgba(255,255,255,.16); background: #0f1724; }
.cb-seg button { height: 32px; padding: 0 16px; border: 0; border-radius: 999px; background: none; color: #aab4c3; font: 700 13px 'Manrope', sans-serif; cursor: pointer; white-space: nowrap; transition: background .45s ease, color .45s ease; }
.cb-seg button.on { background: #fff; color: #0f1724; }
.cb-amt { display: flex; align-items: center; gap: 10px; color: #aab4c3; font: 700 13px 'Manrope', sans-serif; }
.cb-amt select { height: 38px; padding: 0 34px 0 12px; border: 1px solid rgba(255,255,255,.2); border-radius: 6px; background: rgba(0,0,0,.25) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5l5 5 5-5' fill='none' stroke='%23d4a83c' stroke-width='1.8'/%3E%3C/svg%3E") no-repeat right 12px center; color: #f2f5f9; font: 800 14px 'Manrope', sans-serif; -webkit-appearance: none; appearance: none; cursor: pointer; }
.cb-amt select option { color: #15191f; }

/* topic comparison: each card tinted in its colour */
.cb-topics { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }
.cb-tp { position: relative; min-width: 0; padding: 16px 18px 18px; border-radius: 10px; border: 1px solid rgba(255,255,255,.14); background: linear-gradient(180deg, var(--t) 0%, rgba(62,76,96,.32) 100%); cursor: pointer; transition: border-color .5s ease; }
.cb-tp:hover { border-color: rgba(255,255,255,.32); }
.cb-tp.on { border-color: var(--c); }
.cb-tp:focus-visible { outline: 2px solid #ffd76a; outline-offset: 2px; }
.cb-tp small { display: flex; align-items: center; gap: 7px; color: #dfe5ee; font: 800 11px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.cb-tp small i { width: 6px; height: 6px; border-radius: 50%; background: var(--c); }
.cb-tp small em { margin-left: auto; font: 500 13px 'Unbounded', 'Manrope', sans-serif; font-style: normal; color: #8ec5ff; letter-spacing: .04em; text-transform: none; }
html.light .cb .cb-tp small em { color: #1f6f63; }
.cb-tp b { display: block; margin-top: 12px; color: #5fd39a; font: 800 24px/1 'Manrope', sans-serif; }
.cb-tp span { display: block; margin-top: 6px; color: #aab4c3; font: 600 12.5px 'Manrope', sans-serif; white-space: nowrap; }
.cb-tp .cb-mini { position: relative; height: 2px; margin-top: 14px; border-radius: 4px; background: rgba(0,0,0,.3); }
.cb-tp .cb-mini i { position: absolute; left: 0; top: 0; height: 2px; width: 0; border-radius: 4px; background: var(--c); transition: width 1.2s cubic-bezier(.22,.8,.3,1); }
.cb-tp .cb-mini u { position: absolute; top: -4px; left: 0; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; background: var(--c); border: 2px solid #1b2330; box-sizing: border-box; transition: left 1.2s cubic-bezier(.22,.8,.3,1); }

/* charts */
.cb-charts { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr); gap: 14px; margin-bottom: 56px; }
.cb-pie, .cb-line { min-width: 0; padding: 18px 20px 20px; }
.cb-phead, .cb-lhead { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; }
.cb-pseg button { height: 28px; padding: 0 12px; font-size: 12px; }
.cb-pplot { position: relative; height: 330px; margin-top: 8px; }
.cb-pplot svg, .cb-plot svg { display: block; width: 100%; height: 100%; max-width: 100%; margin: 0 auto; }
.cb-pplot svg { overflow: visible; }
.cb-pplot .sl { stroke: #1d2532; stroke-width: 1.5; }
.cb-pplot .pin { font: 800 13px 'Manrope', sans-serif; }
.cb-pplot .lead { fill: none; stroke: rgba(255,255,255,.35); stroke-width: 1; }
.cb-pplot .nm { fill: #dfe5ee; font: 700 12px 'Manrope', sans-serif; }
.cb-pplot .nm tspan.v { fill: #8f9aab; font-weight: 600; }
.cb-pplot .lbl { opacity: 0; transition: opacity .8s ease; }
.cb-pplot .lbl.show { opacity: 1; }
.cb-lleg { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px 14px; max-width: 62%; margin: 2px 0 0; padding: 0; list-style: none; }
.cb-lleg li { display: inline-flex; align-items: center; gap: 6px; color: #aab4c3; font: 600 12px 'Manrope', sans-serif; white-space: nowrap; }
.cb-lleg li i { width: 14px; height: 2px; border-radius: 2px; }
.cb-lleg li i.dash { height: 0; border-top: 1.5px dashed; border-radius: 0; background: none; }
.cb-lleg li i.dot { height: 0; border-top: 2px dotted; border-radius: 0; background: none; }
.cb-plot { position: relative; height: 330px; margin-top: 12px; }
.cb-plot svg { overflow: visible; }
.cb-plot .grid { stroke: rgba(255,255,255,.07); stroke-width: 1; }
.cb-plot .ax { fill: #8f9aab; font: 600 11px 'Manrope', sans-serif; }
.cb-plot .base { stroke: rgba(255,255,255,.3); stroke-width: .8; }   /* the starting amount: thin solid grey */
.cb-plot .guide { stroke: rgba(255,255,255,.35); stroke-width: 1; }
.cb-plot .ln { fill: none; stroke-width: 1.2; stroke-linejoin: round; stroke-linecap: round; transition: stroke-dashoffset 1.6s cubic-bezier(.4,0,.2,1); }
.cb-plot .ln.dash { stroke-width: 1; }
.cb-plot .ln.dot { stroke-width: 2; }   /* round dots */
.cb-tip { position: absolute; top: 0; left: 0; z-index: 2; min-width: 170px; padding: 10px 12px; border-radius: 6px; border: 1px solid rgba(255,255,255,.16); background: #0f1724; box-shadow: 0 10px 30px rgba(0,0,0,.4); color: #c4ccd8; font: 600 12px 'Manrope', sans-serif; pointer-events: none; opacity: 0; transition: opacity .25s ease; }
.cb-tip.show { opacity: 1; }
.cb-tip h4 { margin: 0 0 6px; color: #f2f5f9; font: 800 12px 'Manrope', sans-serif; }
.cb-tip p { display: flex; align-items: center; gap: 8px; margin: 3px 0 0; white-space: nowrap; }
.cb-tip p i { width: 6px; height: 6px; border-radius: 50%; }
.cb-tip p b { margin-left: auto; padding-left: 12px; color: #f2f5f9; }

/* the table */
.cb-thead { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 12px; }
.cb-board { padding: 0; overflow: hidden; }
.cb-head, .cb-row { display: grid; grid-template-columns: 300px minmax(0, 1fr) 90px 100px 112px; align-items: center; gap: 22px; padding: 0 22px; }
.cb-head { height: 42px; border-top: 1px solid rgba(255,255,255,.1); background: rgba(10,16,26,.25); color: #8ec5ff; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.cb-head span:nth-child(3), .cb-head span:nth-child(4) { text-align: right; }
.cb-scale { display: flex; justify-content: space-between; }
.cb-scale em { font-style: normal; letter-spacing: .04em; opacity: .75; }
.cb-grp { display: flex; align-items: center; gap: 10px; height: 38px; padding: 0 22px; border-top: 1px solid rgba(255,255,255,.1); background: rgba(255,255,255,.07); color: #f2f5f9; font: 800 13px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.cb-grp em { font-style: normal; color: #8f9aab; letter-spacing: .04em; }
.cb-grp span { margin-left: auto; color: #aab4c3; font-size: 12px; font-weight: 700; letter-spacing: .04em; text-transform: none; }
.cb-grp.bench { background: rgba(10,16,26,.5); }
.cb-row { height: 64px; border-top: 1px solid rgba(255,255,255,.06); transition: background .45s ease; }
.cb-row:hover { background: rgba(255,255,255,.035); }
.cb-row.bench { background: rgba(10,16,26,.32); }
.cb-nm { display: flex; align-items: center; gap: 11px; min-width: 0; }
.cb-nm > div { min-width: 0; }
.cb-nm i { flex: none; width: 7px; height: 7px; border-radius: 50%; }
.cb-nm b { display: block; color: #f2f5f9; font: 800 14px 'Manrope', sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cb-nm small { display: block; margin-top: 1px; color: #8f9aab; font: 500 11.5px 'Manrope', sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cb-bar { position: relative; height: 32px; }
.cb-bar .trk { position: absolute; left: 0; right: 0; top: 25px; height: 2px; border-radius: 4px; background: rgba(255,255,255,.08); }
.cb-bar .fil { position: absolute; left: 0; top: 25px; height: 2px; border-radius: 4px; transition: width 1.2s cubic-bezier(.22,.8,.3,1); }
.cb-bar .dot { position: absolute; top: 21px; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; border: 2px solid #1d2532; box-sizing: border-box; transition: left 1.2s cubic-bezier(.22,.8,.3,1); }
.cb-bar .lab { position: absolute; top: 0; color: #f2f5f9; font: 800 12px/16px 'Manrope', sans-serif; white-space: nowrap; -webkit-transform: translateX(-50%); transform: translateX(-50%); transition: left 1.2s cubic-bezier(.22,.8,.3,1); }
.cb-bar .lab.l { -webkit-transform: translateX(-5px); transform: translateX(-5px); }
.cb-bar .lab.r { -webkit-transform: translateX(-100%) translateX(5px); transform: translateX(-100%) translateX(5px); }
html.light .cb-bar .lab { color: #15191f; }
.cb-bar.pj .fil { background-image: repeating-linear-gradient(90deg, rgba(0,0,0,0) 0 6px, rgba(0,0,0,.45) 6px 9px); }
.cb-ret { text-align: right; color: #5fd39a; font: 800 15px 'Manrope', sans-serif; }
.cb-drop { text-align: right; color: #ff8a7a; font: 700 13.5px 'Manrope', sans-serif; }
.cb-drop.none { color: #8f9aab; }
.cb-tg { justify-self: end; }
.t { display: inline-block; padding: 4px 9px; border-radius: 999px; font: 800 10px 'Manrope', sans-serif; letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; }
.t.live { background: rgba(95,211,154,.15); color: #9ff0cc; } .t.bt { background: rgba(142,197,255,.15); color: #b9dcff; }
.t.pj { background: rgba(212,168,60,.16); color: #e8c46a; } .t.bm { background: rgba(255,255,255,.08); color: #aab4c3; }
.cb-key { display: flex; flex-wrap: wrap; gap: 8px 18px; margin-top: 12px; color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.cb-key span { display: inline-flex; align-items: center; gap: 7px; }

.cb-how { margin-top: 48px; } .cb-how h2 { margin-bottom: 14px; }
.cb-four { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.cb-four > div { padding: 18px; }
.cb-four h3 { margin: 0 0 6px; color: #f2f5f9; font: 700 14.5px 'Manrope', sans-serif; }
.cb-four p { margin: 0; color: #aab4c3; font: 400 13px/1.6 'Manrope', sans-serif; }
.cb-rules { margin-top: 26px; }
.cb-rules .pg-note { max-width: none; font-size: 14.5px; line-height: 1.75; }   /* bigger, two lines on desktop */
.cb-todo { margin: 8px 0 0; }
.cb-rules b { color: #dfe5ee; }

/* light */
html.light .cb h2, html.light .cb-nm b, html.light .cb-four h3, html.light .cb-rules b, html.light .cb-amt select, html.light .cb-grp, html.light .cb-tip h4, html.light .cb-tip p b { color: #15191f; }
html.light .cb-tp { background-color: #fff; background-image: linear-gradient(180deg, var(--tl) 0%, var(--tl2) 100%); border-color: var(--tb); } html.light .cb-tp.on { border-color: var(--c); }
html.light .cb-tp small { color: #3a414b; } html.light .cb-tp span, html.light .cb-four p, html.light .cb-amt, html.light .cb-lleg li, html.light .cb-tip { color: #4a515c; }
html.light .cb-tp .cb-mini, html.light .cb-bar .trk { background: #ece8df; } html.light .cb-tp .cb-mini u, html.light .cb-bar .dot { border-color: #fff; }
html.light .cb-head { background: #faf8f3; border-top-color: #ece8df; }
html.light .cb .cb-head { color: #2f6bd8; }
html.light .cb-head, html.light .cb-nm small, html.light .cb-key, html.light .cb-cap, html.light .cb-grp em, html.light .cb-grp span, html.light .cb-tp small em { color: #5d6470; }
html.light .cb-tp b, html.light .cb-ret { color: #1f8a55; } html.light .cb-drop { color: #c8452f; } html.light .cb-drop.none { color: #5d6470; }
html.light .cb-seg { background: #fff; border-color: #d4cfc4; } html.light .cb-seg button { color: #4a515c; } html.light .cb-seg button.on { background: #15191f; color: #fff; }
html.light .cb-amt select { background-color: #faf9f6; border-color: #d4cfc4; }
html.light .cb-row { border-top-color: #ece8df; } html.light .cb-row:hover { background: #faf8f4; }
html.light .cb-grp { border-top-color: #e2ded4; background: #f3f0e9; } html.light .cb-grp.bench { background: #e9edf2; } html.light .cb-row.bench { background: #f4f6f9; }
html.light .cb-plot .grid { stroke: #ece8df; } html.light .cb-plot .ax { fill: #5d6470; } html.light .cb-plot .base { stroke: #a9a39a; } html.light .cb-plot .guide { stroke: #8a909a; }
html.light .cb-pplot .sl { stroke: #fff; } html.light .cb-pplot .lead { stroke: #b9b3a6; } html.light .cb-pplot .nm { fill: #15191f; } html.light .cb-pplot .nm tspan.v { fill: #5d6470; }
html.light .cb-tip { background: #fff; border-color: #e2ded4; box-shadow: 0 10px 30px rgba(0,0,0,.12); }
html.light .t.live { background: rgba(31,138,85,.1); color: #1f7a52; } html.light .t.bt { background: rgba(47,111,176,.1); color: #2f6fb0; }
html.light .t.pj { background: rgba(212,168,60,.16); color: #8a6414; } html.light .t.bm { background: #e9edf2; color: #5d6470; }
html.light .cb-sample { color: #9a7220; }

/* tablet and phone */
@media (max-width: 1100px) {
  .cb-topics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cb-topics .cb-tp:first-child { grid-column: 1 / -1; }
  .cb-charts { grid-template-columns: 1fr; }
}
@media (max-width: 900px) {
  .cb-head, .cb-row { grid-template-columns: 220px minmax(0, 1fr) 80px 90px 100px; gap: 16px; padding: 0 16px; }
  .cb-lhead { display: block; } .cb-lleg { justify-content: flex-start; max-width: none; margin-top: 10px; }
}
@media (max-width: 760px) {
  .cb .pg-w { width: calc(100% - 32px); }
  .cb-tp { padding: 14px; } .cb-tp b { font-size: 21px; } .cb-tp span { font-size: 11.5px; }
  .cb-phead { display: block; } .cb-pseg { margin-top: 10px; }
  .cb-pie { padding: 16px 12px 14px; } .cb-pie .cb-phead { padding: 0 4px; }
  .cb-pplot { height: 214px; margin-top: 4px; } .cb-pplot .nm { font-size: 11px; } .cb-pplot .pin { font-size: 11px; }
  .cb-line { padding: 16px 10px 14px; } .cb-line .cb-lhead { padding: 0 6px; }
  .cb-lleg { gap: 4px 9px; } .cb-lleg li { gap: 4px; font-size: 11px; } .cb-lleg li i { width: 10px; }   /* legend on two lines */
  .cb-plot { height: 194px; }   /* grid lines 30% closer together */
  .cb-head { display: none; }
  .cb-grp { padding: 0 14px; }
  /* phone rows: return and drop on the same line as the name, the bar and tag underneath */
  .cb-row { height: 90px; grid-template-columns: minmax(0, 1fr) auto auto; grid-template-areas: "n r d" "b b t"; gap: 2px 14px; padding: 10px 14px 8px; box-sizing: border-box; }
  .cb-nm { grid-area: n; } .cb-ret { grid-area: r; } .cb-drop { grid-area: d; } .cb-bar { grid-area: b; } .cb-tg { grid-area: t; align-self: end; margin-bottom: 1px; }
  .cb-ret, .cb-drop { font-size: 14px; line-height: 17px; }
  .cb-ret::before, .cb-drop::before { display: block; color: #8f9aab; font: 700 9.5px/13px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; }
  .cb-ret::before { content: 'Return'; } .cb-drop::before { content: 'Drop'; }
  html.light .cb-ret::before, html.light .cb-drop::before { color: #5d6470; }
  .cb-tg .t { padding: 3px 7px; font-size: 9px; }
  .cb-row, .cb-row.live { grid-template-areas: "n r d" "b b b"; } .cb-tg { display: none; }   /* no pills on phones: the bar runs full width */
  .cb-four { grid-template-columns: 1fr 1fr; gap: 10px; }
}'''

JS = r'''
(function () {
  const $ = id => document.getElementById(id);
  const ALLW = { pools: 24, made: 38, prop: 16, ai: 22 };   /* sample: members' money by kind */
  const D = __DATA__, ROWS = D.rows, M = D.months, END = M.length - 1, MK = D.markets;
  const G = { pools: ['Pools', 'var(--pools)'], made: ['Pre-made', 'var(--made)'], prop: ['Property', 'var(--prop)'], ai: ['AI agents', 'var(--ai)'], bench: ['For comparison', 'var(--bench)'] };
  /* shades inside one colour, for the pie and lines when one kind is picked */
  const SH = { pools: ['#2f6bd8', '#5b8ee8', '#8fb3f2', '#1f4fa8'], made: ['#e6eaf0', '#c9d1dc', '#a6b1c0', '#8592a4', '#66738a'],
    prop: ['#0f9a6c', '#2fbf8b', '#6fd9b0', '#0b7552', '#a6ead0', '#095c41'], ai: ['#d4a83c', '#ecc96f', '#a8812a'],
    all: ['var(--pools)', 'var(--made)', 'var(--prop)', 'var(--ai)'], mkt: ['#2f6bd8', '#d4a83c', '#8e7ad8', '#0f9a6c', '#c9d1dc'] };
  const TAG = { 'Live': 'live', 'Back-tested': 'bt', 'Projected': 'pj', 'Benchmark': 'bm' };
  /* card tints: dark mode, then light mode top / bottom / border */
  const TINT = { all: ['rgba(255,215,106,.10)', 'rgba(255,215,106,.30)', 'rgba(255,215,106,.08)', 'rgba(212,168,60,.45)'],
    pools: ['rgba(47,107,216,.28)', 'rgba(47,107,216,.22)', 'rgba(47,107,216,.05)', 'rgba(47,107,216,.35)'],
    made: ['rgba(201,209,220,.14)', 'rgba(120,134,156,.24)', 'rgba(120,134,156,.06)', 'rgba(120,134,156,.38)'],
    prop: ['rgba(15,154,108,.26)', 'rgba(15,154,108,.22)', 'rgba(15,154,108,.05)', 'rgba(15,154,108,.35)'],
    ai: ['rgba(212,168,60,.20)', 'rgba(212,168,60,.28)', 'rgba(212,168,60,.07)', 'rgba(212,168,60,.45)'] };
  let start = 12, amount = 1000, group = 'all', order = 'set', pieKind = 'money';
  const isLight = () => document.documentElement.classList.contains('light');
  const money = v => '$' + Math.round(v).toLocaleString('en-AU');
  const pct = v => (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(1) + '%';
  const s = () => start === 12 ? END - 12 : 0;          /* first month of the window */
  const ret = r => (r.v[END] / r.v[s()] - 1) * 100;
  const drop = r => { if (r.tag === 'Projected') return null; let pk = 0, dd = 0; for (let i = s(); i <= END; i++) { pk = Math.max(pk, r.v[i]); dd = Math.min(dd, r.v[i] / pk - 1); } return dd * 100; };
  const avg = list => { const o = []; for (let i = 0; i <= END; i++) o.push(list.reduce((a, r) => a + r.v[i] / r.v[s()], 0) / list.length); return o; };
  const inv = ROWS.filter(r => r.g !== 'bench');
  const per = () => start === 12 ? 'over the last 12 months' : 'since January 2025';
  /* the bar is measured against the amount: halfway = +50%, the end = +100% (or more when a return is bigger) */
  const scale = () => { const m = Math.max.apply(null, ROWS.map(ret)); return m <= 100 ? 100 : Math.ceil(m / 25) * 25; };
  const fams = () => { const f = []; ROWS.forEach(r => { if (r.g === 'made' && f.indexOf(r.fam) < 0) f.push(r.fam); }); return f; };

  /* chart series: the four kinds, or the families / offerings inside one kind */
  function series() {
    if (group === 'all') return ['pools', 'made', 'prop', 'ai'].map((g, k) => ({ name: G[g][0], c: SH.all[k], v: avg(ROWS.filter(r => r.g === g)), w: ALLW[g] }));
    if (group === 'made') return fams().map((f, k) => ({ name: f, c: SH.made[k], v: avg(ROWS.filter(r => r.fam === f)), w: ROWS.filter(r => r.fam === f).reduce((a, r) => a + r.w, 0) }));
    return ROWS.filter(r => r.g === group).map((r, k) => ({ name: r.name.split(' · ')[0], c: SH[group][k % SH[group].length], v: avg([r]), w: r.w }));
  }

  /* --- topic comparison on top --- */
  function topics() {
    const list = [['all', 'Every offering', inv]].concat(['pools', 'made', 'prop', 'ai'].map(g => [g, G[g][0], ROWS.filter(r => r.g === g)]));
    const vals = list.map(x => x[2].reduce((a, r) => a + ret(r), 0) / x[2].length), sc = scale();
    if (!$('cbTopics').children.length) $('cbTopics').innerHTML = list.map(([g, n, rs]) => `<div class="cb-tp" role="button" tabindex="0" data-g="${g}" style="--c:${g === 'all' ? '#ffd76a' : G[g][1]};--t:${TINT[g][0]};--tl:${TINT[g][1]};--tl2:${TINT[g][2]};--tb:${TINT[g][3]}"><small><i></i>${n}<em>${rs.length < 10 ? '0' + rs.length : rs.length}</em></small><b></b><span></span><div class="cb-mini"><i></i><u></u></div></div>`).join('');
    Array.prototype.forEach.call($('cbTopics').children, (el, k) => { const v = vals[k], w = Math.min(100, Math.max(1.5, v / sc * 100)) + '%';
      el.classList.toggle('on', el.dataset.g === group);
      el.querySelector('b').textContent = pct(v);
      el.querySelector('span').textContent = `${money(amount)} → ${money(amount * (1 + v / 100))}`;
      el.querySelector('.cb-mini i').style.width = w; el.querySelector('.cb-mini u').style.left = w; });
  }

  /* --- pie with labels: where members' money is, or which markets it is in --- */
  let pieAnim;
  function pie() {
    let parts, title, cap;
    if (pieKind === 'money') {
      parts = series().map(x => ({ name: x.name, c: x.c, w: x.w }));
      title = 'Where members’ money is';
      cap = group === 'all' ? 'Share of members’ money in each kind of investment' : group === 'made' ? 'Share of pre-made money in each family' : group === 'prop' ? 'Share of the DH04 build capital in each build' : `Share of ${G[group][0].toLowerCase()} money in each`;
    } else {
      parts = MK[group].map((m, k) => ({ name: m[0], c: SH.mkt[k], w: m[1] }));
      title = group === 'prop' ? 'Where the build money goes' : 'Markets it trades';
      cap = group === 'all' ? 'Across every Dosh offering' : group === 'prop' ? 'Across the DH04 builds' : `Across the ${G[group][0].toLowerCase()}`;
    }
    $('cbPieT').textContent = title; $('cbPieS').textContent = cap + ' · sample';
    const tot = parts.reduce((a, p) => a + p.w, 0); parts.forEach(p => p.p = p.w / tot);
    const box = $('cbPie'), W = box.clientWidth, H = box.clientHeight, PH = W < 420, FLAT = PH ? 7 : 17, SPOKE = PH ? 8 : 16, R = PH ? Math.min(H / 2 - 24, W / 2 - 72) : Math.min(H / 2 - 30, W / 2 - 140, 130), cx = W / 2, cy = H / 2;
    const P = (a, r) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
    /* labels outside, with leader lines; nudge apart so they never overlap */
    let a = 0; parts.forEach(p => { p.a0 = a; a += p.p * Math.PI * 2; p.a1 = a; p.m = (p.a0 + p.a1) / 2; p.right = Math.sin(p.m) >= 0; const e = P(p.m, R + SPOKE); p.ex = e[0]; p.ey = e[1]; p.ly = e[1]; });
    [true, false].forEach(side => { const L = parts.filter(p => p.right === side).sort((x, y) => x.ly - y.ly);
      for (let i = 1; i < L.length; i++) if (L[i].ly - L[i - 1].ly < 36) L[i].ly = L[i - 1].ly + 36;
      const over = L.length ? L[L.length - 1].ly - (H - 10) : 0; if (over > 0) L.forEach(p => p.ly -= over); });
    /* two words go on two lines, e.g. Property / builds; an '&' starts the second line */
    const split = n => { const w = n.split(' '); if (w.length < 2) return [n]; const k = w.indexOf('&') > 0 ? w.indexOf('&') : w.length - 1; return [w.slice(0, k).join(' '), w.slice(k).join(' ')]; };
    const dark = c => { const m = /^#(..)(..)(..)$/.exec(c); if (!m) return c.indexOf('made') < 0; const v = [1, 2, 3].map(i => parseInt(m[i], 16)); return v[0] * .3 + v[1] * .59 + v[2] * .11 < 150; };
    const labels = parts.map(p => { const [x0, y0] = P(p.m, R + 2), x2 = p.ex + (p.right ? FLAT : -FLAT), tx = p.right ? x2 + (PH ? 3 : 6) : x2 - (PH ? 3 : 6);
      const inside = p.p >= .07, [ix, iy] = P(p.m, R * .64);
      return `<path class="lead" d="M${x0.toFixed(1)} ${y0.toFixed(1)}L${p.ex.toFixed(1)} ${p.ly.toFixed(1)}L${x2.toFixed(1)} ${p.ly.toFixed(1)}"/>` +
        (() => { const ln = split(p.name).concat(inside ? [] : [null]), y0 = p.ly + 4 - (ln.length - 1) * 7;
          return `<text class="nm" x="${tx.toFixed(1)}" y="${y0.toFixed(1)}" text-anchor="${p.right ? 'start' : 'end'}">` + ln.map((t, k) => `<tspan${t === null ? ' class="v"' : ''} x="${tx.toFixed(1)}"${k ? ' dy="14"' : ''}>${t === null ? (p.p * 100).toFixed(1) + '%' : t}</tspan>`).join('') + '</text>'; })() +
        (inside ? `<text class="pin" x="${ix.toFixed(1)}" y="${(iy + 4.5).toFixed(1)}" text-anchor="middle" style="fill:${dark(p.c) ? '#fff' : '#15191f'}">${(p.p * 100).toFixed(1)}%</text>` : ''); }).join('');
    const slice = (a0, a1) => { const [x0, y0] = P(a0, R), [x1, y1] = P(a1, R); return `M${cx} ${cy}L${x0.toFixed(2)} ${y0.toFixed(2)}A${R} ${R} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}Z`; };
    const draw = t => { const end = t * Math.PI * 2;
      const sl = parts.map(p => { if (p.a0 >= end) return ''; const a1 = Math.min(p.a1, end); if (a1 - p.a0 >= Math.PI * 2 - 1e-4) return `<circle class="sl" cx="${cx}" cy="${cy}" r="${R}" style="fill:${p.c}"/>`;
        return `<path class="sl" d="${slice(p.a0, a1)}" style="fill:${p.c}"/>`; }).join('');
      box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">${sl}<g class="lbl${t >= 1 ? ' show' : ''}">${labels}</g></svg>`; };
    cancelAnimationFrame(pieAnim); const t0 = performance.now(), ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
    const step = now => { const t = Math.min(1, (now - t0) / 1300); draw(ease(t)); if (t < 1) pieAnim = requestAnimationFrame(step);
      else { const g = box.querySelector('.lbl'); g.classList.remove('show'); g.getBoundingClientRect(); g.classList.add('show'); } };
    pieAnim = requestAnimationFrame(step);
  }

  /* --- overlaid line chart: growth of the amount --- */
  function line() {
    const box = $('cbPlot'), W = box.clientWidth, H = box.clientHeight, PH = W < 500, pl = PH ? 40 : 62, pr = PH ? 6 : 14, pt = 10, pb = 28;
    const kfmt = v => '$' + (v >= 100000 ? Math.round(v / 1000) : (v / 1000).toFixed(1)) + 'K';   /* $1.0K on phones */
    const ser = series(), bench = ROWS.filter(r => r.g === 'bench').map(r => ({ name: r.name, c: isLight() ? '#8a909a' : '#7d8796', v: avg([r]), dash: true }));
    const spx = { name: 'S&P 500', c: '#6fa8ff', v: D.spx.map(x => x / D.spx[s()]), dot: true };
    const LINES = ser.concat(bench, [spx]), i0 = s(), xs = END - i0;
    let lo = Infinity, hi = -Infinity; LINES.forEach(l => { for (let i = i0; i <= END; i++) { lo = Math.min(lo, l.v[i]); hi = Math.max(hi, l.v[i]); } });
    lo = Math.min(lo, 1); const span = hi - lo || .1, stepV = [.02, .05, .1, .2, .25, .5, 1].filter(x => span / x <= 5)[0] || 1;
    lo = Math.floor(lo / stepV) * stepV; hi = Math.ceil(hi / stepV) * stepV;
    const X = i => pl + (i - i0) / xs * (W - pl - pr), Y = v => pt + (1 - (v - lo) / (hi - lo)) * (H - pt - pb);
    let g = '';
    for (let v = lo; v <= hi + 1e-9; v += stepV) g += `<line class="grid" x1="${pl}" x2="${W - pr}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${pl - 10}" y="${Y(v) + 4}" text-anchor="end">${PH ? kfmt(amount * v) : money(amount * v)}</text>`;
    const every = W < 500 ? (xs <= 12 ? 3 : 5) : (xs <= 12 ? 2 : 4);   /* phones: one more month */
    for (let i = i0; i <= END - Math.max(2, every * .75); i += every) g += `<text class="ax" x="${X(i)}" y="${H - 6}" text-anchor="${i === i0 ? 'start' : 'middle'}">${PH ? M[i].split(' ')[0] : M[i]}</text>`;
    g += `<text class="ax" x="${X(END)}" y="${H - 6}" text-anchor="end">Now</text>`;
    g += `<line class="base" x1="${pl}" x2="${W - pr}" y1="${Y(1)}" y2="${Y(1)}"/>`;
    const pth = l => { let d = ''; for (let i = i0; i <= END; i++) d += (i === i0 ? 'M' : 'L') + X(i).toFixed(1) + ' ' + Y(l.v[i]).toFixed(1); return d; };
    const top = ser.reduce((a, b) => (b.v[END] > a.v[END] ? b : a), ser[0]);
    /* a soft fade under the top line */
    const FADE = group === 'all' ? (isLight() ? '#3ccf8e' : '#5fd39a') : group === 'made' && isLight() ? '#7d8aa0' : top.c;   /* darker grey on white for pre-made */   /* light green on Every offering, own colour elsewhere */
    const fade = `<defs><linearGradient id="cbFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:${FADE};stop-opacity:${group === 'all' ? (isLight() ? .3 : .34) : isLight() ? .28 : group === 'made' ? .3 : .42}"/><stop offset="1" style="stop-color:${FADE};stop-opacity:0"/></linearGradient></defs>`;
    /* the fade stops at the $1,000 line */
    const area = `<clipPath id="cbAbove"><rect x="0" y="0" width="${W}" height="${Y(1)}"/></clipPath><path d="${pth(top)}L${X(END)} ${Y(1)}L${X(i0)} ${Y(1)}Z" fill="url(#cbFade)" clip-path="url(#cbAbove)"/>`;
    const lines = LINES.slice().reverse().map(l => `<path class="ln${l.dash ? ' dash' : l.dot ? ' dot' : ''}" d="${pth(l)}" style="stroke:${l.c}"${l.dash ? ' stroke-dasharray="4 4"' : l.dot ? ' stroke-dasharray="0.1 4"' : ''}/>`).join('');
    const tip = $('cbTip');
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">${fade}${g}${area}${lines}<line class="guide" id="cbGuide" x1="0" x2="0" y1="${pt}" y2="${H - pb}" style="display:none"/><g id="cbDots"></g><rect id="cbHit" x="${pl}" y="0" width="${W - pl - pr}" height="${H}" fill="transparent"/></svg>`;
    box.appendChild(tip); tip.classList.remove('show');
    Array.prototype.forEach.call(box.querySelectorAll('.ln:not(.dash):not(.dot)'), p => { const L = p.getTotalLength(); p.style.transition = 'none'; p.style.strokeDasharray = L; p.style.strokeDashoffset = L; p.getBoundingClientRect(); p.style.transition = ''; p.style.strokeDashoffset = 0; });
    $('cbLineT').textContent = `Growth of ${money(amount)}`;
    $('cbLineS').textContent = (group === 'all' ? 'Each kind of investment, its offerings averaged' : group === 'made' ? 'Each pre-made family, its three portfolios averaged' : G[group][0] + ', one line each') + ', ' + per();
    $('cbLineLeg').innerHTML = LINES.map(l => `<li><i class="${l.dash ? 'dash' : l.dot ? 'dot' : ''}" style="${l.dash || l.dot ? 'border-color' : 'background'}:${l.c}"></i>${l.name}</li>`).join('');
    const hit = $('cbHit'), guide = $('cbGuide'), dots = $('cbDots');
    const move = e => { const r = box.getBoundingClientRect(), k = W / (r.width || W), px = ((e.touches ? e.touches[0].clientX : e.clientX) - r.left) * k;
      const i = Math.max(i0, Math.min(END, Math.round(i0 + (px - pl) / (W - pl - pr) * xs))), x = X(i);
      guide.setAttribute('x1', x); guide.setAttribute('x2', x); guide.style.display = '';
      dots.innerHTML = LINES.map(l => `<circle cx="${x}" cy="${Y(l.v[i])}" r="3.5" style="fill:${l.c}" stroke="${isLight() ? '#fff' : '#1d2532'}" stroke-width="1.5"/>`).join('');
      const list = LINES.map(l => ({ l, v: amount * l.v[i] })).sort((a, b) => b.v - a.v);
      tip.innerHTML = `<h4>${i === END ? 'Now' : M[i]}</h4>` + list.map(o => `<p><i style="background:${o.l.c}"></i>${o.l.name}<b>${money(o.v)}</b></p>`).join('');
      tip.classList.add('show'); const tw = tip.offsetWidth; const xp = x / k; tip.style.left = (xp + 16 + tw > r.width ? Math.max(0, xp - 16 - tw) : xp + 16) + 'px'; };
    const out = () => { guide.style.display = 'none'; dots.innerHTML = ''; tip.classList.remove('show'); };
    hit.addEventListener('mousemove', move); hit.addEventListener('mouseleave', out);
    hit.addEventListener('touchstart', move); hit.addEventListener('touchmove', move); hit.addEventListener('touchend', () => setTimeout(out, 1800));
  }

  /* --- the table --- */
  const EL = {}, HEAD = {};
  ROWS.forEach(r => { const d = document.createElement('div'); d.className = 'cb-row' + (r.g === 'bench' ? ' bench' : '') + (r.tag === 'Live' ? ' live' : ''); const c = G[r.g][1];
    d.innerHTML = `<div class="cb-nm"><i style="background:${c}"></i><div><b>${r.name}</b><small>${r.sub}</small></div></div>
      <div class="cb-bar${r.tag === 'Projected' ? ' pj' : ''}"><div class="trk"></div><div class="fil" style="background-color:${c};width:0"></div><div class="dot" style="background:${c};left:0"></div><div class="lab l" style="left:0"></div></div>
      <div class="cb-ret"></div><div class="cb-drop"></div>
      <div class="cb-tg"><span class="t ${TAG[r.tag]}">${r.tag}</span></div>`;
    EL[r.code] = d; });
  Object.keys(G).forEach(g => { const d = document.createElement('div'); d.className = 'cb-grp' + (g === 'bench' ? ' bench' : ''); HEAD[g] = d; });
  const COLS = document.createElement('div'); COLS.className = 'cb-head';
  COLS.innerHTML = '<span>Offering</span><span class="cb-scale"><em>0%</em>What it became<em id="cbScale">+100%</em></span><span>Return</span><span>Drop</span><span></span>';

  function table() {
    const vis = ROWS.filter(r => group === 'all' || r.g === group || r.g === 'bench').map(r => ({ r, v: ret(r) }));
    const sc = scale(), box = $('cbRows');
    COLS.querySelector('#cbScale').textContent = '+' + sc + '%';
    /* 'For comparison' stays on top; the offerings go in order, or best to worst */
    const bench = vis.filter(x => x.r.g === 'bench'), rest = vis.filter(x => x.r.g !== 'bench');
    if (order === 'top') rest.sort((a, b) => b.v - a.v);
    $('cbTableT').textContent = group === 'all' ? 'Every offering' : G[group][0];
    const prev = {}; vis.forEach(x => { prev[x.r.code] = EL[x.r.code].querySelector('.fil').style.width || '0%'; });
    box.innerHTML = ''; let last = '';
    bench.concat(rest).forEach(x => { const r = x.r;
      if (r.g !== 'bench' && !COLS.parentNode) box.appendChild(COLS);   /* column names just above the offerings */
      if ((order === 'set' || r.g === 'bench') && r.g !== last) { last = r.g; const rs = vis.filter(y => y.r.g === r.g), a = rs.reduce((t, y) => t + y.v, 0) / rs.length;
        HEAD[r.g].innerHTML = `${G[r.g][0]} <em>${rs.length}</em><span>${r.g === 'bench' ? '' : 'Average ' + pct(a)}</span>`; box.appendChild(HEAD[r.g]); }
      if (order === 'top' && r.g !== 'bench' && last !== 'sorted') { last = 'sorted'; HEAD.sorted = HEAD.sorted || document.createElement('div'); HEAD.sorted.className = 'cb-grp';
        HEAD.sorted.innerHTML = `Best to worst <em>${rest.length}</em><span></span>`; box.appendChild(HEAD.sorted); }
      box.appendChild(EL[r.code]); });
    vis.forEach(x => { const el = EL[x.r.code], p = prev[x.r.code];
      ['.fil', '.dot', '.lab'].forEach(q => { const n = el.querySelector(q); n.style.transition = 'none'; n.style[q === '.fil' ? 'width' : 'left'] = p; }); });
    box.getBoundingClientRect();
    vis.forEach(x => { const r = x.r, v = x.v, el = EL[r.code], wn = Math.min(100, Math.max(1, v / sc * 100)), w = wn + '%';
      ['.fil', '.dot', '.lab'].forEach(q => { el.querySelector(q).style.transition = ''; });
      el.querySelector('.fil').style.width = w; el.querySelector('.dot').style.left = w;
      const lab = el.querySelector('.lab'); lab.style.left = w; lab.className = 'lab' + (wn < 4 ? ' l' : wn > 96 ? ' r' : ''); lab.textContent = money(amount * (1 + v / 100));
      el.querySelector('.cb-ret').textContent = pct(v);
      const d = drop(r), dr = el.querySelector('.cb-drop'); dr.className = 'cb-drop' + (d ? '' : ' none'); dr.textContent = d === null ? 'n/a' : d ? pct(d) : '0.0%'; });
  }

  function render(charts) { topics(); table(); if (charts !== false) { pie(); line(); } }
  const seg = (attr, fn) => Array.prototype.forEach.call(document.querySelectorAll(`[${attr}]`), b => b.addEventListener('click', () => {
    Array.prototype.forEach.call(document.querySelectorAll(`[${attr}]`), x => x.classList.toggle('on', x === b)); fn(b); }));
  seg('data-p', b => { start = +b.dataset.p; render(); });
  seg('data-o', b => { order = b.dataset.o; render(false); });
  seg('data-k', b => { pieKind = b.dataset.k; pie(); });
  $('cbAmt').addEventListener('change', e => { amount = +e.target.value; render(); });
  const pick = e => { const t = e.target.closest('.cb-tp'); if (!t) return; group = t.dataset.g === group ? 'all' : t.dataset.g; render(); };
  $('cbTopics').addEventListener('click', pick);
  $('cbTopics').addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(e); } });
  let rt, lastW = 0; const redraw = () => { clearTimeout(rt); rt = setTimeout(() => { const w = $('cbPlot').clientWidth; if (w && w !== lastW) { lastW = w; pie(); line(); } }, 200); };
  window.addEventListener('resize', redraw); window.addEventListener('orientationchange', redraw); window.addEventListener('load', redraw);
  if (window.ResizeObserver) new ResizeObserver(redraw).observe($('cbPlot'));
  new MutationObserver(() => { pie(); line(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  render();
})();
'''

def build(dest=None):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>What would $1,000 do? — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="The $1,000 board: every Dosh offering side by side, same amount, same period, after fees, with risk shown.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    data = {'months': MONTHS, 'rows': rows(), 'markets': MARKETS, 'spx': walk('SPX', 31, .03)}   # S&P 500 for the chart only (sample)
    js = JS.replace('__DATA__', json.dumps(data, separators=(',', ':')))
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{BASE_CSS}{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / 'compare.html'
    out.write_text(t); print('wrote', out, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else None)
