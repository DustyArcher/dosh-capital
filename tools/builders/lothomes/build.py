"""Build doshpot.html: DoshPot (was DoshLot Homes), a single-page concept mock-up (5 Dec).
56 new solar homes, 7 in each of the 8 Dosh Zones. Homes 1-35 match DoshLot's 35 forex pairs, homes 1-21 its 21 stocks.
Each week the market picks the numbers (top 7 pairs + top stock), and those 8 homes go up for sale. Tickets sell until
the home is paid for (price + 2% Dosh + 4 runner-up prizes + costs); not reached by the deadline = everyone refunded.
Then the next results rank that home's tickets, the top 5 go to a final draw, the winner gets the home.
Everything here is sample. Nothing is for sale. Usage: python3 build.py [output path]"""
import pathlib, re, sys, json, random

SITE = pathlib.Path('/home/claude/dosh-capital/site')
WORK = pathlib.Path('/home/claude/work')
PAGES = (WORK / 'pages/build.py').read_text()
BASE_CSS = re.search(r"BASE_CSS = r'''(.*?)'''", PAGES, re.S).group(1)
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'

# the same pairs, stocks and weekly results as the DoshLot page, and the same zones as DoshProperty
lot = (WORK / 'doshlot/build.py').read_text()
exec(lot[lot.index('PAIRS = '):lot.index('# prize divisions')])
prop = (WORK / 'doshproperty/build.py').read_text()
exec(prop[prop.index('ZONES = ['):prop.index('def load_projects')])

TICKET = 1           # $1 a game (sample)
DOSH = 0.02          # Dosh's share of each home sold
PRIZE = 2500         # each of the 4 runners-up
COSTS = 0.03         # rough: transfer, audited draw, payment fees (sample)
WEEK, DATES, TOP7, TOP3 = HISTORY[0]          # week 48: the numbers that put this round's homes up for sale
NEXT7, NEXTJ = [3, 9, 14, 18, 22, 26, 31], 3   # the results that ranked J03's tickets (sample)

BASE = {'DZ01': 1.45, 'DZ02': 1.75, 'DZ03': 1.65, 'DZ04': 1.6, 'DZ05': 1.15, 'DZ06': .95, 'DZ07': .85, 'DZ08': 1.25}   # $m, sample
ESTATE = {'DZ01': 'Canal Walk', 'DZ02': 'Coastline', 'DZ03': 'Ridge Park', 'DZ04': 'Lagoon View', 'DZ05': 'Hills Edge',
          'DZ06': 'River Bend', 'DZ07': 'Aero Fields', 'DZ08': 'Bayside'}
WALLS = ['#ece6da', '#d9d3c9', '#cdb9a1', '#f3efe8', '#bcc6cf', '#d8c8b1', '#e3dccf', '#c4cbd2']
ROOFS = ['#3a3f47', '#565c63', '#74493a', '#2f3a45', '#6a6e72', '#4a4038']
DLCSS = lot[lot.index("\nCSS = r'''") + 11:lot.index("'''", lot.index("\nCSS = r'''") + 11)]   # DoshLot's exact styles
PROGRESS = {3: 64, 9: 41, 14: 88, 19: 23, 23: 57, 26: 72, 31: 35}
WON = {('F', 11): (46, 'D207'), ('F', 27): (44, 'D104'), ('J', 10): (45, 'D226')}

def homes():
    out, rnd = [], random.Random('doshlot-homes')
    for k in range(56):
        g, n = ('F', k + 1) if k < 35 else ('J', k - 34)
        code, zname, _, _, subs = ZONES[k // 7]
        sub, pc = subs[k % len(subs)]
        beds = rnd.choice([3, 3, 4, 4, 4, 5]); baths = 2 if beds < 5 else 3
        car = rnd.choice([1, 2, 2]); kw = rnd.choice([6.6, 6.6, 8.0, 10.0])
        land = rnd.randrange(300, 660, 10)
        price = round((BASE[code] + (beds - 4) * .12 + rnd.uniform(-.08, .08)) * 1e6, -4)
        target = round(price * (1 + DOSH + COSTS) + 4 * PRIZE, -2)
        h = dict(id=f'{g}{n:02d}', g=g, n=n, zone=code, zname=zname, suburb=sub,
                 address=f'Lot {rnd.randrange(3, 48)}, {ESTATE[code]} estate, {sub} NSW {pc}',
                 beds=beds, baths=baths, car=car, kw=kw, land=land, price=price, target=target,
                 link=PAIRS[n - 1] if g == 'F' else f'{STOCKS[n - 1][0]} · {STOCKS[n - 1][1]}',
                 wall=WALLS[k % len(WALLS)], roof=ROOFS[(k * 5) % len(ROOFS)], style=(k * 7) % 3, tree=k % 4)
        if g == 'J' and n == TOP3[0]: h.update(status='sale', pct=72, ex=True, this=True)   # this week's home (sample)
        elif g == 'J': h.update(status='sale', pct=rnd.randrange(4, 92))
        else: h.update(status='wait', ex=n in TOP7)   # forex homes wait; they're never sold directly
        out.append(h)
    return out

# J03's top five tickets, ranked against the next results (sample)
FINAL = [('D311', [3, 9, 18, 26, 1, 12, 30], 3), ('D203', [3, 9, 14, 18, 22, 26, 5], 7), ('D115', [3, 9, 14, 22, 26, 12, 33], 11),
         ('D027', [9, 14, 18, 31, 2, 20, 33], 15), ('D148', [14, 22, 26, 1, 8, 20, 35], 6)]   # ranked by points: 9, 6, 5, 4, 3
WINNER = 'D311'

def money(v): return f'${v:,.0f}'

def main():
    games = ''.join(f'<option value="{n}"{" selected" if n == 1 else ""}>{n} game{"s" if n > 1 else ""} – ${n * TICKET:.2f}</option>' for n in range(1, 11))
    return f'''<main class="pg dl lh">
  <section class="pg-head pg-w">
    <span class="pg-eyebrow">Concept · not for sale</span>
    <h1>DoshPot</h1>
    <p class="pg-lead">56 brand-new solar homes across Sydney’s 8 Dosh Zones. Pick your homes, and the market decides who wins them. Nobody wins anything until a home is fully paid for, and if it isn’t, everyone gets their money back.</p>
    <p class="lh-sample">Sample homes, prices and results. A concept to work through, not a live product.</p>
  </section>

  <section class="pg-w dl-week pg-panel">
    <div><small>This week</small><b>Week <span id="dlWk">50</span> · <span id="dlDates">7–11 Dec</span></b></div>
    <div><small>Entries close</small><b id="dlClose">Monday 12:00 pm</b><em id="dlCount"></em></div>
    <div><small>Capital raised</small><b id="lhCap">$0</b><em id="lhCapOf"></em></div>
    <div><small>Select no. of games</small><label class="dl-sel"><select id="dlGames" aria-label="Number of games">{games}</select></label></div>
  </section>

  <section class="pg-w dl-play">
    <div class="dl-mid">
      <div class="dl-h dl-tnav"><button type="button" class="dl-arr" data-go="-1" aria-label="Previous ticket">‹</button><h2 id="dlTTitle">Ticket 1 of 5</h2><button type="button" class="dl-arr" data-go="1" aria-label="Next ticket">›</button></div>
      <div class="dl-car" id="dlCar"><div class="dl-ctrack" id="dlTrack"></div></div>
    </div>
    <p class="pg-note dl-lnote">Each number is a home. Forex homes 1–35 match the 35 DoshLot pairs; jackpot homes 1–21 match the 21 stocks. Your picks light up in the homes below.</p>
  </section>

  <section class="pg-w lh-cmp" id="lhCmp">
    <div class="dl-h"><h2>Your ticket vs the DoshLot numbers</h2><span id="lhCmpWhen"></span></div>
    <div class="pg-panel lh-cpanel">
      <div class="lh-win"><small>DoshLot winning numbers · <span id="lhLastWk">last week</span></small><div class="lh-qs" id="lhWinQs"></div></div>
      <div id="lhCmpRows"></div>
      <p class="lh-dnote">This week’s numbers arrive on <b id="lhSat">Saturday</b>: the week’s top 7 forex pairs and the top stock. Until then, here’s how 5 example tickets did against last week’s.</p>
    </div>
  </section>

  <section class="pg-w lh-grid-wrap">
    <div class="dl-h"><h2>The 56 homes</h2><span>7 in each Dosh Zone · tap a home to see it</span></div>
    <div class="lh-legend">
      <span><i class="f"></i>Forex homes 1–35</span>
      <span><i class="j"></i>Jackpot homes 1–21</span>
      <span><i class="pk"></i>On your ticket</span>
      <span><i class="bar"></i>Jackpot homes: paid for so far</span>
    </div>
    <div class="lh-grid" id="lhGrid"></div>
  </section>


  <section class="pg-w lh-round">
    <div class="lh-rhead">
      <div><span class="pg-eyebrow">How a round works</span><h2>From the market to a new home owner</h2></div>
      <button type="button" class="lh-play" id="lhPlay">Play the round ›</button>
    </div>
    <div class="lh-steps" id="lhSteps">
      <button type="button" class="on" data-s="0"><b>1</b>Pick your homes</button>
      <button type="button" data-s="1"><b>2</b>Picks pay for homes</button>
      <button type="button" data-s="2"><b>3</b>Paid for in full</button>
      <button type="button" data-s="3"><b>4</b>Saturday: top 5</button>
      <button type="button" data-s="4"><b>5</b>The final draw</button>
    </div>
    <div class="pg-panel lh-stage" id="lhStage"></div>
  </section>

  <section class="pg-w lh-rules">
    <div class="lh-four">
      <div class="pg-panel"><h3>Paid for, or refunded</h3><p>Ticket money is held in a trust account. If a home isn’t paid for by its deadline, every ticket is refunded in full.</p></div>
      <div class="pg-panel"><h3>2% to Dosh</h3><p>Dosh takes 2% of each home sold, shown in every home’s target. Nothing is taken from a home that doesn’t sell.</p></div>
      <div class="pg-panel"><h3>The market decides</h3><p>On Saturday, the week’s top 7 forex pairs and the top stock rank the tickets, the same as DoshLot. Nobody picks the winners.</p></div>
      <div class="pg-panel"><h3>Five finalists</h3><p>The top 5 tickets go to a final draw. One wins the home; the other four win {money(PRIZE)} each.</p></div>
    </div>
    <p class="pg-note lh-legal"><b>Disclaimer:</b> This is a concept mock-up only. No tickets are sold and nothing here is an offer. A draw for a home must be run under the right permit (in NSW, an art union run for a non-profit), with the structure, the share to the charity and the rules set by a gaming lawyer. 18+ only.</p>
    <p class="lh-todo">{TODO('Legal structure, charity share, ticket price, costs and rules to be set with a NSW gaming lawyer')}</p>
  </section>

  <div class="lh-modal" id="lhModal" aria-hidden="true"><div class="lh-card" role="dialog" aria-modal="true" aria-labelledby="lhCardT" id="lhCard"></div></div>
</main>'''

CSS = DLCSS + r'''
.lh, .lh * { font-variant-numeric: lining-nums; }
.lh.pg h1 { font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }
.lh .pg-w { width: calc(100% - 48px); max-width: 1240px; }
.lh .pg-head { margin-bottom: 10px; }
.lh .pg-lead { max-width: 900px; }
.lh-sample { margin: 40px 0 0; color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; }
.lh-rhead h2 { margin: 6px 0 0; color: #f2f5f9; font: 500 clamp(26px, 3vw, 36px)/1.15 'Cormorant Garamond', serif; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }
.lh { --f: #2f6fe0; --j: #0f7a55; }

/* legend + grid of 56 homes */
.lh-grid-wrap { margin-top: 26px; }
.lh-legend { display: flex; flex-wrap: wrap; gap: 10px 22px; margin-bottom: 14px; color: #c4ccd8; font: 700 12.5px 'Manrope', sans-serif; }
.lh-legend span { display: inline-flex; align-items: center; gap: 8px; }
.lh-legend em { font-style: normal; font-weight: 500; color: #8f9aab; }
.lh-legend i { width: 12px; height: 12px; border-radius: 3px; }
.lh-legend i.f { background: var(--f); } .lh-legend i.j { background: var(--j); }
.lh-legend i.sale { border: 2px solid #ffd76a; box-sizing: border-box; } .lh-legend i.won { background: #3a4352; }
.lh-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.lh-zone { padding: 12px 14px 14px; border-radius: 10px; border: 1px solid rgba(255,255,255,.14); background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); }
.lh-zone h3 { display: flex; align-items: baseline; gap: 8px; margin: 0 0 10px; color: #f2f5f9; font: 800 12.5px 'Manrope', sans-serif; letter-spacing: .08em; text-transform: uppercase; }
.lh-zone h3 em { font-style: normal; color: #8f9aab; font-weight: 600; letter-spacing: .02em; text-transform: none; }
.lh-zone h3 small { margin-left: auto; color: #9ff0cc; font: 700 11px 'Manrope', sans-serif; letter-spacing: .04em; text-transform: none; }
.lh-row { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 7px; }
.lh-sq { position: relative; padding-top: 100%; border-radius: 6px; overflow: hidden; cursor: pointer; background: #1b2330; box-shadow: 0 0 0 1px rgba(255,255,255,.08); transition: box-shadow .45s ease, -webkit-transform .45s ease, transform .45s ease; }
.lh-sq:hover, .lh-sq:focus-visible { -webkit-transform: translateY(-2px); transform: translateY(-2px); box-shadow: 0 0 0 1px rgba(255,255,255,.4); outline: none; }
.lh-sq .pic { position: absolute; top: 0; left: 0; width: 100%; height: 100%; }
.lh-sq .pic svg { display: block; width: 100%; height: 100%; }
.lh-sq b { position: absolute; left: 4px; top: 4px; min-width: 22px; padding: 1px 5px; border-radius: 4px; color: #fff; font: 800 10.5px/15px 'Manrope', sans-serif; text-align: center; box-sizing: border-box; }
.lh-sq.f b { background: var(--f); } .lh-sq.j b { background: var(--j); color: #fff; }
.lh-sq.sale::after { content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: rgba(0,0,0,.45); }
.lh-sq.sale u { position: absolute; left: 0; bottom: 0; z-index: 1; height: 3px; background: #ffd76a; text-decoration: none; }
.lh-sq.won .pic { opacity: .35; }
.lh-sq.won::before { content: 'WON'; position: absolute; left: 0; right: 0; top: 50%; z-index: 1; margin-top: -8px; color: #fff; font: 800 10px/16px 'Manrope', sans-serif; letter-spacing: .14em; text-align: center; }
.lh-sq.pulse { -webkit-animation: lhPulse 1.6s ease 2; animation: lhPulse 1.6s ease 2; }
@-webkit-keyframes lhPulse { 50% { box-shadow: 0 0 0 5px rgba(255,215,106,.55); } }
@keyframes lhPulse { 50% { box-shadow: 0 0 0 5px rgba(255,215,106,.55); } }

/* the round */
.lh-round { margin-top: 64px; }
.lh-rhead { display: flex; align-items: flex-end; justify-content: space-between; gap: 18px; margin-bottom: 18px; }
.lh-play { flex: none; height: 44px; padding: 0 22px; border: 0; border-radius: 0; background: #fff; color: #0f1724; font: 800 14px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease; }
.lh-play:hover { background: #e9edf3; }
.lh-steps { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; margin-bottom: 12px; }
.lh-steps button { display: flex; align-items: center; gap: 10px; height: 48px; padding: 0 14px; border: 1px solid rgba(255,255,255,.14); border-radius: 6px; background: rgba(255,255,255,.03); color: #aab4c3; font: 700 13px 'Manrope', sans-serif; text-align: left; cursor: pointer; transition: background .5s ease, color .5s ease, border-color .5s ease; }
.lh-steps button b { display: inline-flex; align-items: center; justify-content: center; flex: none; width: 24px; height: 24px; border-radius: 50%; background: rgba(255,255,255,.1); color: #f2f5f9; font: 800 12px 'Manrope', sans-serif; transition: background .5s ease, color .5s ease; }
.lh-steps button.on { border-color: #ffd76a; background: rgba(255,215,106,.08); color: #f2f5f9; }
.lh-steps button.on b, .lh-steps button.done b { background: #ffd76a; color: #1b1606; }
.lh-stage { position: relative; min-height: 360px; padding: 28px 30px; }
.lh-pane { -webkit-animation: lhIn .8s ease both; animation: lhIn .8s ease both; }
@-webkit-keyframes lhIn { from { opacity: 0; -webkit-transform: translateY(8px); } to { opacity: 1; -webkit-transform: none; } }
@keyframes lhIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.lh-pts { margin-top: 26px; }
.lh-pts h4 { margin: 0 0 12px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.lh-pgrid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.lh-cupi.lh-pct { font: 800 16px 'Manrope', sans-serif; }
.lh-pgrid > div { display: flex; align-items: center; gap: 12px; padding: 12px 14px; border-radius: 8px; border: 1px solid rgba(255,255,255,.1); background: rgba(255,255,255,.03); }
.lh-pgrid p { margin: 0; color: #aab4c3; font: 500 13px/1.45 'Manrope', sans-serif; }
.lh-pgrid p b { color: #f2f5f9; font-weight: 700; }
.lh-pgrid .lh-q { flex: none; }
.lh-cupi { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border-radius: 5px; background: rgba(255,215,106,.14); color: #ffd76a; }
.lh-cupi svg { width: 20px; height: 20px; }
html.light .lh-pgrid > div { background: #faf8f4; border-color: #ece8df; } html.light .lh-pgrid p { color: #4a515c; } html.light .lh-pgrid p b { color: #15191f; }
html.light .lh-pts h4 { color: #5d6470; } html.light .lh-cupi { background: #fdf3d8; color: #9a7220; }
@media (max-width: 860px) { .lh-pgrid { grid-template-columns: 1fr; } }
.lh-pane > h3 { margin: 0; color: #f2f5f9; font: 800 18px 'Manrope', sans-serif; }
.lh-pane > p { max-width: 760px; margin: 8px 0 0; color: #aab4c3; font: 400 14.5px/1.6 'Manrope', sans-serif; }
.lh-pane > p b { color: #f2f5f9; }
.lh-balls { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 14px; margin-top: 22px; }
.lh-ball { width: 74px; text-align: center; -webkit-animation: lhIn .7s ease both; animation: lhIn .7s ease both; }
.lh-ball i { display: flex; align-items: center; justify-content: center; width: 52px; height: 52px; margin: 0 auto; border-radius: 50%; background: #2f6fe0; color: #fff; font: 800 18px 'Manrope', sans-serif; font-style: normal; }
.lh-ball.j i { background: #0f7a55; color: #fff; box-shadow: none; }
.lh-ball b { display: block; margin-top: 8px; color: #f2f5f9; font: 800 12px 'Manrope', sans-serif; white-space: nowrap; }
.lh-ball small { display: block; margin-top: 2px; color: #5fd39a; font: 700 11px 'Manrope', sans-serif; }
.lh-plus { align-self: center; margin: 0 4px 34px; color: #8f9aab; font: 700 22px 'Manrope', sans-serif; }
.lh-mini { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-top: 22px; }
.lh-mc { display: grid; grid-template-columns: 78px minmax(0, 1fr); gap: 12px; align-items: center; padding: 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,.12); background: rgba(0,0,0,.18); cursor: pointer; transition: border-color .45s ease; -webkit-animation: lhIn .7s ease both; animation: lhIn .7s ease both; }
.lh-mc:hover { border-color: rgba(255,255,255,.4); }
.lh-mc .pic { position: relative; height: 58px; border-radius: 5px; overflow: hidden; }
.lh-mc .pic svg { display: block; width: 100%; height: 100%; }
.lh-mc b { display: block; color: #f2f5f9; font: 800 13px 'Manrope', sans-serif; }
.lh-mc small { display: block; margin-top: 2px; color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lh-mc .bar { position: relative; height: 2px; margin-top: 8px; border-radius: 2px; background: rgba(255,255,255,.1); }
.lh-mc .bar i { position: absolute; left: 0; top: 0; height: 2px; border-radius: 2px; background: #ffd76a; }
.lh-mc .bar em { position: absolute; right: 0; top: -15px; color: #ffd76a; font: 800 10.5px 'Manrope', sans-serif; font-style: normal; }
.lh-tag { display: inline-block; margin-right: 6px; padding: 1px 6px; border-radius: 4px; color: #fff; font: 800 10.5px/15px 'Manrope', sans-serif; }
.lh-tag.f { background: var(--f); } .lh-tag.j { background: var(--j); color: #fff; }
.lh-two { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 34px; align-items: start; margin-top: 22px; }
.lh-big { display: grid; grid-template-columns: 150px minmax(0, 1fr); gap: 16px; align-items: center; }
.lh-big .pic { height: 104px; border-radius: 6px; overflow: hidden; }
.lh-big .pic svg { display: block; width: 100%; height: 100%; }
.lh-big h4 { margin: 0; color: #f2f5f9; font: 800 15px 'Manrope', sans-serif; }
.lh-big p { margin: 4px 0 0; color: #8f9aab; font: 600 12.5px 'Manrope', sans-serif; }
.lh-prog { margin-top: 22px; }
.lh-prog .top { display: flex; justify-content: space-between; color: #c4ccd8; font: 700 12.5px 'Manrope', sans-serif; }
.lh-prog .top b { color: #ffd76a; }
.lh-prog .trk { position: relative; height: 6px; margin-top: 8px; border-radius: 6px; background: rgba(255,255,255,.1); overflow: hidden; }
.lh-prog .trk i { position: absolute; left: 0; top: 0; bottom: 0; width: 0; border-radius: 6px; background: linear-gradient(90deg, #d4a83c, #ffd76a); transition: width 2.6s cubic-bezier(.4,0,.2,1); }
.lh-prog p { margin: 10px 0 0; color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.lh-sum { width: 100%; border-collapse: collapse; color: #c4ccd8; font: 600 13.5px 'Manrope', sans-serif; }
.lh-sum td { padding: 9px 0; border-bottom: 1px solid rgba(255,255,255,.08); }
.lh-sum td:last-child { text-align: right; color: #f2f5f9; font-weight: 800; }
.lh-sum tr.t td { border-bottom: 0; padding-top: 12px; color: #f2f5f9; font-weight: 800; } .lh-sum tr.t td:last-child { color: #ffd76a; font-size: 15px; }
.lh-sum small { color: #8f9aab; font-weight: 500; }
.lh-res { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 18px; color: #8f9aab; font: 700 12px 'Manrope', sans-serif; }
.lh-c { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 50%; background: #d3d9e1; color: #15191f; font: 800 12px 'Manrope', sans-serif; transition: background .6s ease, color .6s ease; }
.lh-c.j { background: #0f7a55; color: #fff; }
.lh-c.dim { background: rgba(255,255,255,.08); color: #6b7686; }
.lh-tix { margin-top: 16px; }
.lh-tk .nums .lh-q { width: 30px; height: 30px; font-size: 12px; }
.lh .lh-tk .nums .lh-q.hit, .lh .lh-tk .nums .lh-q.jw { color: #fff; }
.lh .lh-tk .nums .lh-q.j.miss { background: #1f8f66; color: #fff; }   /* other jackpot numbers: green, a little lighter than the winning 03 */
.lh .lh-tk .nums .lh-q.j.miss { background: #1a8f65; color: #fff; }   /* other jackpot numbers: a lighter green */
html.light .lh .lh-tk .nums .lh-q.j.miss { background: #2aa577; }
@media (min-width: 1000px) { .lh-pane > p.wide { max-width: none; } }
.lh-stage .lh-balls { margin-top: 32px; margin-bottom: 26px; }   /* more room above and below the result balls */
@media (max-width: 760px) { .lh-stage .lh-balls { margin-top: 24px; margin-bottom: 18px; } }   /* the step 4 note on 2 lines on desktop */
.lh .lh-q.j.jw { background: #0a5a3e; box-shadow: inset 0 0 0 1.5px #e0b44a; }   /* the winning jackpot number: darker green, thin gold outline */
@media (max-width: 760px) { .lh-tk .nums .lh-q { width: 24px; height: 24px; font-size: 10.5px; } .lh-tk .nums { gap: 3px; } }
.lh-tk .hit b { color: #ffd76a; font-weight: 800; } html.light .lh-tk .hit b { color: #9a7220; }
.lh-tk { display: grid; grid-template-columns: 34px 70px minmax(0, 1fr) 130px; align-items: center; gap: 14px; padding: 10px 0; border-top: 1px solid rgba(255,255,255,.07); -webkit-animation: lhIn .7s ease both; animation: lhIn .7s ease both; }
.lh-tk .rk { color: #ffd76a; font: 800 15px 'Manrope', sans-serif; }
.lh-tk .who { color: #f2f5f9; font: 800 13.5px 'Manrope', sans-serif; }
.lh-tk .nums { display: flex; flex-wrap: wrap; gap: 5px; }
.lh-tk .nums .sep { width: 8px; }
.lh-tk .hit { text-align: right; color: #5fd39a; font: 800 13px 'Manrope', sans-serif; }
.lh-fin { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; margin-top: 24px; }
.lh-fc { padding: 16px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,.14); background: rgba(0,0,0,.2); text-align: center; transition: border-color .35s ease, background .35s ease, -webkit-transform .35s ease, transform .35s ease; }
.lh-fc b { display: block; color: #f2f5f9; font: 800 16px 'Manrope', sans-serif; }
.lh-fc small { display: block; margin-top: 4px; color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; }
.lh-fc.hl { border-color: #ffd76a; background: rgba(255,215,106,.1); }
.lh-fc.win { border-color: #ffd76a; background: linear-gradient(180deg, rgba(255,215,106,.28), rgba(212,168,60,.12)); -webkit-transform: translateY(-4px); transform: translateY(-4px); }
.lh-fc.win small { color: #ffd76a; }
.lh-fc.lose small, .lh-fc.win small { color: #ffd76a; font-weight: 500; }
.lh-fc.win { border-width: .5px; border-color: rgba(255,215,106,.75); }
.lh-pop { display: inline-block; margin-right: 5px; font-size: 14px; line-height: 1; -webkit-animation: lhPop .7s cubic-bezier(.22,.8,.3,1) both; animation: lhPop .7s cubic-bezier(.22,.8,.3,1) both; }
@-webkit-keyframes lhPop { from { opacity: 0; -webkit-transform: scale(.3) rotate(-30deg); } to { opacity: 1; -webkit-transform: none; } }
@keyframes lhPop { from { opacity: 0; transform: scale(.3) rotate(-30deg); } to { opacity: 1; transform: none; } }
html.light .lh-fc.lose small { color: #9a7220; }
/* 'From the market to a new home owner': the hero navy and glow */
.lh .lh-stage { background: radial-gradient(60% 80% at 80% 0%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }
html.light .lh .lh-stage { background: #fff; }
.lh-winner { margin-top: 22px; padding: 16px 18px; border-radius: 8px; border: 1px solid rgba(255,215,106,.4); background: rgba(255,215,106,.08); color: #f2f5f9; font: 700 14px/1.5 'Manrope', sans-serif; opacity: 0; transition: opacity 1s ease; }
.lh-winner.show { opacity: 1; }
.lh-winner b { color: #ffd76a; }

/* the pop-out card */
.lh-modal { position: fixed; top: 0; left: 0; right: 0; bottom: 0; z-index: 1000; display: flex; align-items: center; justify-content: center; padding: 20px; background: rgba(5,8,14,.72); opacity: 0; visibility: hidden; transition: opacity .5s ease, visibility .5s ease; }
.lh-modal.open { opacity: 1; visibility: visible; }
.lh-card { position: relative; display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); width: 100%; max-width: 920px; max-height: 100%; overflow: auto; border-radius: 10px; border: 1px solid rgba(255,255,255,.16); background: #141b26; box-shadow: 0 30px 80px rgba(0,0,0,.55); -webkit-transform: translateY(18px) scale(.98); transform: translateY(18px) scale(.98); transition: -webkit-transform .6s cubic-bezier(.22,.8,.3,1), transform .6s cubic-bezier(.22,.8,.3,1); }
.lh-modal.open .lh-card { -webkit-transform: none; transform: none; }
.lh-card .side { background: #0f1520; }
.lh-card .pic { position: relative; padding-top: 66.67%; }   /* 3:2, the drawing's own shape, so nothing is cropped */
.lh-card .pic svg { position: absolute; top: 0; left: 0; display: block; width: 100%; height: 100%; }
.lh-card .cap { display: flex; align-items: center; gap: 14px; padding: 18px 22px; }
.lh-card .cap .lh-ball { width: auto; -webkit-animation: none; animation: none; }
.lh-card .cap .lh-ball:not(.j) i { background: #2f6fe0; color: #fff; }
.lh-card .cap .lh-ball i { width: 44px; height: 44px; font-size: 15px; }
.lh-card .cap b { display: block; color: #f2f5f9; font: 800 13.5px 'Manrope', sans-serif; }
.lh-card .cap small { display: block; margin-top: 3px; color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; }
html.light .lh-card .side { background: #f6f4ef; } html.light .lh-card .cap b { color: #15191f; } html.light .lh-card .cap small { color: #5d6470; }
.lh-card .info { padding: 26px 26px 24px; }
.lh-x { position: absolute; top: 12px; right: 12px; z-index: 2; width: 36px; height: 36px; border: 0; border-radius: 50%; background: rgba(0,0,0,.5); color: #fff; font: 700 18px 'Manrope', sans-serif; cursor: pointer; }
.lh-card h3 { margin: 10px 0 0; color: #f2f5f9; font: 500 30px/1.1 'Cormorant Garamond', serif; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }
.lh-card .addr { margin: 6px 0 0; color: #aab4c3; font: 600 13px/1.5 'Manrope', sans-serif; }
.lh-card .price { margin: 14px 0 0; color: #f2f5f9; font: 800 26px 'Manrope', sans-serif; }
.lh-feat { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin: 18px 0 0; padding: 0; list-style: none; }
.lh-feat li { display: flex; align-items: center; gap: 10px; padding: 10px 12px; border-radius: 6px; background: rgba(255,255,255,.05); color: #dfe5ee; font: 700 13px 'Manrope', sans-serif; }
.lh-feat svg { flex: none; width: 20px; height: 20px; fill: none; stroke: #9ff0cc; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.lh-st { margin-top: 18px; padding: 14px; border-radius: 8px; background: rgba(255,215,106,.07); border: 1px solid rgba(255,215,106,.25); color: #dfe5ee; font: 600 13px/1.5 'Manrope', sans-serif; }
.lh-st b { color: #ffd76a; }
.lh-st .trk { position: relative; height: 4px; margin: 10px 0 6px; border-radius: 4px; background: rgba(255,255,255,.1); }
.lh-st .trk i { position: absolute; left: 0; top: 0; height: 4px; border-radius: 4px; background: #ffd76a; }
.lh-st.wait { background: rgba(255,255,255,.04); border-color: rgba(255,255,255,.12); } .lh-st.wait b { color: #f2f5f9; }
.lh-st.won { background: rgba(95,211,154,.08); border-color: rgba(95,211,154,.3); } .lh-st.won b { color: #5fd39a; }
.lh-buy { display: inline-block; margin-top: 18px; padding: 13px 20px; border: 0; border-radius: 0; background: #000; color: #9ff0cc; font: 800 14px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease; }
.lh-buy:hover { background: #0b0d12; }

.lh-rules { margin-top: 56px; }
/* homes in the DoshLot lists: a small picture (tap to open the home) */
.lh .dl-it .lh-th { flex: none; display: block; width: 46px; height: 32px; border-radius: 4px; overflow: hidden; cursor: zoom-in; box-shadow: 0 0 0 1px rgba(255,255,255,.12); transition: box-shadow .4s ease; }
.lh .dl-it .lh-th:hover { box-shadow: 0 0 0 2px #ffd76a; }
.lh .dl-it .lh-th svg { display: block; width: 100%; height: 100%; }
/* the ticket on its own, centred, like the Powerball ticket */
.lh .dl-play { grid-template-columns: minmax(0, 560px); grid-template-areas: "t" "n"; justify-content: center; }
.lh .dl-lnote { text-align: center; }
/* square numbers, not circles */
.lh .dl-n { border-radius: 5px; }
.lh .dl-t .dl-n.on { background: #2f6fe0 !important; border-color: #2f6fe0 !important; color: #fff !important; box-shadow: none !important; }   /* flat */
.lh .dl-t .dl-grid.s .dl-n.on { background: #0f7a55 !important; border-color: #0f7a55 !important; color: #fff !important; }
.lh .dl-row i:not(.s):not(.e), .lh .lh-drow i:not(.s):not(.e) { background: #2f6fe0 !important; border-color: #2f6fe0 !important; color: #fff !important; box-shadow: none !important; }
.lh .dl-row i.s, .lh .lh-drow i.s { background: #0f7a55 !important; border-color: #0f7a55 !important; color: #fff !important; box-shadow: none !important; }
.lh .dl-row i, .lh .lh-drow i { border-radius: 4px !important; }
.lh-legend i.pk { border: 2px solid #ffd76a; box-sizing: border-box; } .lh-legend i.bar { height: 3px !important; border-radius: 2px !important; background: #ffd76a; }
html.light .lh-legend i.pk { border-color: #d4a83c; } html.light .lh-legend i.bar { background: #d4a83c; }
.lh-sq.pk { box-shadow: 0 0 0 2px #ffd76a; } html.light .lh-sq.pk { box-shadow: 0 0 0 2px #d4a83c; }
.lh-sq u { position: absolute; left: 0; bottom: 0; z-index: 1; height: 3px; background: #ffd76a; text-decoration: none; }
.lh-sq::after { content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: rgba(0,0,0,.45); }
.lh-sq.won::after, .lh-sq.f::after { display: none; }   /* forex homes aren't for sale: no bar */
html.light .lh-sq u { background: #d4a83c; }
.lh-grid-wrap { margin-top: 56px; }
.lh .dl-rev .dl-rows { max-height: 300px; overflow-y: auto; -webkit-overflow-scrolling: touch; }   /* 10 games scroll inside, the ticket keeps its size */
/* the 56 homes: forex zones on dark blue, then a gap, then the jackpot zones on dark green */
.lh-grid { display: block; }
.lh-gf { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }   /* 5 forex zones in 2 rows (3 + 2, centred), same size as the jackpot zones */
.lh-gf > .lh-zone { grid-column: span 2; }
.lh-gf > .lh-zone:nth-child(4) { grid-column: 2 / span 2; }
.lh-gf .lh-row { gap: 5px; }
.lh-gj { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-top: 40px; }
.lh .lh-zone.f { border-color: rgba(120,160,220,.18); background: radial-gradient(70% 90% at 85% 0%, rgba(110,160,220,.14), transparent 70%), #0f1724; }
.lh .lh-zone.j { border-color: rgba(95,211,154,.2); background: radial-gradient(70% 90% at 85% 0%, rgba(95,211,154,.13), transparent 70%), #0b2219; }
.lh-gj .lh-row { gap: 5px; }
html.light .lh .lh-zone.f { background: #eef3fb; border-color: #d6e2f5; } html.light .lh .lh-zone.j { background: #e8f5ee; border-color: #c8e6d6; }
@media (max-width: 1000px) { .lh-gj, .lh-gf { grid-template-columns: 1fr; } .lh-gf > .lh-zone, .lh-gf > .lh-zone:nth-child(4) { grid-column: auto; } }
/* the winner: one card, 1.5x a finalist card, with a gold cup and stars */
.lh-champ { position: relative; width: 340px; max-width: 100%; margin: 30px auto 0; padding: 26px 20px 22px; border-radius: 12px; border: .5px solid rgba(255,215,106,.7); background: linear-gradient(180deg, rgba(255,215,106,.22), rgba(212,168,60,.08)); text-align: center; opacity: 0; -webkit-transform: translateY(10px) scale(.96); transform: translateY(10px) scale(.96); transition: opacity .9s ease, -webkit-transform .9s cubic-bezier(.22,.8,.3,1), transform .9s cubic-bezier(.22,.8,.3,1); }
.lh-champ.show { opacity: 1; -webkit-transform: none; transform: none; }
.lh-cup { position: relative; width: 104px; height: 104px; margin: 0 auto; }
.lh-cup svg.cup { position: relative; z-index: 1; display: block; width: 104px; height: 104px; }
.lh-cup .st { position: absolute; left: 50%; top: 42%; width: 20px; height: 20px; margin: -10px 0 0 -10px; opacity: 0; }
.lh-cup .st svg { display: block; width: 100%; height: 100%; }
@-webkit-keyframes lhS0 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(-62px,-40px) scale(1) rotate(160deg); } }
@keyframes lhS0 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(-62px,-40px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s0 { -webkit-animation: lhS0 1.8s ease-out 0s infinite; animation: lhS0 1.8s ease-out 0s infinite; }
@-webkit-keyframes lhS1 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(60px,-46px) scale(1) rotate(160deg); } }
@keyframes lhS1 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(60px,-46px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s1 { -webkit-animation: lhS1 1.8s ease-out 0.25s infinite; animation: lhS1 1.8s ease-out 0.25s infinite; }
@-webkit-keyframes lhS2 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(-70px,10px) scale(1) rotate(160deg); } }
@keyframes lhS2 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(-70px,10px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s2 { -webkit-animation: lhS2 1.8s ease-out 0.5s infinite; animation: lhS2 1.8s ease-out 0.5s infinite; }
@-webkit-keyframes lhS3 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(72px,6px) scale(1) rotate(160deg); } }
@keyframes lhS3 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(72px,6px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s3 { -webkit-animation: lhS3 1.8s ease-out 0.75s infinite; animation: lhS3 1.8s ease-out 0.75s infinite; }
@-webkit-keyframes lhS4 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(-38px,-66px) scale(1) rotate(160deg); } }
@keyframes lhS4 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(-38px,-66px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s4 { -webkit-animation: lhS4 1.8s ease-out 1s infinite; animation: lhS4 1.8s ease-out 1s infinite; }
@-webkit-keyframes lhS5 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(36px,-70px) scale(1) rotate(160deg); } }
@keyframes lhS5 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(36px,-70px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s5 { -webkit-animation: lhS5 1.8s ease-out 1.25s infinite; animation: lhS5 1.8s ease-out 1.25s infinite; }
@-webkit-keyframes lhS6 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(0px,-78px) scale(1) rotate(160deg); } }
@keyframes lhS6 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(0px,-78px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s6 { -webkit-animation: lhS6 1.8s ease-out 0.6s infinite; animation: lhS6 1.8s ease-out 0.6s infinite; }
@-webkit-keyframes lhS7 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(-54px,44px) scale(1) rotate(160deg); } }
@keyframes lhS7 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(-54px,44px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s7 { -webkit-animation: lhS7 1.8s ease-out 1.4s infinite; animation: lhS7 1.8s ease-out 1.4s infinite; }
@-webkit-keyframes lhS8 { 0% { opacity: 0; -webkit-transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; -webkit-transform: translate(56px,42px) scale(1) rotate(160deg); } }
@keyframes lhS8 { 0% { opacity: 0; transform: translate(0,0) scale(.3); } 25% { opacity: 1; } 100% { opacity: 0; transform: translate(56px,42px) scale(1) rotate(160deg); } }
.lh-champ.show .lh-cup .st.s8 { -webkit-animation: lhS8 1.8s ease-out 0.9s infinite; animation: lhS8 1.8s ease-out 0.9s infinite; }
.lh-champ b { display: block; margin-top: 10px; color: #f2f5f9; font: 800 24px 'Manrope', sans-serif; }
.lh-champ small { display: block; margin-top: 6px; color: #ffd76a; font: 500 17px 'Manrope', sans-serif; }
.lh-pane > p.lh-note { max-width: 640px; margin: 18px auto 0; color: #8f9aab; font: 500 13px/1.6 'Manrope', sans-serif; text-align: center; opacity: 0; transition: opacity 1s ease .4s; }
.lh-pane > p.lh-note.show { opacity: 1; }
html.light .lh-champ { background: linear-gradient(180deg, #fdf0c8, #fdf8ea); border-color: #d4a83c; } html.light .lh-champ b { color: #15191f; } html.light .lh-champ small { color: #9a7220; } html.light .lh-note { color: #5d6470; }
/* Check out: a smaller square button, like the site's other buttons */
.lh .dl-go { display: block; width: auto; min-width: 160px; height: 42px; margin: 0 auto; padding: 0 26px; border-radius: 0; font-size: 14px; }
/* the 4 boxes on top as separate cards */
.lh .dl-week, html.light .lh .dl-week { gap: 12px; padding: 0; border: 0 !important; background: none !important; box-shadow: none !important; }
.lh .dl-week > div { padding: 16px 20px; border: 1px solid rgba(255,255,255,.12) !important; border-radius: 10px; background: radial-gradient(70% 90% at 80% 20%, rgba(110,160,220,.14), transparent 70%), #0f1724; }   /* dark: the home page hero panel colour and glow */
.lh .dl-t { background: radial-gradient(60% 55% at 70% 40%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }   /* the numbers panel, same hero colour and glow */
html.light .lh .dl-t { background: #fff; }
/* compare panel: matching squares get a thin white outline */
.lh .lh-q.hit, html.light .lh .lh-q.hit { box-shadow: inset 0 0 0 1.5px #fff; }
/* the steps below keep the 3D silver and gold balls */
.lh-stage .lh-ball i { background: radial-gradient(circle at 35% 30%, #ffffff 0%, #dfe4ea 40%, #9aa6b4 100%); color: #15191f; box-shadow: 0 6px 14px rgba(0,0,0,.35); }
.lh-stage .lh-ball.j i { background: radial-gradient(circle at 35% 30%, #fff3c9 0%, #f0cd6c 42%, #a8812a 100%); color: #1b1606; }
.lh-stage .lh-c.j { background: #e8c46a; color: #15191f; }
.lh .dl-tfoot { background: #2a3749; }   /* dark: the Clear / AutoFill bar in the previous slate grey (trial) */
.lh .dl-tfoot button:hover { background: rgba(255,255,255,.06); }
html.light .lh .dl-tfoot { background: none; }
html.light .lh .dl-week > div { border-color: #ece8df !important; background: #fff; box-shadow: 0 8px 22px -14px rgba(20,24,34,.18); }
.lh .dl-week em#lhCapOf { color: #8f9aab; } html.light .lh .dl-week em#lhCapOf { color: #5d6470; }
/* your ticket vs the DoshLot numbers */
.lh-cmp { margin-top: 48px; }
.lh-cpanel { padding: 18px 20px 16px; }
.lh-win small { display: block; margin-bottom: 10px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.lh-qs { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.lh-q { display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border-radius: 5px; background: #2f6fe0; color: #fff; font: 800 13px 'Manrope', sans-serif; transition: background .6s ease, color .6s ease, box-shadow .6s ease; }
.lh-q.j { background: #0f7a55; color: #fff; } .lh-q.gap { margin-left: 10px; }
.lh-q.miss { background: rgba(255,255,255,.07); color: #8f9aab; } .lh-q.hit { box-shadow: 0 0 0 2px #5fd39a; }
.lh-q.e { background: none; box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.2); }
.lh-crow { display: grid; grid-template-columns: 80px auto minmax(0, 1fr); align-items: center; gap: 12px; margin-top: 16px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,.08); }
.lh-crow em { color: #8f9aab; font: 700 12px 'Manrope', sans-serif; font-style: normal; }
.lh-crow b { text-align: right; color: #5fd39a; font: 800 13.5px 'Manrope', sans-serif; }
html.light .lh-q.miss { background: #ece8df; color: #8a909a; } html.light .lh-q.e { box-shadow: inset 0 0 0 1.5px #d4cfc4; } html.light .lh-crow { border-top-color: #ece8df; }
html.light .lh-crow b { color: #1f8a55; } html.light .lh-crow em, html.light .lh-win small { color: #5d6470; } html.light .lh-q.hit { box-shadow: 0 0 0 2px #1f8a55; }
@media (max-width: 760px) {
  .lh .dl-week { gap: 8px; } .lh .dl-week > div { padding: 12px 14px; }
  .lh-q { width: 28px; height: 28px; font-size: 11.5px; } .lh-qs { gap: 4px; } .lh-q.gap { margin-left: 6px; }
  .lh-crow { grid-template-columns: 1fr; gap: 8px; } .lh-crow b { text-align: left; }
}
.lh .dl-it b.pc, .lh .dl-it b.won { flex: none; padding: 0; border: 0; background: none; box-shadow: none; }
.lh .dl-it b.pc { color: #ffd76a; } .lh .dl-it b.won { color: #8f9aab; font-size: 11px; letter-spacing: .08em; }
html.light .lh .dl-it b.pc { color: #9a7220; }
.lh .dl-it.won { opacity: .55; cursor: default; }
.lh-dash { margin-top: 40px; }
.lh-dpanel { padding: 8px 18px 16px; }
.lh-drow { display: grid; grid-template-columns: 80px auto minmax(0, 1fr); align-items: center; gap: 10px; padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,.07); }
.lh-drow .dl-row { width: auto; margin: 0; padding: 0; border: 0; background: none; }
.lh-drow em { width: 64px; color: #8f9aab; font: 700 12px 'Manrope', sans-serif; font-style: normal; }
.lh-drow .w { text-align: right; color: #ffd76a; font: 700 12px 'Manrope', sans-serif; }
.lh-dnote { margin: 12px 0 0; color: #8f9aab; font: 600 12.5px 'Manrope', sans-serif; }
html.light .lh-drow { border-bottom-color: #ece8df; } html.light .lh-drow .w { color: #9a7220; } html.light .lh-dnote, html.light .lh-drow em { color: #5d6470; }
.lh-four { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.lh-four > div { padding: 18px; }
.lh-four h3 { margin: 0 0 6px; color: #f2f5f9; font: 700 14.5px 'Manrope', sans-serif; }
.lh-four p { margin: 0; color: #aab4c3; font: 400 13px/1.6 'Manrope', sans-serif; }
.lh-legal { max-width: none; margin-top: 26px; font-size: 14.5px; line-height: 1.75; }
.lh-legal b { color: #dfe5ee; }
.lh-todo { margin: 8px 0 0; }

/* light */
html.light .lh h2, html.light .lh-zone h3, html.light .lh-pane > h3, html.light .lh-pane > p b, html.light .lh-ball b, html.light .lh-mc b, html.light .lh-big h4,
html.light .lh-sum td:last-child, html.light .lh-sum tr.t td, html.light .lh-tk .who, html.light .lh-fc b, html.light .lh-winner, html.light .lh-four h3, html.light .lh-legal b,
html.light .lh-card h3, html.light .lh-card .price, html.light .lh-feat li, html.light .lh-st, html.light .lh-st.wait b, html.light .lh-steps button.on { color: #15191f; }
html.light .lh-legend { color: #3a414b; } html.light .lh-legend em, html.light .lh-zone h3 em, html.light .lh-mc small, html.light .lh-big p, html.light .lh-prog p, html.light .lh-sum small, html.light .lh-res, html.light .lh-fc small, html.light .lh-card .addr { color: #5d6470; }
html.light .lh-pane > p, html.light .lh-four p, html.light .lh-steps button, html.light .lh-sum, html.light .lh-prog .top { color: #4a515c; }
html.light .lh-zone { background: #fff; border-color: #ece8df; } html.light .lh-zone h3 small { color: #0f8a62; }
html.light .lh-sq { background: #eef1f4; box-shadow: 0 0 0 1px rgba(0,0,0,.08); }
html.light .lh-sq.sale u { background: #d4a83c; } html.light .lh-legend i.sale { border-color: #d4a83c; } html.light .lh-legend i.won { background: #c9ced6; }
html.light .lh-sq.won::before { color: #15191f; }
html.light .lh-play { background: #15191f; color: #fff; } html.light .lh-play:hover { background: #2a313b; }
html.light .lh-steps button { background: #fff; border-color: #e2ded4; } html.light .lh-steps button b { background: #ece8df; color: #15191f; }
html.light .lh-steps button.on { border-color: #d4a83c; background: #fdf7e8; }
html.light .lh-mc { background: #faf8f4; border-color: #ece8df; } html.light .lh-mc .bar, html.light .lh-prog .trk, html.light .lh-st .trk { background: #ece8df; }
html.light .lh-mc .bar i { background: #d4a83c; } html.light .lh-mc .bar em, html.light .lh-prog .top b, html.light .lh-tk .rk { color: #9a7220; }
html.light .lh-sum td { border-bottom-color: #ece8df; } html.light .lh-sum tr.t td:last-child { color: #9a7220; }
html.light .lh-tk { border-top-color: #ece8df; } html.light .lh-tk .hit, html.light .lh-ball small { color: #1f8a55; }
html.light .lh-c.dim { background: #ece8df; color: #9aa1ab; }
html.light .lh-fc { background: #faf8f4; border-color: #e2ded4; } html.light .lh-fc.hl, html.light .lh-fc.win { border-color: #d4a83c; background: #fdf3d8; } html.light .lh-fc.win small { color: #9a7220; }
html.light .lh-winner { background: #fdf7e8; border-color: #e7cf8c; } html.light .lh-winner b { color: #9a7220; }
html.light .lh-card { background: #fff; border-color: #e2ded4; box-shadow: 0 30px 80px rgba(0,0,0,.25); }
html.light .lh-feat li { background: #f6f4ef; } html.light .lh-feat svg { stroke: #0f8a62; }
html.light .lh-st { background: #fdf7e8; border-color: #ecd9a4; } html.light .lh-st b { color: #9a7220; }
html.light .lh-st.wait { background: #f6f4ef; border-color: #ece8df; } html.light .lh-st.won { background: #eaf7f0; border-color: #bfe6d2; } html.light .lh-st.won b { color: #1f8a55; }
html.light .lh-sample { color: #9a7220; }

/* tablet and phone */
@media (max-width: 1000px) {
  .lh-mini { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .lh-four { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .lh-steps { grid-template-columns: repeat(5, minmax(0, 1fr)); }
  .lh-steps button { flex-direction: column; justify-content: center; gap: 4px; height: 64px; padding: 0 6px; font-size: 11.5px; text-align: center; }
}
@media (max-width: 860px) {
  .lh-grid { grid-template-columns: 1fr; }
  .lh-two { grid-template-columns: 1fr; gap: 22px; }
  .lh-card { grid-template-columns: 1fr; }
}
@media (max-width: 760px) {
  .lh .pg-w { width: calc(100% - 32px); }
  .lh-rhead { display: block; } .lh-play { margin-top: 16px; }
  .lh-stage { padding: 20px 16px; min-height: 0; }
  .lh-steps { gap: 5px; } .lh-steps button { font-size: 10.5px; }
  .lh-ball { width: 58px; } .lh-ball i { width: 42px; height: 42px; font-size: 15px; } .lh-ball b { font-size: 10.5px; }
  .lh-balls { gap: 8px; } .lh-plus { margin: 0 0 30px; }
  .lh-mini { grid-template-columns: 1fr; }
  .lh-big { grid-template-columns: 110px minmax(0, 1fr); } .lh-big .pic { height: 80px; }
  .lh-tk { grid-template-columns: 26px 46px minmax(0, 1fr); } .lh-tk .hit { grid-column: 2 / -1; text-align: left; }
  .lh-c { width: 22px; height: 22px; font-size: 10.5px; } .lh-tk .nums { gap: 3px; } .lh-tk .nums .sep { width: 5px; } .lh-tk { gap: 10px; grid-template-columns: 20px 40px minmax(0, 1fr); }
  .lh-fin { grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 5px; } .lh-fc { padding: 12px 4px; } .lh-fc b { font-size: 13px; } .lh-fc small { font-size: 10px; }
  .lh-four { grid-template-columns: 1fr; }
  .lh-modal { padding: 10px; align-items: flex-end; }
  .lh-card .info { padding: 20px 18px; }
  .lh-feat li { padding: 9px 10px; font-size: 12.5px; }
  .lh .dl-it .lh-th { width: 30px; height: 22px; } .lh .dl-it span small { font-size: 10px; }   /* phone: smaller pictures so the names fit */
}'''

JS = r'''
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var H = __HOMES__, P = __PAIRS__, S = __STOCKS__, WEEK = __WEEK__, TOP7 = __TOP7__, TOPJ = __TOPJ__, NEXT7 = __NEXT7__, NEXTJ = __NEXTJ__, FINAL = __FINAL__, WINNER = '__WINNER__';
  var TICKET = __TICKET__, DOSH = __DOSH__, PRIZE = __PRIZE__, COSTS = __COSTS__;
  var money = function (v) { return '$' + Math.round(v).toLocaleString('en-AU'); };
  var mill = function (v) { return '$' + (v / 1e6).toFixed(2) + 'M'; };
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var byId = {}; H.forEach(function (h) { byId[h.id] = h; });
  var tag = function (h) { return '<span class="lh-tag ' + h.g.toLowerCase() + '">' + (h.g === 'F' ? 'Forex' : 'Jackpot') + ' ' + (h.n < 10 ? '0' : '') + h.n + '</span>'; };

  /* each home drawn to match its details: roof style, garage doors for 1-2 cars, solar panels for its kW */
  function house(h, uid) {
    var W = 96 + (h.beds - 3) * 14, G = h.car === 2 ? 56 : 32, x0 = (240 - W - G) / 2, top = 80, id = 'lh' + uid + h.id;
    var roof = h.style === 0 ? (x0 - 6) + ',' + top + ' ' + (x0 + W / 2) + ',44 ' + (x0 + W + 6) + ',' + top
      : h.style === 1 ? (x0 - 6) + ',' + top + ' ' + (x0 + 20) + ',50 ' + (x0 + W - 20) + ',50 ' + (x0 + W + 6) + ',' + top
      : (x0 - 6) + ',' + top + ' ' + (x0 - 6) + ',60 ' + (x0 + W + 6) + ',46 ' + (x0 + W + 6) + ',' + top;
    var n = Math.round(h.kw / .44), cols = Math.max(4, Math.floor((W - 30) / 9.5)), rows = Math.min(3, Math.ceil(n / cols)), panels = '', k = 0;
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols && k < n; c++, k++) panels += '<rect x="' + (x0 + 15 + c * 9.5) + '" y="' + (top - 9 - (rows - r) * 6.5) + '" width="8.5" height="5.5" fill="#1f3550" stroke="#7aa0cc" stroke-width=".4"/>';
    var wins = '', nw = Math.min(3, h.beds - 1);
    for (var i = 0; i < nw; i++) wins += '<rect x="' + (x0 + 12 + i * ((W - 50) / Math.max(1, nw - 1 || 1))) + '" y="' + (top + 12) + '" width="16" height="14" rx="1.5" fill="#bfe0f7" stroke="#fff" stroke-width="1.2"/>';
    var door = '<rect x="' + (x0 + W - 30) + '" y="' + (top + 20) + '" width="14" height="28" fill="' + h.roof + '"/>';
    var gx = x0 + W, gar = '<rect x="' + gx + '" y="' + (top + 12) + '" width="' + G + '" height="36" fill="' + h.wall + '" stroke="rgba(0,0,0,.12)"/><rect x="' + (gx - 2) + '" y="' + (top + 9) + '" width="' + (G + 4) + '" height="4" fill="' + h.roof + '"/>';
    for (var d = 0; d < h.car; d++) gar += '<rect x="' + (gx + 4 + d * 26) + '" y="' + (top + 20) + '" width="' + (h.car === 2 ? 22 : 24) + '" height="28" fill="#9aa1a8"/><path d="M' + (gx + 4 + d * 26) + ' ' + (top + 27) + 'h' + (h.car === 2 ? 22 : 24) + 'M' + (gx + 4 + d * 26) + ' ' + (top + 34) + 'h' + (h.car === 2 ? 22 : 24) + 'M' + (gx + 4 + d * 26) + ' ' + (top + 41) + 'h' + (h.car === 2 ? 22 : 24) + '" stroke="#80878f" stroke-width="1"/>';
    var tx = h.tree % 2 ? 18 : 222, tree = h.tree === 3 ? '' : '<rect x="' + (tx - 2) + '" y="104" width="4" height="26" fill="#6b5039"/><circle cx="' + tx + '" cy="98" r="15" fill="#3f7d4a"/><circle cx="' + (tx + 8) + '" cy="106" r="10" fill="#4f9159"/>';
    return '<svg viewBox="0 0 240 160" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="' + id + 's" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fc3ea"/><stop offset="1" stop-color="#e6f2fb"/></linearGradient>' +
      '<clipPath id="' + id + 'c"><polygon points="' + roof + '"/></clipPath></defs>' +
      '<rect width="240" height="160" fill="url(#' + id + 's)"/><circle cx="196" cy="30" r="12" fill="#fff3c4" opacity=".9"/>' +
      '<rect y="126" width="240" height="34" fill="#6f9a5a"/><path d="M' + (gx + 2) + ' 128 L' + (gx + G - 2) + ' 128 L' + (gx + G + 18) + ' 160 L' + (gx - 10) + ' 160Z" fill="#b9b5ad"/>' +
      tree + '<rect x="' + x0 + '" y="' + top + '" width="' + W + '" height="48" fill="' + h.wall + '"/>' + wins + door + gar +
      '<polygon points="' + roof + '" fill="' + h.roof + '"/><g clip-path="url(#' + id + 'c)">' + panels + '</g></svg>';
  }

  /* --- the 56 homes, 7 per zone --- */
  var zones = []; H.forEach(function (h) { if (zones.indexOf(h.zone) < 0) zones.push(h.zone); });
  var zoneHTML = function (z) { var hs = H.filter(function (h) { return h.zone === z; });
    return '<div class="lh-zone ' + hs[0].g.toLowerCase() + '"><h3>' + z + ' <em>' + hs[0].zname + '</em></h3><div class="lh-row">' +
      hs.map(function (h) { return '<div class="lh-sq ' + h.g.toLowerCase() + ' ' + h.status + '" role="button" tabindex="0" data-id="' + h.id + '" title="' + (h.g === 'F' ? h.link : h.link.split(' · ')[0]) + ' · ' + h.suburb + (h.g === 'J' ? ' · ' + h.pct + '% paid for' : ' · forex home') + '"><div class="pic">' + house(h, 'g') + '</div><b>' + pad(h.n) + '</b>' + (h.g === 'J' ? '<u style="width:' + h.pct + '%"></u>' : '') + '</div>'; }).join('') + '</div></div>'; };
  var isF = function (z) { return H.filter(function (h) { return h.zone === z; })[0].g === 'F'; };
  $('lhGrid').innerHTML = '<div class="lh-gf">' + zones.filter(isF).map(zoneHTML).join('') + '</div><div class="lh-gj">' + zones.filter(function (z) { return !isF(z); }).map(zoneHTML).join('') + '</div>';

  /* --- tickets: DoshLot's ticket, 7 forex homes + 1 jackpot home --- */
  var NP = 7, NS = 1, MAXT = 10, KEY = 'doshpot-tickets'
  var BOLT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>';
  var BIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13M10 11v5M14 11v5"/></svg>';
  var F = function (n) { return byId['F' + pad(n)]; }, Jh = function (n) { return byId['J' + pad(n)]; };
  var taken = function () { return false; };   /* every number can be picked, every week */
  /* this week: entries close Monday 12:00 pm Sydney time, results on Saturday */
  var SYD = 11 * 3600e3, now = new Date(), syd = new Date(now.getTime() + SYD);
  var mon = new Date(Date.UTC(syd.getUTCFullYear(), syd.getUTCMonth(), syd.getUTCDate() + ((8 - syd.getUTCDay()) % 7 || 7), 12) - SYD);
  var dd = function (t, o) { return new Date(t.getTime() + SYD + o * 864e5); };
  var fmt = function (t, o) { return dd(t, o).toLocaleDateString('en-AU', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' }).replace(/,/g, ''); };
  var dm = function (t, o) { return dd(t, o).toLocaleDateString('en-AU', { day: 'numeric', month: 'short', timeZone: 'UTC' }); };
  var wk = (function () { var t = dd(mon, 0), x = new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), t.getUTCDate())); x.setUTCDate(x.getUTCDate() + 4 - (x.getUTCDay() || 7));
    return Math.ceil(((x - Date.UTC(x.getUTCFullYear(), 0, 1)) / 864e5 + 1) / 7); })();
  $('dlWk').textContent = wk; $('dlDates').textContent = dd(mon, 0).getUTCDate() + '–' + dm(mon, 4);
  $('dlClose').textContent = fmt(mon, 0) + ', 12:00 pm';
  /* capital raised: what members' picks have paid toward the homes still for sale (sample) */
  var THIS = H.filter(function (h) { return h.this; })[0];   /* the home being sold this week */
  /* this week's home isn't known until Saturday's results, so show a projected range only (sample) */
  $('lhCap').textContent = money(THIS.target * THIS.pct / 100); $('lhCapOf').textContent = 'Projected $900K – $1.3M';
  function tick() { var sec = Math.max(0, mon - Date.now()) / 1000, d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60);
    $('dlCount').textContent = sec ? 'in ' + (d ? d + 'd ' : '') + h + 'h ' + m + 'm' : 'Closed'; }
  tick(); setInterval(tick, 30000);

  var T = [], N = 1, cur = 0, advTimer, view = 0;
  try { var sv = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (sv && sv.T) { T = sv.T; N = sv.N; } } catch (e) {}
  var blank = function () { return { p: [], s: [] }; };
  function size() { N = Math.min(MAXT, Math.max(1, N)); while (T.length < N) T.push(blank()); T.length = N; if (cur >= N) cur = N - 1; }
  size(); $('dlGames').value = N;
  var save = function () { try { sessionStorage.setItem(KEY, JSON.stringify({ N: N, T: T })); } catch (e) {} };
  var done = function (t) { return t.p.length === NP && t.s.length === NS; };
  var firstOpen = function () { for (var i = 0; i < T.length; i++) if (!done(T[i])) return i; return -1; };
  function ticketHTML(t, k) {
    var g = function (n, kind) { var o = ''; for (var i = 1; i <= n; i++) { var h = kind === 'p' ? F(i) : Jh(i), tip = (kind === 'p' ? h.link : h.link.split(' · ')[0]) + ' · ' + h.suburb;
      o += '<button type="button" class="dl-n" data-n="' + kind + i + '" data-tip="' + tip + '" aria-label="' + i + ', ' + tip + '">' + i + '</button>'; } return o; };
    return '<div class="dl-t" data-t="' + k + '"><div class="dl-th"><span class="dl-cnt" data-c="p"></span><span class="dl-cnt" data-c="s"></span></div>' +
      '<div class="dl-in"><div><p class="dl-lab">Forex homes · pick 7</p><div class="dl-grid">' + g(35, 'p') + '</div></div>' +
      '<div><p class="dl-lab">Jackpot homes · pick 1</p><div class="dl-grid s">' + g(21, 's') + '</div></div></div>' +
      '<div class="dl-tfoot"><button type="button" data-clear>' + BIN + 'Clear</button><button type="button" class="dl-af" data-af>' + BOLT + 'AutoFill</button></div></div>'; }
  var REV = function () { return '<div class="dl-t dl-rev" data-rev><div class="dl-th"><span class="dl-cnt" id="dlRevCnt"></span></div>' +
    '<div class="dl-rin"><div class="dl-rows" id="dlRows"></div><button type="button" class="dl-go" id="dlGo" disabled>Check out</button><p class="pg-note" id="dlGoNote"></p></div>' +
    '<div class="dl-tfoot one"><button type="button" class="dl-af" id="dlAfAll">' + BOLT + 'AutoFill remaining tickets</button></div></div>'; };
  function build() { $('dlTrack').innerHTML = T.map(ticketHTML).join('') + REV(); T.forEach(function (_, k) { paint(k); }); }
  function paint(k) { var t = T[k], el = $('dlTrack').children[k]; if (!el) return;
    Array.prototype.forEach.call(el.querySelectorAll('.dl-n'), function (b) { var kind = b.getAttribute('data-n')[0], v = +b.getAttribute('data-n').slice(1), arr = kind === 'p' ? t.p : t.s, on = arr.indexOf(v) >= 0;
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.disabled = taken(kind, v) || (kind === 'p' && !on && arr.length >= NP); });   /* the jackpot home can be swapped with one tap */
    var cp = el.querySelector('[data-c="p"]'), cs = el.querySelector('[data-c="s"]');
    cp.textContent = 'Forex ' + t.p.length + '/' + NP; cp.classList.toggle('full', t.p.length === NP);
    cs.textContent = 'Jackpot ' + t.s.length + '/' + NS; cs.classList.toggle('full', t.s.length === NS);
    el.classList.toggle('full', done(t)); }
  var balls = function (t, n) { return t.p.slice().sort(function (a, b) { return a - b; }).map(function (v) { return '<i title="' + F(v).link + ' · ' + F(v).suburb + '">' + v + '</i>'; }).join('') +
    new Array(NP - t.p.length + 1).join('<i class="e"></i>') + (t.s.length ? '<i class="s gap" title="' + Jh(t.s[0]).link + '">' + t.s[0] + '</i>' : '<i class="e gap"></i>'); };
  function rows() {
    $('dlRows').innerHTML = T.map(function (t, k) { return '<button type="button" class="dl-row' + (k === cur ? ' cur' : '') + '" data-row="' + k + '" aria-label="Ticket ' + (k + 1) + '"><em>' + (k + 1) + '.</em>' + balls(t) + (done(t) ? '<span class="ok">✓</span>' : '') + '</button>'; }).join('');
    var all = T.every(done), ready = T.filter(done).length;
    $('dlGo').disabled = !all; $('dlGo').classList.remove('sent'); $('dlGo').textContent = 'Check out';
    $('dlGoNote').textContent = all ? N + (N > 1 ? ' games' : ' game') + ' · $' + (N * TICKET).toFixed(2) + '. Your tickets are emailed to you after checkout.' : 'Fill all your tickets to check out.';
    $('dlAfAll').disabled = all; $('dlRevCnt').textContent = ready + ' of ' + N + ' tickets filled'; $('dlRevCnt').classList.toggle('full', all); }
  function lists() { var t = T[cur];   /* the homes on this ticket light up in the grid */
    Array.prototype.forEach.call(document.querySelectorAll('#lhGrid .lh-sq'), function (q) { var id = q.getAttribute('data-id'), n = +id.slice(1);
      q.classList.toggle('pk', id[0] === 'F' ? t.p.indexOf(n) >= 0 : t.s.indexOf(n) >= 0); }); }
  function go(k) { view = Math.max(0, Math.min(N, k)); if (view < N) cur = view; $('dlTrack').style.transform = 'translateX(' + (-view * 100) + '%)';
    $('dlTTitle').textContent = view === N ? (N > 1 ? 'Your ' + N + ' tickets' : 'Your ticket') : 'Ticket ' + (view + 1) + ' of ' + N;
    document.querySelector('[data-go="-1"]').disabled = view === 0; document.querySelector('[data-go="1"]').disabled = view === N; rows(); lists(); }
  function changed(k) { paint(k); rows(); lists(); save(); clearTimeout(advTimer);
    if (done(T[k])) { var nx = firstOpen(); advTimer = setTimeout(function () { go(nx > -1 ? nx : N); }, 700); } }
  function pick(kind, v) { if (taken(kind, v)) return toast('That home has already been won.');
    if (view === N) go(firstOpen() > -1 ? firstOpen() : N - 1); var t = T[cur], arr = kind === 'p' ? t.p : t.s, max = kind === 'p' ? NP : NS, i = arr.indexOf(v);
    if (i > -1) arr.splice(i, 1); else if (arr.length < max) arr.push(v); else if (kind === 's') { arr[0] = v; } else return toast('7 forex homes picked. Tap one to swap it out.');
    changed(cur); }
  function rnd(arr, n, max, kind) { while (arr.length < n) { var v = 1 + Math.floor(Math.random() * max); if (arr.indexOf(v) < 0 && !taken(kind, v)) arr.push(v); } }
  function autofill(k) { rnd(T[k].p, NP, 35, 'p'); rnd(T[k].s, NS, 21, 's'); }
  $('dlTrack').addEventListener('click', function (e) {
    var n = e.target.closest('[data-n]'); if (n) return pick(n.getAttribute('data-n')[0], +n.getAttribute('data-n').slice(1));
    if (e.target.closest('[data-clear]')) { T[cur] = blank(); changed(cur); return; }
    if (e.target.closest('[data-af]') && !e.target.closest('#dlAfAll')) { autofill(cur); changed(cur); return; }
    if (e.target.closest('#dlAfAll')) { T.forEach(function (t, k) { if (!done(t)) { autofill(k); paint(k); } }); rows(); lists(); save(); return; }
    var rw = e.target.closest('[data-row]'); if (rw) { clearTimeout(advTimer); go(+rw.getAttribute('data-row')); return; }
    if (e.target.closest('#dlGo')) enter(); });
  Array.prototype.forEach.call(document.querySelectorAll('[data-go]'), function (b) { b.addEventListener('click', function () { clearTimeout(advTimer); go(view + +b.getAttribute('data-go')); }); });
  $('dlGames').addEventListener('change', function (e) { N = +e.target.value; size(); build(); go(firstOpen() > -1 ? firstOpen() : 0); save(); });
  var x0 = null, y0 = null;
  $('dlCar').addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  $('dlCar').addEventListener('touchend', function (e) { if (x0 == null) return; var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { clearTimeout(advTimer); go(view + (dx < 0 ? 1 : -1)); } }, { passive: true });

  /* Check out: the tickets are kept for the checkout page; after paying, the member gets an email with them */
  function enter() { save(); location.href = 'checkout.html?lot=homes&games=' + N; }
  var tt; function toast(m) { var el = $('dlToast'); if (!el) { el = document.createElement('div'); el.id = 'dlToast'; el.className = 'dl-toast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
    el.textContent = m; el.classList.add('on'); clearTimeout(tt); tt = setTimeout(function () { el.classList.remove('on'); }, 2600); }
  var WIN7 = TOP7.slice().sort(function (a, b) { return a - b; }), WINJ = TOPJ;
  $('lhWinQs').innerHTML = WIN7.map(function (n) { return '<span class="lh-q" title="' + P[n - 1][0] + '">' + n + '</span>'; }).join('') + '<span class="lh-q j gap" title="' + S[WINJ - 1][0] + '">' + WINJ + '</span>';
  $('lhSat').textContent = fmt(mon, 5); $('lhCmpWhen').textContent = 'Results ' + fmt(mon, -2);   /* last week's results: the Saturday just gone */
  $('lhLastWk').textContent = 'week ' + (wk - 1) + ' (last week)';
  /* a fixed example of last week's results: 5 example tickets against last week's winning numbers (it doesn't change with your picks) */
  var EXAMPLES = [{ p: [3, 9, 14, 19, 22, 26, 31], s: [3] }, { p: [2, 9, 14, 17, 26, 30, 33], s: [5] }, { p: [3, 8, 19, 23, 24, 29, 35], s: [3] },
    { p: [1, 9, 12, 16, 23, 28, 34], s: [11] }, { p: [4, 6, 10, 15, 20, 27, 32], s: [7] }];
  function compare() {
    $('lhCmpRows').innerHTML = EXAMPLES.map(function (t, k) { var hits = t.p.filter(function (n) { return WIN7.indexOf(n) >= 0; }).length, jh = t.s[0] === WINJ;
      var q = t.p.map(function (n) { return '<span class="lh-q ' + (WIN7.indexOf(n) >= 0 ? 'hit' : 'miss') + '">' + n + '</span>'; }).join('') + '<span class="lh-q j gap ' + (jh ? 'hit' : 'miss') + '">' + t.s[0] + '</span>';
      return '<div class="lh-crow"><em>Ticket ' + (k + 1) + '</em><div class="lh-qs">' + q + '</div><b>' + hits + ' of 7 pairs' + (jh ? ' + stock' : '') + '</b></div>'; }).join(''); }
  /* a slow glide down to the comparison (same feel as DoshProperty) */
  function glide(el) { var nav = document.querySelector('header'), off = (nav ? nav.getBoundingClientRect().height : 0) + 16, y0 = window.pageYOffset, y1 = el.getBoundingClientRect().top + y0 - off, t0 = null;
    var step = function (ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / 1400), e = p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; window.scrollTo(0, y0 + (y1 - y0) * e); if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step); }
  /* no automatic scroll when the tickets are full: the member stays on the review slide to check out */
  build(); go(firstOpen() > -1 ? firstOpen() : 0); compare();

  /* --- the pop-out card --- */
  var ICON = { bed: '<svg viewBox="0 0 24 24"><path d="M3 18v-7h18v7M3 14h18M6 11V8h5v3M3 18v2M21 18v2"/></svg>', bath: '<svg viewBox="0 0 24 24"><path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4v-3zM6 12V6a2 2 0 0 1 4 0M7 19l-1 2M17 19l1 2"/></svg>',
    car: '<svg viewBox="0 0 24 24"><path d="M5 16V12l2-5h10l2 5v4M3 16h18v3H3zM7 19v2M17 19v2M5 12h14"/></svg>', sun: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    land: '<svg viewBox="0 0 24 24"><path d="M3 7h18v12H3zM3 11h4M17 11h4M10 7v3M14 7v3"/></svg>', pin: '<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.1-7-11a7 7 0 0 1 14 0c0 4.9-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>' };
  var lastFocus = null;
  function openCard(id) {
    var h = byId[id]; lastFocus = document.activeElement;
    var st = h.g === 'F' ? '<div class="lh-st wait"><b>Forex home: not for sale yet.</b> Forex numbers are your market prediction. When a jackpot home is sold, a forex home from the same zone takes its place in the 21.</div>'
      : '<div class="lh-st"><b>' + h.pct + '% paid for</b> · target ' + money(h.target) + '<div class="trk"><i style="width:' + h.pct + '%"></i></div>Not paid for by its deadline? Every ticket is refunded.</div>';
    $('lhCard').innerHTML = '<button type="button" class="lh-x" aria-label="Close">✕</button><div class="side"><div class="pic">' + house(h, 'c') + '</div>' +
      '<div class="cap"><span class="lh-ball' + (h.g === 'J' ? ' j' : '') + '"><i>' + (h.n < 10 ? '0' : '') + h.n + '</i></span><div><b>' + (h.g === 'F' ? 'Forex home ' : 'Jackpot home ') + h.n + ' = ' + h.link + '</b><small>A drawing of the home. Real photos come from the build.</small></div></div></div><div class="info">' + tag(h) +
      '<h3 id="lhCardT">' + h.suburb + '</h3><p class="addr">' + h.address + '<br>' + h.zone + ' · ' + h.zname + '</p>' +
      '<p class="price">' + money(h.price) + '</p><ul class="lh-feat"><li>' + ICON.bed + h.beds + ' bedrooms</li><li>' + ICON.bath + h.baths + ' bathrooms</li><li>' + ICON.car + h.car + ' car' + (h.car > 1 ? 's' : '') + '</li><li>' + ICON.sun + h.kw.toFixed(1) + ' kW solar</li><li>' + ICON.land + h.land + ' m² land</li><li>' + ICON.pin + h.zone + '</li></ul>' +
      st + ('<button type="button" class="lh-buy" data-add="' + (h.g === 'F' ? 'p' : 's') + h.n + '">Add to my ticket</button>') + '</div>';
    $('lhModal').classList.add('open'); $('lhModal').setAttribute('aria-hidden', 'false');
    var x = $('lhCard').querySelector('.lh-x'); x.addEventListener('click', closeCard);
    var add = $('lhCard').querySelector('[data-add]'); if (add) add.addEventListener('click', function () { var k = add.getAttribute('data-add'); closeCard(); pick(k[0], +k.slice(1)); }); setTimeout(function () { x.focus(); }, 50);
  }
  function closeCard() { $('lhModal').classList.remove('open'); $('lhModal').setAttribute('aria-hidden', 'true'); if (lastFocus) lastFocus.focus(); }
  $('lhModal').addEventListener('click', function (e) { if (e.target === $('lhModal')) closeCard(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && $('lhModal').classList.contains('open')) closeCard(); });
  var opener = function (e) { var t = e.target.closest('[data-id]'); if (t) openCard(t.getAttribute('data-id')); };
  document.querySelector('.lh').addEventListener('click', function (e) { if (!e.target.closest('#lhModal')) opener(e); });
  document.querySelector('.lh').addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.getAttribute('data-id')) { e.preventDefault(); opener(e); } });

  /* --- the round, step by step --- */
  var sale = H.filter(function (h) { return h.status === 'sale'; }).sort(function (a, b) { return (a.g === 'J') - (b.g === 'J') || a.n - b.n; });
  var J = byId['J' + (TOPJ < 10 ? '0' : '') + TOPJ];
  var ball = function (num, top, sub, j, k) { return '<div class="lh-ball' + (j ? ' j' : '') + '" style="animation-delay:' + (k * .12) + 's"><i>' + pad(num) + '</i><b>' + top + '</b><small>' + sub + '</small></div>'; };
  var pc = function (v) { return (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(2) + '%'; };
  /* step 4 ticket rows: squares in blue (forex) and green (jackpot), the same as the ticket */
  var sq = function (n, hit, j) { return '<span class="lh-q' + (j ? ' j' : '') + (hit ? (j ? ' jw' : ' hit') : ' miss') + '">' + pad(n) + '</span>'; };
  var circle = function (n, hit, j) { return '<span class="lh-c' + (j ? ' j' : '') + (hit ? '' : ' dim') + '">' + pad(n) + '</span>'; };
  /* gold cup, with stars that burst out of it */
  var STAR = '<svg viewBox="0 0 24 24"><path d="M12 1.5l2.6 6.9 7.4.4-5.8 4.6 2 7.1L12 16.4 5.8 20.5l2-7.1L2 8.8l7.4-.4z" fill="#ffd76a"/></svg>';
  var CUP = '<svg class="cup" viewBox="0 0 120 120" aria-hidden="true"><defs>' +
    '<linearGradient id="lhG1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a12"/><stop offset=".28" stop-color="#e9b43a"/><stop offset=".5" stop-color="#fff1bd"/><stop offset=".72" stop-color="#e0a92e"/><stop offset="1" stop-color="#7d5110"/></linearGradient>' +
    '<linearGradient id="lhG2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a3"/><stop offset="1" stop-color="#c8901f"/></linearGradient>' +
    '<linearGradient id="lhG3" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5e3d0b"/><stop offset=".5" stop-color="#a87821"/><stop offset="1" stop-color="#5a3a0a"/></linearGradient></defs>' +
    /* handles */
    '<path d="M33 30C15 30 13 55 37 57" fill="none" stroke="url(#lhG2)" stroke-width="5" stroke-linecap="round"/><path d="M87 30C105 30 107 55 83 57" fill="none" stroke="url(#lhG2)" stroke-width="5" stroke-linecap="round"/>' +
    /* bowl, rim and opening */
    '<path d="M30 22C30 52 42 67 60 69C78 67 90 52 90 22Z" fill="url(#lhG1)"/><ellipse cx="60" cy="22" rx="30" ry="6" fill="url(#lhG2)"/><ellipse cx="60" cy="22.5" rx="25.5" ry="3.8" fill="#9b6a17"/>' +
    '<path d="M41 29C41 47 47 58 53 62" fill="none" stroke="#fff8dc" stroke-width="3" stroke-linecap="round" opacity=".55"/>' +
    '<path d="M60 33l3.2 6.6 7.2.9-5.3 5 1.4 7.1L60 49.1l-6.5 3.5 1.4-7.1-5.3-5 7.2-.9z" fill="#b07c1c" opacity=".85"/>' +
    /* stem, knot and base */
    '<rect x="56" y="68" width="8" height="15" fill="url(#lhG1)"/><ellipse cx="60" cy="74" rx="8" ry="3" fill="url(#lhG2)"/>' +
    '<path d="M45 83h30l4 9H41z" fill="url(#lhG1)"/><rect x="34" y="92" width="52" height="11" rx="2" fill="url(#lhG3)"/><rect x="47" y="95.5" width="26" height="4" rx="1" fill="#e9c36a" opacity=".9"/></svg>' +
    [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { return '<span class="st s' + i + '">' + STAR + '</span>'; }).join('');
  var CUPI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h10v4a5 5 0 0 1-10 0zM7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3M12 13v4M8.5 20h7M10 17h4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var EXT = H.filter(function (h) { return h.ex; }).sort(function (a, b) { return (a.g === 'J') - (b.g === 'J') || a.n - b.n; });
  var STEPS = [
    function () { return '<div class="lh-pane"><h3>1 · Pick your homes</h3><p>Every number is a home. A ticket is <b>7 forex homes</b> (1–35) and <b>1 jackpot home</b> (1–21), picked on the ticket above. Here’s an example ticket:</p>' +
      '<div class="lh-balls">' + EXT.filter(function (h) { return h.g === 'F'; }).map(function (h, k) { return ball(h.n, h.link, h.suburb, false, k); }).join('') + '<span class="lh-plus">+</span>' + ball(J.n, J.link.split(' · ')[0], J.suburb, true, 8) + '</div>' +
      '<div class="lh-pts"><h4>Point system for top 5</h4><div class="lh-pgrid">' +
        '<div><span class="lh-q">1</span><p>Each forex home number 1–35 = <b>1 point</b>.</p></div>' +
        '<div><span class="lh-q j">5</span><p>Each jackpot home number 1–21 = <b>5 points</b>.</p></div>' +
        '<div><span class="lh-cupi">' + CUPI + '</span><p>Once the $ amount is reached, a ticket can win the home outright: <b>7&nbsp;+&nbsp;1</b> first, then <b>6&nbsp;+&nbsp;1</b>, then <b>7&nbsp;forex</b>. If none of these come up, the top 5 go to the final draw.</p></div>' +
        '<div><span class="lh-cupi lh-pct">%</span><p>A tie on points? The tickets whose matched pairs <b>moved the most that week</b> (total %) enter the final 5.</p></div>' +
      '</div></div></div>'; },
    function () { return '<div class="lh-pane"><h3>2 · Only the 21 jackpot homes are for sale</h3><p>Your <b>7 forex homes are your market prediction</b>. The 21 jackpot homes are the ones for sale, and the list is updated every week: when one is sold, a forex home from the same zone takes its place.</p>' +
      '<div class="lh-mini">' + EXT.map(function (h, k) { return '<div class="lh-mc" data-id="' + h.id + '" role="button" tabindex="0" style="animation-delay:' + (k * .08) + 's"><div class="pic">' + house(h, 'm') + '</div><div><b>' + tag(h) + h.suburb + '</b><small>' + (h.g === 'F' ? h.link : h.link.split(' · ')[0]) + ' · ' + mill(h.price) + '</small>' + (h.g === 'J' ? '<div class="bar"><i style="width:' + h.pct + '%"></i><em>' + h.pct + '%</em></div>' : '<small>Prediction</small>') + '</div></div>'; }).join('') + '</div></div>'; },
    function () { var h = J, dosh = h.price * DOSH, costs = h.target - h.price - dosh - 4 * PRIZE;
      return '<div class="lh-pane"><h3>3 · Tickets sell until the home is paid for</h3><p>Every home has a target: its price, plus 2% for Dosh, the four runner-up prizes and costs. The money sits in a trust account. When the picks reach it, the home is paid for. <b>Not paid for by its deadline? Every ticket is refunded.</b></p>' +
      '<div class="lh-two"><div><div class="lh-big" data-id="' + h.id + '" role="button" tabindex="0"><div class="pic">' + house(h, 'b') + '</div><div>' + tag(h) + '<h4>' + h.suburb + '</h4><p>' + h.beds + ' bed · ' + h.baths + ' bath · ' + h.car + ' car · ' + h.kw.toFixed(1) + ' kW solar</p></div></div>' +
      '<div class="lh-prog"><div class="top"><span id="lhRaised">$0 of ' + money(h.target) + '</span><b id="lhPct">0%</b></div><div class="trk"><i id="lhBar"></i></div><p>' + Math.round(h.target / TICKET).toLocaleString('en-AU') + ' tickets at ' + money(TICKET) + ' · deadline 12 weeks</p></div></div>' +
      '<table class="lh-sum"><tr><td>Home price</td><td>' + money(h.price) + '</td></tr><tr><td>Dosh 2%</td><td>' + money(dosh) + '</td></tr><tr><td>4 runner-up prizes</td><td>' + money(4 * PRIZE) + '</td></tr>' +
      '<tr><td>Costs <small>transfer, audited draw, payment fees (rough)</small></td><td>' + money(costs) + '</td></tr><tr><td>Charity share <small>to be set</small></td><td>—</td></tr><tr class="t"><td>Target</td><td>' + money(h.target) + '</td></tr></table></div></div>'; },
    function () { return '<div class="lh-pane"><h3>4 · Saturday: the market decides</h3><p class="wide">No ball machine: the results are the week’s <b>top 7 forex pairs</b> and <b>top stock</b>. Each ticket scores <b>1 point</b> per forex home in the top 7 and <b>5 points</b> for the jackpot home. A 7&nbsp;+&nbsp;1, 6&nbsp;+&nbsp;1 or 7&nbsp;forex wins outright; if none, as this week, the top 5 go to the final. Tied? The biggest total % move of the matched pairs goes through.</p>' +
      '<div class="lh-balls">' + NEXT7.map(function (n, k) { return ball(n, P[n - 1][0], pc(P[n - 1][1]), false, k); }).join('') + '<span class="lh-plus">+</span>' + ball(NEXTJ, S[NEXTJ - 1][0], pc(S[NEXTJ - 1][2]), true, 8) + '</div><div class="lh-tix">' +
      FINAL.map(function (t, k) { var hits = t[1].filter(function (n) { return NEXT7.indexOf(n) >= 0; }).length, jh = t[2] === NEXTJ;
        return '<div class="lh-tk" style="animation-delay:' + (k * .12) + 's"><span class="rk">' + (k + 1) + '</span><span class="who">' + t[0] + '</span><span class="nums">' + t[1].slice().sort(function (a, b) { return a - b; }).map(function (n) { return sq(n, NEXT7.indexOf(n) >= 0); }).join('') + '<span class="sep"></span>' + sq(t[2], jh, true) + '</span><span class="hit">' + hits + (jh ? ' + 1' : '') + ' · <b>' + (hits + (jh ? 5 : 0)) + ' points</b></span></div>'; }).join('') + '</div></div>'; },
    function () { return '<div class="lh-pane"><h3>5 · The final draw</h3><p>No ticket won outright this week, so the 5 finalists go into one last draw. One wins the home; the other four win ' + money(PRIZE) + ' each.</p>' +
      '<div class="lh-fin" id="lhFin">' + FINAL.map(function (t) { return '<div class="lh-fc" data-m="' + t[0] + '"><b>' + t[0] + '</b><small>Finalist</small></div>'; }).join('') + '</div>' +
      '<div class="lh-champ" id="lhWin"><div class="lh-cup">' + CUP + '</div><b>' + WINNER + '</b><small>Wins the home</small></div>' +
      '<p class="lh-note" id="lhNote">' + WINNER + ' wins Jackpot ' + pad(J.n) + ' · ' + J.address + ' (' + money(J.price) + ').</p></div>'; }
  ];
  var step = 0, timers = [];
  function clear() { timers.forEach(clearTimeout); timers = []; }
  function after(ms, f) { timers.push(setTimeout(f, ms)); }
  function show(k) {
    clear(); step = k;
    Array.prototype.forEach.call(document.querySelectorAll('#lhSteps button'), function (b, i) { b.classList.toggle('on', i === k); b.classList.toggle('done', i < k); });
    $('lhStage').innerHTML = STEPS[k]();
    if (k === 1) Array.prototype.forEach.call(document.querySelectorAll(EXT.map(function (h) { return '.lh-sq[data-id="' + h.id + '"]'; }).join(',')), function (s) { s.classList.remove('pulse'); s.getBoundingClientRect(); s.classList.add('pulse'); });
    if (k === 2) { var t0 = null, tgt = J.target, run = function (ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / 2600), e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
        if (!$('lhRaised')) return; $('lhRaised').textContent = money(tgt * e) + ' of ' + money(tgt); $('lhPct').textContent = Math.round(e * 100) + '%'; if (p < 1) requestAnimationFrame(run); else $('lhPct').textContent = '100% · paid for'; };
      after(300, function () { $('lhBar').style.width = '100%'; requestAnimationFrame(run); }); }
    if (k === 4) { var cards = document.querySelectorAll('#lhFin .lh-fc'), win = FINAL.map(function (t) { return t[0]; }).indexOf(WINNER), order = [0, 1, 2, 3, 4, 0, 1, 2, 3, 4].concat([0, 1, 2, 3, 4].slice(0, win + 1)), i = 0, delay = 160;
      var spin = function () { Array.prototype.forEach.call(cards, function (c, j) { c.classList.toggle('hl', j === order[i]); });
        if (i < order.length - 1) { i++; delay += 45; after(delay, spin); }
        else after(500, function () { Array.prototype.forEach.call(cards, function (c, j) { c.classList.remove('hl'); c.classList.add(j === win ? 'win' : 'lose'); c.querySelector('small').innerHTML = j === win ? 'Winner' : '<span class="lh-pop" aria-hidden="true">🎉</span>' + money(PRIZE) + ' prize win!'; }); $('lhWin').classList.add('show'); $('lhNote').classList.add('show'); }); };
      after(600, spin); }
  }
  Array.prototype.forEach.call(document.querySelectorAll('#lhSteps button'), function (b, i) { b.addEventListener('click', function () { playing = false; $('lhPlay').textContent = 'Play the round ›'; show(i); }); });
  var playing = false;
  $('lhPlay').addEventListener('click', function () {
    if (playing) { playing = false; clear(); this.textContent = 'Play the round ›'; return; }
    playing = true; this.textContent = 'Pause'; var k = 0, go = function () { if (!playing) return; show(k); var wait = [5200, 5200, 5600, 5600, 6500][k]; k++;
      if (k < 5) timers.push(setTimeout(go, wait)); else timers.push(setTimeout(function () { playing = false; $('lhPlay').textContent = 'Play again ›'; }, wait)); };
    go();
  });
  show(0);
})();
'''

def build(dest=None):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>DoshPot (concept) — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="DoshPot concept: 56 new solar homes across Sydney. The market picks the homes; nobody wins until a home is paid for.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    rep = {'__HOMES__': json.dumps(homes()), '__PAIRS__': json.dumps([[p, PCT[i]] for i, p in enumerate(PAIRS)]), '__STOCKS__': json.dumps(STOCKS),
           '__WEEK__': str(WEEK), '__TOP7__': json.dumps(TOP7), '__TOPJ__': str(TOP3[0]), '__NEXT7__': json.dumps(NEXT7), '__NEXTJ__': str(NEXTJ),
           '__FINAL__': json.dumps(FINAL), '__WINNER__': WINNER, '__TICKET__': str(TICKET), '__DOSH__': str(DOSH), '__PRIZE__': str(PRIZE), '__COSTS__': str(COSTS)}
    js = JS
    for k, v in rep.items(): js = js.replace(k, v)
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{BASE_CSS}{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / 'doshpot.html'
    out.write_text(t); print('wrote', out, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else None)
