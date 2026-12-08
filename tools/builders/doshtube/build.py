#!/usr/bin/env python3
"""Build site/doshtube.html from the doshcoin.html template (header, side menu, footer kept; <main> replaced)."""
import base64, json, re, sys, pathlib

SITE = pathlib.Path('/home/claude/dosh-capital/site')
IMG = pathlib.Path('/home/claude/work/doshtube/img')
OUT = SITE / 'doshtube.html'

def data(name):
    p = IMG / name
    mime = 'image/png' if name.endswith('.png') else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()

IMGS = {k: data(f) for k, f in {
    'stars': 't-stars.jpg', 'cosmos': 't-cosmos.jpg', 'dustiTrade': 't-dusti-trade.jpg', 'doshTrade': 't-dosh-trade.jpg',
    'lab': 't-lab.jpg', 'home': 't-home.jpg',
    'dosh': 'p-dosh-fit.jpg', 'dash': 'p-dash.jpg', 'dusti': 'p-dusti.jpg',
    'Equaliser': 'g-Equaliser.png', 'DayandNight': 'g-DayandNight.png', 'Redi2Go': 'g-Redi2Go.png',
    'BlackLight': 'g-BlackLight.png', 'BlueFairy': 'g-BlueFairy.png',
    'sStars': 's-stars.jpg', 'sCosmos': 's-cosmos.jpg', 'sLab': 's-lab.jpg', 'sDusti': 's-dusti.jpg'}.items()}

# ── the videos (sample titles, Claude's wording) ──
# bg: a page still (photo thumbnail) or None (brand gradient); fig: agent picture on the right; hook: big thumbnail text
V = [
  # How DoshCapital works
  dict(id='how', embed='dosh-cosmos.html?hero&bare', cat='how', t='How DoshCapital works in 3 minutes', ch='DoshCapital', dur='3:12', bg='cosmos', hook='How it|works', badge='Start here',
       d='A quick tour of DoshCapital: the pools, the Growth Packs, Dosh your AI First Mate, and how DoshCoin grows with the community.',
       notes=['Three pools of 20 members connect to the master pool D000', 'Six Growth Packs: Dosh Bots, D1 and D0 combos, markets, property and DoshCoin', 'Dosh trades inside the limits you set; you can stop everything with one tap']),
  dict(id='pools', cat='how', embed='dosh-network.html?hero&bare', t='Pools, D000 and DoshCoin explained', ch='DoshCapital', dur='6:40', bg='stars', hook='Pools &|DoshCoin',
       d='How the pools connect, where the profit goes, and why 10% of every pool’s profit flows into DoshCoin.',
       notes=['Each pool has 20 members and its own Dosh Bot', '90% of profit stays with the pool, 10% goes to DoshCoin', 'Members only ever show as codes, never names']),
  dict(id='tour', cat='how', t='Your dashboard: a quick tour', ch='DoshCapital', dur='4:05', bg='home', hook='Dashboard|tour',
       d='Home, Wallet, Trade, Lab and Heart: what each page shows and where to find your balance, your trades and your DoshCoin.',
       notes=['Home shows your total balance and your Growth Packs', 'Trade shows Dosh and Dusti side by side', 'Heart shows the whole Dosh network']),
  dict(id='meet', cat='how', t='Meet Dosh, your AI First Mate', ch='DoshAgents', by='Dosh', dur='2:30', fig='dosh', hook='Meet|Dosh', tone='blue',
       d='Dosh introduces himself: what he watches, how he picks trades, and the limits he never crosses.',
       notes=['Dosh is the only agent that places trades', 'Five crew analysts research and suggest ideas', 'Every trade is logged with the reason and whose idea it was']),
  dict(id='dash', cat='lab', t='Meet Dash, Dosh’s twin sister', ch='DoshAgents', by='Dash', dur='2:45', fig='dash', hook='Meet|Dash', tone='blue',
       d='Dash introduces herself: she leads the research crew, tests new ideas in the Lab, and is out to beat her brother Dosh.',
       notes=['Dash leads the five crew analysts who research the markets', 'She tests every new idea on paper in the Lab first', 'Only Dosh places real trades; Dash and the crew suggest the ideas']),
  dict(id='lab', cat='lab', t='Dosh vs Dash: who’s winning the Lab?', ch='DoshAgents', by='Dash', dur='5:18', bg='lab', hook='Who’s|winning?',
       d='The twins’ weekly scorecard from the Lab: returns, drawdown, win rate and the trades that made the difference.',
       notes=['Both twins paper-trade the same markets with the same limits', 'The scorecard compares return, drawdown and win rate', 'She thinks she’s going to win…']),
  # Market news (BlueFairy, daily)
  dict(id='brief', cat='news', t='Morning brief: gold, the US dollar and what’s ahead', ch='Markets & Finance', by='BlueFairy', ai=True, dur='6:02', fig='BlueFairy', hook='Morning|brief', tone='purple', badge='Today', daily=True,
       d='Today’s video, prepared by BlueFairy and Dusti and checked by the Dosh team: what moved overnight, what’s on the calendar, and what Dosh is watching.',
       notes=['Gold held above its support level overnight', 'US jobs data is due this week: Dosh pauses risky trades before it', 'The US dollar is steady against the major pairs']),
  dict(id='banks', cat='news', t='Central bank week: what to watch', ch='Markets & Finance', by='BlueFairy', ai=True, dur='8:15', fig='BlueFairy', hook='Bank|week', tone='purple',
       d='Rate decisions can move every market at once. What each central bank meeting this week could mean.',
       notes=['Rate decisions often move currencies within minutes', 'Dosh steps aside before major announcements', 'Watch for surprises, not just the decision']),
  dict(id='fx', cat='news', t='Forex majors this week', ch='Markets & Finance', by='Redi2Go', ai=True, dur='5:40', fig='Redi2Go', hook='Forex|week', tone='red',
       d='Redi2Go’s look at EUR/USD, GBP/USD and USD/JPY: the ranges, the trends and the setups to watch.',
       notes=['EUR/USD is moving inside a tight range', 'GBP/USD trend turned down this week', 'USD/JPY is close to a key level']),
  dict(id='levels', cat='news', t='Gold and the NASDAQ: key levels', ch='Markets & Finance', by='BlackLight', ai=True, dur='7:05', fig='BlackLight', hook='Key|levels', tone='gold',
       d='BlackLight marks the support and resistance levels on gold and the NASDAQ 100 that matter this week.',
       notes=['Gold bounced off support twice this week', 'NASDAQ 100 is testing its recent high', 'Levels are ideas for Dosh, not trade instructions']),
  # Live trading & prop firms (Dusti)
  dict(id='copy', cat='live', t='Trader spotlight: how Dusti picks who to copy', ch='DoshAgents', by='Dusti', ai=True, dur='4:48', bg='dustiTrade', hook='Who to|copy?',
       d='Dusti explains how he checks a trader before copying them: steady results, how deep their losses go, and how long their track record is.',
       notes=['Steady results matter more than one big month', 'Dusti stops copying when a trader breaks your drawdown limit', 'He checks live-trading videos against the real track record']),
  dict(id='prop', cat='live', t='Inside a prop firm challenge: the rules that matter', ch='Prop Firms', dur='11:20', bg='doshTrade', hook='Prop firm|rules',
       d='What a prop firm challenge asks of a trader: daily loss limits, maximum drawdown and the habits that pass.',
       notes=['Most challenges fail on the daily loss limit, not the target', 'Small, steady trades beat big swings', 'The same limits protect your own account']),
  dict(id='london', cat='live', t='Live session replay: the London open', ch='Markets & Finance', by='Day&Night', ai=True, dur='24:10', fig='DayandNight', hook='London|open', tone='blue',
       d='A replay of the London session open: what moved, what Day&Night flagged to Dosh, and what Dosh did with it.',
       notes=['The first hour of London is often the busiest', 'Day&Night flags breakouts as they happen', 'Dosh decides; the analysts only suggest']),
  # Training
  dict(id='risk', cat='train', t='Risk limits in plain English', ch='DoshAgents', by='Equaliser', ai=True, dur='5:55', fig='Equaliser', hook='Risk|limits', tone='green',
       d='Drawdown limit, daily loss limit and trade size: what each one does and how to pick yours.',
       notes=['Your drawdown limit is the most you’re willing to lose from your high point', 'The daily loss limit stops trading for the day', 'Trade size keeps any one trade small']),
  dict(id='drawdown', cat='train', t='What a drawdown limit really means', ch='DoshCapital', dur='4:20', bg='doshTrade', hook='Drawdown|explained',
       d='A drawdown limit, worked through with real numbers, and why 10–15% is a sensible range for most members.',
       notes=['A 12% limit on $2,500 means at most $300 down from the high', 'When it’s reached, everything stops', 'You can lower it any time']),
  dict(id='copy101', cat='train', t='Copy trading: how your $500 is shared', ch='DoshAgents', by='Dusti', ai=True, dur='6:10', fig='dusti', hook='Copy|trading', tone='slate',
       d='How Dusti splits your copy money between traders, and how to read “Your result” on the dashboard.',
       notes=['$200, $200 and $100 behind three traders', 'Each result shows dollars and a percentage', 'Pause a trader any time; your money stays set aside']),
  dict(id='candles', cat='train', t='Reading a candle chart', ch='Markets & Finance', by='BlackLight', ai=True, dur='9:30', fig='BlackLight', hook='Candles|101', tone='gold',
       d='Open, high, low and close: how to read a candle, and the patterns BlackLight looks for.',
       notes=['Each candle shows four prices for one period', 'Long wicks show where buyers or sellers stepped in', 'One candle is a clue, not a signal']),
]
V += [
  dict(id='dominator', cat='bots', t='Dominator Intense: how the grid bot works', ch='DoshBots', dur='8:40', icon='robot', hook='Grid bot|explained', tone='blue',
       d='How Dominator places its buy and sell orders, when it closes the basket, and why Dosh pauses it before big news.',
       notes=['It trades both ways from a middle line, so it suits sideways markets', 'The whole basket closes at the target or at $25 profit', 'Dosh pauses it in strong trends and before major news']),
  dict(id='pause', cat='bots', t='When Dosh pauses a robot (and why)', ch='DoshBots', dur='4:15', fig='dosh', hook='Pause the|robot', tone='slate', by='Dosh',
       d='Dosh walks through the signs that make him pause a trading robot: a trend starting, news coming, or losses getting close to your limit.',
       notes=['Pause lets the current trades finish, then stops', 'Stop now closes everything and needs your OK', 'The account drawdown stop always has the last word']),
  dict(id='mql5', cat='bots', t='MQL5 bots: what to check before you trust one', ch='MQL5 Bots', dur='9:05', icon='code', hook='Check the|bot', tone='green',
       d='Before running any MT4 or MT5 robot: the backtest, the drawdown, the lot sizing and the red flags to look for.',
       notes=['Look at years of backtest, including the bad ones', 'Growing lot sizes can hide big risk', 'Run it on a demo account first']),
  dict(id='backtest', cat='bots', t='Backtesting an MT4 bot on your own PC', ch='MQL5 Bots', dur='12:30', icon='code', hook='Backtest|it first', tone='gold',
       d='Step by step through MetaTrader’s Strategy Tester: picking the dates, the data quality and reading the report.',
       notes=['Use the best data quality you can', 'Test several years and several markets', 'Run several MT4 copies to use all your cores']),
]
SHORTS = [
  dict(id='s1', t='What is D000? In 45 seconds', ch='DoshCapital', dur='0:45', sbg='sStars', hook='What is|D000?', d='The master pool in 45 seconds.', notes=['Three pools of 20 members connect to D000', '10% of every pool’s profit flows into DoshCoin']),
  dict(id='s2', t='The Growth Packs in 60 seconds', ch='DoshCapital', dur='1:00', sbg='sCosmos', hook='Growth|Packs', d='Six ways your money is put to work.', notes=['Dosh Bots, D1 and D0 combos, markets, property and DoshCoin']),
  dict(id='s3', t='Dosh’s tip: set your drawdown first', ch='DoshAgents', by='Dosh', dur='0:35', fig='dosh', tone='blue', hook='Set your|limit', d='The one setting to choose before anything else.', notes=['Pick a drawdown limit you can live with', '10–15% suits most members']),
  dict(id='s4', t='Dusti’s rule: stop copying fast', ch='DoshAgents', by='Dusti', dur='0:40', fig='dusti', tone='slate', hook='Stop|fast', d='Why Dusti drops a trader the moment they break your limits.', notes=['Steady beats spectacular', 'Your limits come first']),
  dict(id='s5', t='Dash’s Lab: the idea she’s testing this week', ch='DoshAgents', by='Dash', dur='0:50', fig='dash', tone='blue', hook='Dash’s|Lab', d='What Dash is testing in the Lab this week, in under a minute.', notes=['Every new idea is tested on paper first', 'Only the ideas that pass go to Dosh']),
  dict(id='s6', t='Gold in 30 seconds', ch='Markets & Finance', by='BlackLight', dur='0:30', fig='BlackLight', tone='gold', hook='Gold in|30 secs', d='Where gold is and the level that matters.', notes=['Support held twice this week']),
  dict(id='s7', t='Dosh vs Dash: this week’s score', ch='DoshAgents', by='Dash', dur='0:55', sbg='sLab', hook='This week’s|score', d='The twins’ rivalry in under a minute.', notes=['She thinks she’s going to win…']),
  dict(id='s8', t='Copy trading in 40 seconds', ch='DoshAgents', by='Dusti', dur='0:40', sbg='sDusti', hook='Copy|trading', d='How your copy money is shared between traders.', notes=['$200, $200 and $100 behind three traders']),
]
for x in SHORTS: x['short'] = True; x['cat'] = 'shorts'; x['ai'] = 'by' in x and x['by'] not in ('Dosh', 'Dash')
MEMBERS = [('D203', 'My first month with Dosh'), ('D115', 'Setting my limits as a beginner'), ('D311', 'Why I joined a pool'), ('D207', 'DoshCoin after 6 months')]
CATS = [('all', 'All'), ('how', 'How Dosh works'), ('news', 'Market news'), ('live', 'Live trading & prop firms'), ('train', 'Training'), ('lab', 'Dosh vs Dash'), ('members', 'From members')]
ROWS = [('how', 'How DoshCapital works', 'Start here: the pools, the agents and your dashboard.'),
        ('news', 'Market news', 'Short daily briefs from BlueFairy and the crew analysts.'),
        ('live', 'Live trading & prop firms', 'Replays, trader spotlights and how the pros stay inside their limits.'),
        ('train', 'Training', 'The basics, explained in plain English.'),
        ('lab', 'Dosh vs Dash', 'The twins’ rivalry, week by week.')]

for x in V: x['ai'] = 'by' in x and x['by'] not in ('Dosh', 'Dash')
PLUS = '<i><svg width="8" height="8" viewBox="0 0 10 10"><path d="M5 2v6M2 5h6" fill="none" stroke="currentColor" stroke-width="1.9"/></svg></i>'
UP = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V5M7 10l5-5 5 5M5 19h14"/></svg>'
SEARCH = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>'
LOCK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'
CHK = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

chips = ''.join(f'<button type="button" class="dt-chip{" on" if k == "all" else ""}" data-cat="{k}">{n}</button>' for k, n in CATS)
rows = ''.join(f'''
  <section class="dt-row" data-cat="{k}">
    <div class="dt-rh"><div><h2>{t}</h2><p>{p}</p></div><button type="button" class="dt-all" data-goto="{k}">See all</button></div>
    <div class="dt-grid" data-row="{k}"></div>
  </section>''' for k, t, p in ROWS)
members = ''.join(f'<div class="dt-card dt-mem"><div class="dt-th dt-th-mem"><span class="dt-lock">{LOCK}Members only</span></div><div class="dt-meta"><span class="dt-av dt-av-code">{c[1:]}</span><div><b>{t}</b><small>{c} · member video</small></div></div></div>' for c, t in MEMBERS)

MAIN = f'''<main class="dt">

<section class="dt-hero"><div class="wrap">
  <span class="eyebrow">Doshtube</span>
  <div class="dt-hrow">
    <div><h1>Watch, learn and<br> stay ahead.</h1>
    <p>How DoshCapital works, daily market news, live trading and training, all in one place. Members can share their own videos too.</p></div>
    <div class="dt-tools">
      <label class="dt-search">{SEARCH}<input id="dtQ" type="search" placeholder="Search Doshtube" autocomplete="off" spellcheck="false" aria-label="Search Doshtube"></label>
      <button type="button" class="dt-up" data-upload>{UP}Upload</button>
    </div>
  </div>
</div></section>

<div class="dt-chips" id="dtChips"><div class="wrap"><div class="dt-cscroll" role="tablist" aria-label="Video topics">{chips}</div></div></div>

<div class="wrap dt-body">
  <section class="dt-feat" id="dtFeat">
    <button type="button" class="dt-player" data-v="how" aria-label="Play: How DoshCapital works in 3 minutes">
      <span class="dt-pbg" style="background-image:url(__IMG_cosmos__)"></span>
      <span class="dt-pshade"></span>
      <span class="dt-ptxt"><span class="dt-ptag">Featured · Start here</span><b>How DoshCapital works<br> in 3 minutes</b><small>DoshCapital · 3:12</small></span>
      <span class="dt-play"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span>
    </button>
    <aside class="dt-next"><h3>Up next</h3><div id="dtNext"></div></aside>
  </section>

  <section class="dt-daily" id="dtDaily">
    <button type="button" class="dt-dth" data-v="brief" aria-label="Play today’s video"></button>
    <div class="dt-dtx">
      <span class="dt-new"><i></i>New every morning</span>
      <h2>Today’s video</h2>
      <p class="dt-dt">Morning brief: gold, the US dollar and what’s ahead</p>
      <p>One useful video every day, prepared by <b>BlueFairy</b> and <b>Dusti</b> and checked by the Dosh team before it goes live.</p>
      <div class="dt-dfoot"><span class="dt-avs"><img alt="" src="__IMG_BlueFairy__"><img alt="" src="__IMG_dusti__"></span><span class="dt-ai">AI-assisted</span><button type="button" class="dt-watch" data-v="brief">Watch today’s video</button></div>
    </div>
  </section>
{rows}
  <section class="dt-row" data-cat="members">
    <div class="dt-rh"><div><h2>From members</h2><p>Videos and training shared by DoshCapital members. Every upload is checked before it appears.</p></div><button type="button" class="dt-all dt-upl" data-upload>{UP}Upload a video</button></div>
    <div class="dt-grid dt-mgrid">{members}</div>
  </section>

  <p class="dt-empty" id="dtEmpty" hidden>No videos match “<span></span>” yet.</p>
  <p class="dt-note">Sample titles and thumbnails: videos are coming soon. General information only, not financial advice.</p>
</div>

<div class="dt-modal" id="dtWatch" role="dialog" aria-modal="true" aria-labelledby="dtWT" hidden><div class="dt-scrim" data-close></div><div class="dt-box dt-wbox">
  <button type="button" class="dt-x" data-close aria-label="Close">&times;</button>
  <div class="dt-wplay"><span class="dt-pbg"></span><span class="dt-pshade"></span><button type="button" class="dt-play" aria-label="Play"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></button><span class="dt-soon">This video is coming soon</span></div>
  <div class="dt-wbody">
    <h3 id="dtWT"></h3>
    <div class="dt-wch"><span class="dt-av"></span><div><b></b><small></small></div></div>
    <p class="dt-wd"></p>
    <div class="dt-notes"><div class="dt-nh"></div><ul></ul></div>
    <p class="dt-wf">General information only, not financial advice.</p>
  </div>
</div></div>

<div class="dt-modal" id="dtUpload" role="dialog" aria-modal="true" aria-labelledby="dtUT" hidden><div class="dt-scrim" data-close></div><div class="dt-box dt-ubox">
  <button type="button" class="dt-x" data-close aria-label="Close">&times;</button>
  <span class="dt-uic">{UP}</span>
  <h3 id="dtUT">Share a video with the Dosh community</h3>
  <p>Uploading is for members only. Every video is checked by the Dosh team before it appears.</p>
  <ul class="dt-rules">
    <li>{CHK}Your own video, or one you have the rights to share</li>
    <li>{CHK}No promises of profit or “guaranteed” returns</li>
    <li>{CHK}No personal financial advice: general information only</li>
    <li>{CHK}No referral links, promotions or paid signals</li>
    <li>{CHK}Clear, honest and respectful</li>
  </ul>
  <div class="dt-uctas"><a class="btn btn-white" href="dashboard-app.html" data-login>Log in to upload</a><a class="btn btn-ghost" href="signup.html">Become a member</a></div>
</div></div>

</main>'''

CSS = r'''
/* ═════════ DOSHTUBE ═════════ */
.dt { --dt-card: #0f1724; --dt-line: rgba(255,255,255,.1); --dt-mute: #9aa6b6; --dt-text: #f2f5f9; }
html.light .dt { --dt-card: #fff; --dt-line: #e7e3da; --dt-mute: #5d6470; --dt-text: #15191f; }
.dt-hero { padding: 120px 0 18px; }
.dt .eyebrow { color: #C48870 !important; }
.dt .eyebrow::before { background: #C48870 !important; }
.dt-hero h1 { font-family: 'Cormorant Garamond', 'Times New Roman', serif; font-weight: 500; font-size: clamp(38px, 5vw, 62px); line-height: 1.06; margin: 14px 0 14px; font-variant-numeric: lining-nums; }
.dt-hero p { font-size: 15px; line-height: 1.7; max-width: 560px; margin: 0; color: #c4cfdc; }
html.light .dt-hero p { color: #4b5059; }
.dt-hrow { display: flex; align-items: flex-end; justify-content: space-between; gap: 30px; flex-wrap: wrap; }
.dt-tools { display: flex; gap: 10px; align-items: center; }
.dt-search { display: flex; align-items: center; gap: 10px; width: 320px; height: 46px; padding: 0 16px; border: 1px solid var(--dt-line); background: var(--dt-card); color: var(--dt-mute); transition: border-color .5s ease; }
.dt-search:focus-within { border-color: rgba(212,168,60,.7); }
.dt-search input { flex: 1; min-width: 0; border: 0; outline: 0; background: none; color: var(--dt-text); font: 500 14px 'Manrope', sans-serif; }
.dt-search input::placeholder { color: var(--dt-mute); }
.dt-up { display: inline-flex; align-items: center; gap: 8px; height: 46px; padding: 0 20px; border: 1px solid rgba(255,255,255,.24); background: none; color: var(--dt-text); font: 700 14px 'Manrope', sans-serif; cursor: pointer; transition: border-color .5s ease, background .5s ease; }
.dt-up:hover { border-color: rgba(255,255,255,.55); }
html.light .dt-up { border-color: #cfcabf; } html.light .dt-up:hover { border-color: #15191f; }

.dt-chips { position: sticky; z-index: 20; top: 88px; background: rgba(0,0,0,.86); -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(255,255,255,.06); margin-top: 26px; }
html.light .dt-chips { background: rgba(244,242,237,.9); border-bottom-color: #e5e1d8; }
.dt-cscroll { display: flex; gap: 10px; padding: 14px 0; overflow-x: auto; scrollbar-width: none; }
.dt-cscroll::-webkit-scrollbar { display: none; }
.dt-chip { flex: none; height: 34px; padding: 0 16px; border-radius: 999px; border: 1px solid var(--dt-line); background: var(--dt-card); color: var(--dt-text); font: 600 13px 'Manrope', sans-serif; cursor: pointer; white-space: nowrap; transition: background .5s ease, color .5s ease, border-color .5s ease; }
.dt-chip:hover { border-color: rgba(212,168,60,.55); }
.dt-chip.on { background: #fff; color: #0f1724; border-color: #fff; }
html.light .dt-chip.on { background: #15191f; color: #fff; border-color: #15191f; }

.dt-body { padding: 34px 0 40px; }
.dt-body > section { transition: opacity .6s ease; }
.dt-body > section.dt-hide { display: none; }
.dt-body > section.dt-fade { opacity: 0; }

/* featured player + up next */
.dt-feat { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 22px; margin-bottom: 26px; }
.dt-player, .dt-wplay, .dt-dth { position: relative; display: block; width: 100%; height: 0; padding: 0 0 56.25%; border: 0; overflow: hidden; background: #0b111b; cursor: pointer; text-align: left; color: #fff; }
.dt-pbg { position: absolute; inset: 0; background-size: cover; background-position: center; transition: transform 1.2s cubic-bezier(.22,.8,.3,1); }
.dt-player:hover .dt-pbg, .dt-dth:hover .dt-pbg { transform: scale(1.03); }
.dt-pshade { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(4,7,12,.88) 0%, rgba(4,7,12,.35) 55%, rgba(4,7,12,.1) 100%), linear-gradient(0deg, rgba(4,7,12,.7) 0%, rgba(4,7,12,0) 45%); }
.dt-ptxt { position: absolute; left: 34px; bottom: 30px; right: 40%; }
.dt-ptag { display: inline-block; padding: 5px 10px; margin-bottom: 14px; background: #C48870; color: #fff; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.dt-ptxt b { display: block; font: 500 clamp(26px, 3vw, 40px)/1.08 'Cormorant Garamond', serif; font-variant-numeric: lining-nums; }
.dt-ptxt small { display: block; margin-top: 10px; font: 600 12.5px 'Manrope', sans-serif; color: #c9d1dc; }
.dt-play { position: absolute; left: 50%; top: 50%; width: 74px; height: 74px; margin: -37px 0 0 -37px; border-radius: 50%; display: grid; place-items: center; border: 0; background: linear-gradient(135deg, #d4a83c, #c8924a); color: #101827; box-shadow: 0 14px 34px -10px rgba(0,0,0,.7); cursor: pointer; transition: transform .6s cubic-bezier(.22,.8,.3,1); }
.dt-play svg { margin-left: 4px; }
.dt-player:hover .dt-play { transform: scale(1.08); }
.dt-next { border: 1px solid var(--dt-line); background: var(--dt-card); padding: 18px 16px; display: flex; flex-direction: column; min-height: 0; }
.dt-next h3 { font: 700 11px 'Manrope', sans-serif; letter-spacing: .2em; text-transform: uppercase; color: #C48870; margin: 0 0 12px; }
#dtNext { display: flex; flex-direction: column; gap: 10px; flex: 1; justify-content: space-between; }
.dt-ni { display: grid; grid-template-columns: 132px 1fr; gap: 12px; align-items: center; padding: 0; border: 0; background: none; color: var(--dt-text); text-align: left; cursor: pointer; }
.dt-ni .dt-th { border-radius: 0; }
.dt-ni .dt-hook { font-size: 12.5px; left: 8%; }
.dt-ni .dt-badge, .dt-ni .dt-dur { display: none; }
.dt-ni b { display: block; font: 700 13px/1.35 'Manrope', sans-serif; margin-bottom: 4px; }
.dt-ni small { font: 500 11.5px 'Manrope', sans-serif; color: var(--dt-mute); }
.dt-ni:hover b { color: #d4a83c; }

/* today's video */
.dt-daily { display: grid; grid-template-columns: 420px 1fr; gap: 30px; align-items: center; padding: 22px; margin-bottom: 52px; border: 1px solid rgba(212,168,60,.45); background: linear-gradient(120deg, rgba(212,168,60,.1), rgba(15,23,36,0) 55%), var(--dt-card); }
html.light .dt-daily { background: linear-gradient(120deg, rgba(212,168,60,.12), rgba(255,255,255,0) 55%), #fff; }
.dt-new { display: inline-flex; align-items: center; gap: 8px; font: 700 11px 'Manrope', sans-serif; letter-spacing: .2em; text-transform: uppercase; color: #C48870; }
.dt-new i { width: 7px; height: 7px; border-radius: 50%; background: #4fd3a0; box-shadow: 0 0 0 0 rgba(79,211,160,.6); animation: dtPulse 2.4s ease-out infinite; }
@keyframes dtPulse { 0% { box-shadow: 0 0 0 0 rgba(79,211,160,.55); } 70%, 100% { box-shadow: 0 0 0 9px rgba(79,211,160,0); } }
.dt-daily h2 { font: 500 34px/1.1 'Cormorant Garamond', serif; margin: 8px 0 6px; }
.dt-dt { font: 700 15px/1.45 'Manrope', sans-serif; margin: 0 0 8px; color: var(--dt-text); }
.dt-daily p { font-size: 13.5px; line-height: 1.6; color: var(--dt-mute); margin: 0 0 16px; }
.dt-daily p b { color: var(--dt-text); }
.dt-dfoot { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.dt-avs { display: flex; }
.dt-avs img { width: 34px; height: 34px; border-radius: 50%; object-fit: cover; background: #fff; border: 2px solid var(--dt-card); }
.dt-avs img + img { margin-left: -10px; }
.dt-ai { font: 700 10px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; padding: 5px 9px; border: 1px solid var(--dt-line); color: var(--dt-mute); }
.dt-watch { margin-left: auto; height: 40px; padding: 0 18px; border: 0; background: linear-gradient(135deg, #d4a83c, #c8924a); color: #101827; font: 700 13px 'Manrope', sans-serif; cursor: pointer; transition: filter .5s ease; }

/* rows and cards */
.dt-row { margin-bottom: 52px; }
.dt-rh { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; margin-bottom: 18px; }
.dt-rh h2 { font: 500 32px/1.1 'Cormorant Garamond', serif; margin: 0 0 4px; font-variant-numeric: lining-nums; }
.dt-rh p { font-size: 13.5px; color: var(--dt-mute); margin: 0; }
.dt-all { flex: none; display: inline-flex; align-items: center; gap: 7px; height: 34px; padding: 0 14px; border: 1px solid var(--dt-line); background: none; color: var(--dt-text); font: 600 12.5px 'Manrope', sans-serif; cursor: pointer; transition: border-color .5s ease; }
.dt-all:hover { border-color: rgba(212,168,60,.6); }
.dt-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 22px 18px; }
.dt-card { display: block; padding: 0; border: 0; background: none; color: var(--dt-text); text-align: left; cursor: pointer; font: inherit; transition: opacity .5s ease; }
.dt-th { position: relative; display: block; width: 100%; height: 0; padding-bottom: 56.25%; overflow: hidden; background: #0b111b; }
.dt-th .dt-pbg { transition: transform 1s cubic-bezier(.22,.8,.3,1); }
.dt-card:hover .dt-th .dt-pbg, .dt-card:hover .dt-th .dt-fig { transform: scale(1.05); }
.dt-th .dt-pshade { background: linear-gradient(90deg, rgba(4,7,12,.86) 0%, rgba(4,7,12,.3) 60%, rgba(4,7,12,.05) 100%); }
.dt-hook { position: absolute; left: 7%; top: 50%; transform: translateY(-50%); font: 800 clamp(15px, 1.65vw, 23px)/1.02 'Manrope', sans-serif; text-transform: uppercase; letter-spacing: -.01em; color: #fff; text-shadow: 0 2px 10px rgba(0,0,0,.45); max-width: 64%; }
.dt-hook em { display: block; font-style: normal; color: #f5c542; }
.dt-fig { position: absolute; right: -2%; bottom: -4%; height: 104%; width: auto; transition: transform 1s cubic-bezier(.22,.8,.3,1); }
.dt-fig.dt-face { right: 6%; bottom: 12%; height: 76%; border-radius: 50%; background: #fff; box-shadow: 0 0 0 3px rgba(212,168,60,.85); }
.dt-tone-blue { background: radial-gradient(120% 140% at 85% 30%, #2c5aa8 0%, #0e1d3c 55%, #070c18 100%); }
.dt-tone-purple { background: radial-gradient(120% 140% at 85% 30%, #6a43b8 0%, #24164a 55%, #0b0818 100%); }
.dt-tone-red { background: radial-gradient(120% 140% at 85% 30%, #b8402a 0%, #3e1510 55%, #120605 100%); }
.dt-tone-gold { background: radial-gradient(120% 140% at 85% 30%, #a8781c 0%, #3a2a0c 55%, #110c04 100%); }
.dt-tone-green { background: radial-gradient(120% 140% at 85% 30%, #1d8a64 0%, #0b3428 55%, #04110c 100%); }
.dt-tone-slate { background: radial-gradient(120% 140% at 85% 30%, #62748c 0%, #26303e 55%, #0b0f15 100%); }
.dt-dur { position: absolute; right: 8px; bottom: 8px; padding: 3px 6px; background: rgba(0,0,0,.78); color: #fff; font: 700 11px 'Manrope', sans-serif; font-variant-numeric: lining-nums tabular-nums; }
.dt-badge { position: absolute; left: 8px; top: 8px; padding: 4px 8px; background: #C48870; color: #fff; font: 700 9.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.dt-badge.today { background: #4fd3a0; color: #062a1d; }
.dt-meta { display: flex; gap: 11px; align-items: flex-start; margin-top: 12px; }
.dt-av { width: 34px; height: 34px; border-radius: 50%; flex: none; overflow: hidden; background: #fff; display: grid; place-items: center; box-shadow: 0 0 0 1px var(--dt-line); }
.dt-av img { width: 100%; height: 100%; object-fit: cover; }
.dt-av.dt-av-gpu { background: #141c29; } .dt-av.dt-av-gpu img { object-fit: contain; transform: scale(1.25); }
.dt-av.dt-av-brand { background: #0f1724; } .dt-av.dt-av-brand img { object-fit: contain; padding: 4px; }
.dt-av-code { background: #2a3749; color: #fff; font: 700 11px 'Manrope', sans-serif; }
.dt-meta b { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; font: 700 14px/1.38 'Manrope', sans-serif; margin-bottom: 4px; transition: color .4s ease; }
.dt-card:hover .dt-meta b { color: #d4a83c; }
.dt-meta small { display: block; font: 500 12px/1.5 'Manrope', sans-serif; color: var(--dt-mute); }
.dt-meta small i { font-style: normal; padding: 1px 6px; margin-left: 6px; border: 1px solid var(--dt-line); font-size: 9.5px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }
.dt-th-mem { background: linear-gradient(135deg, #1b2535, #0b111b); }
html.light .dt-th-mem { background: linear-gradient(135deg, #e9e5dc, #d8d3c7); }
.dt-lock { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); display: inline-flex; align-items: center; gap: 7px; padding: 7px 12px; border: 1px solid rgba(255,255,255,.2); color: #dfe6ef; font: 700 11px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; white-space: nowrap; }
html.light .dt-lock { color: #3b4250; border-color: #bdb7aa; }
.dt-mem { cursor: default; }
.dt-empty { text-align: center; padding: 40px 0; color: var(--dt-mute); font-size: 15px; }
.dt-note { margin: 10px 0 0; text-align: center; font-size: 12px; color: var(--dt-mute); }

/* modals */
.dt-modal { position: fixed; inset: 0; z-index: 1300; display: flex; align-items: center; justify-content: center; padding: 24px; opacity: 0; transition: opacity .6s ease; }
.dt-modal.on { opacity: 1; }
.dt-modal[hidden] { display: none; }
.dt-scrim { position: absolute; inset: 0; background: rgba(0,0,0,.72); }
html.light .dt-scrim { background: rgba(21,25,31,.4); }
.dt-box { position: relative; width: 100%; max-height: calc(100vh - 48px); overflow-y: auto; background: #0f1724; border: 1px solid rgba(212,168,60,.4); color: #f2f5f9; transform: translateY(16px); transition: transform .6s cubic-bezier(.22,.8,.3,1); }
.dt-modal.on .dt-box { transform: none; }
html.light .dt-box { background: #fff; color: #15191f; border-color: #e0d6c2; }
.dt-wbox { max-width: 860px; }
.dt-x { position: absolute; top: 12px; right: 12px; z-index: 3; width: 34px; height: 34px; border-radius: 50%; border: 0; background: rgba(0,0,0,.55); color: #fff; font-size: 20px; line-height: 1; cursor: pointer; }
.dt-wplay { cursor: default; }
.dt-soon { position: absolute; left: 50%; top: calc(50% + 56px); transform: translateX(-50%); padding: 7px 14px; background: rgba(0,0,0,.7); color: #fff; font: 600 12.5px 'Manrope', sans-serif; white-space: nowrap; opacity: 0; transition: opacity .6s ease; }
.dt-wplay.tried .dt-soon { opacity: 1; }
.dt-wbody { padding: 22px 26px 24px; }
.dt-wbody h3 { font: 500 30px/1.12 'Cormorant Garamond', serif; margin: 0 0 14px; font-variant-numeric: lining-nums; }
.dt-wch { display: flex; align-items: center; gap: 11px; margin-bottom: 14px; }
.dt-wch b { display: block; font: 700 14px 'Manrope', sans-serif; }
.dt-wch small { font: 500 12px 'Manrope', sans-serif; color: #9aa6b6; }
html.light .dt-wch small { color: #5d6470; }
.dt-wd { font-size: 14px; line-height: 1.65; color: #c4cfdc; margin: 0 0 16px; }
html.light .dt-wd { color: #3b4250; }
.dt-notes { padding: 16px 18px; background: rgba(255,255,255,.05); border-left: 2px solid #d4a83c; }
html.light .dt-notes { background: #f6f3ec; }
.dt-nh { font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .16em; text-transform: uppercase; color: #d4a83c; margin-bottom: 8px; }
html.light .dt-nh { color: #a8761c; }
.dt-notes ul { list-style: none; margin: 0; padding: 0; }
.dt-notes li { position: relative; padding: 4px 0 4px 16px; font-size: 13.5px; line-height: 1.5; }
.dt-notes li::before { content: ''; position: absolute; left: 0; top: 12px; width: 6px; height: 6px; border-radius: 50%; background: #d4a83c; }
.dt-wf { margin: 14px 0 0; font-size: 11.5px; color: #8a94a3; }
.dt-ubox { max-width: 520px; padding: 34px 32px 28px; text-align: center; }
.dt-uic { width: 52px; height: 52px; margin: 0 auto 16px; display: grid; place-items: center; background: linear-gradient(135deg, #d4a83c, #c8924a); color: #101827; }
.dt-uic svg { width: 22px; height: 22px; }
.dt-ubox h3 { font: 500 30px/1.12 'Cormorant Garamond', serif; margin: 0 0 10px; }
.dt-ubox > p { font-size: 14px; line-height: 1.6; color: #c4cfdc; margin: 0 0 18px; }
html.light .dt-ubox > p { color: #4b5059; }
.dt-rules { list-style: none; margin: 0 0 22px; padding: 16px 18px; text-align: left; border: 1px solid rgba(255,255,255,.1); }
html.light .dt-rules { border-color: #e7e3da; }
.dt-rules li { display: flex; gap: 10px; align-items: flex-start; padding: 5px 0; font-size: 13.5px; line-height: 1.45; }
.dt-rules svg { flex: none; margin-top: 2px; color: #d4a83c; }
.dt-uctas { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
.dt-x:focus-visible, .dt-chip:focus-visible, .dt-card:focus-visible { outline: 2px solid #d4a83c; outline-offset: 2px; }

/* tablet and phone */
@media (max-width: 1100px) { .dt-feat { grid-template-columns: 1fr; } .dt-next { display: none; } .dt-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } .dt-daily { grid-template-columns: 1fr 1fr; } }
@media (max-width: 760px) {
  .dt-hero { padding-top: 104px; }
  .dt-tools { width: 100%; } .dt-search { flex: 1; width: auto; }
  .dt-up { padding: 0 16px; }
  .dt-chips { top: 72px; margin-top: 20px; }
  .dt-ptxt { left: 18px; bottom: 16px; right: 18px; } .dt-ptxt b { font-size: 24px; } .dt-ptag { margin-bottom: 8px; }
  .dt-play { width: 50px; height: 50px; margin: 0; left: auto; top: 14px; right: 14px; }
  .dt-wplay .dt-play { left: 50%; top: 50%; right: auto; margin: -25px 0 0 -25px; }
  .dt-soon { top: calc(50% + 40px); }
  .dt-daily { grid-template-columns: 1fr; gap: 18px; padding: 14px; }
  .dt-watch { margin-left: 0; width: 100%; }
  .dt-rh { align-items: flex-start; } .dt-rh p { display: none; } .dt-rh h2 { font-size: 27px; }
  .dt-grid { display: flex; overflow-x: auto; gap: 14px; margin: 0 -24px; padding: 0 24px 4px; scroll-snap-type: x mandatory; scrollbar-width: none; }
  .dt-grid::-webkit-scrollbar { display: none; }
  .dt-grid > * { flex: none; width: 78%; scroll-snap-align: start; }
  .dt-hook { font-size: 21px; }
  .dt-wbody { padding: 18px 18px 20px; } .dt-wbody h3 { font-size: 25px; }
  .dt-modal { padding: 12px; } .dt-ubox { padding: 28px 20px 22px; }
}
'''

JS = r'''
/* ═════════ DOSHTUBE ═════════ */
(function () {
  const $ = id => document.getElementById(id);
  const IMG = __IMGS__, V = __VIDEOS__;
  const NAME = { 'Day&Night': 'DayandNight' };
  const brand = (document.querySelector('.emblem img') || {}).src || '';
  const avatar = ch => { const k = NAME[ch] || ch;
    if (ch === 'DoshCapital') return `<span class="dt-av dt-av-brand"><img alt="" src="${brand}"></span>`;
    if (k === 'Dosh') return `<span class="dt-av"><img alt="" src="${IMG.dosh}"></span>`;
    if (k === 'Dash') return `<span class="dt-av"><img alt="" src="${IMG.dash}"></span>`;
    if (k === 'Dusti') return `<span class="dt-av"><img alt="" src="${IMG.dusti}"></span>`;
    return `<span class="dt-av dt-av-gpu"><img alt="" src="${IMG[k]}"></span>`; };
  const hook = h => { const [a, b] = h.split('|'); return `<span class="dt-hook">${a}<em>${b || ''}</em></span>`; };
  const thumb = v => {
    let inner;
    if (v.bg) inner = `<span class="dt-pbg" style="background-image:url(${IMG[v.bg]})"></span><span class="dt-pshade"></span>`;
    else { const face = ['dosh', 'dash', 'dusti'].includes(v.fig);
      inner = `<span class="dt-pbg dt-tone-${v.tone || 'blue'}"></span><img class="dt-fig${face ? ' dt-face' : ''}" alt="" src="${IMG[v.fig]}">`; }
    return `<span class="dt-th">${inner}${hook(v.hook)}${v.badge ? `<span class="dt-badge${v.daily ? ' today' : ''}">${v.badge}</span>` : ''}<span class="dt-dur">${v.dur}</span></span>`; };
  const sub = v => `${v.ch}${v.ai ? '<i>AI-assisted</i>' : ''}`;
  const card = v => `<button type="button" class="dt-card" data-v="${v.id}" data-q="${(v.t + ' ' + v.ch + ' ' + v.d).toLowerCase().replace(/"/g, '')}">${thumb(v)}<span class="dt-meta">${avatar(v.ch)}<span><b>${v.t}</b><small>${sub(v)}</small></span></span></button>`;

  document.querySelectorAll('.dt-grid[data-row]').forEach(g => { g.innerHTML = V.filter(v => v.cat === g.dataset.row).map(card).join(''); });
  $('dtNext').innerHTML = ['brief', 'pools', 'copy', 'risk'].map(id => { const v = V.find(x => x.id === id);
    return `<button type="button" class="dt-ni" data-v="${v.id}">${thumb(v)}<span><b>${v.t}</b><small>${v.ch} · ${v.dur}</small></span></button>`; }).join('');
  const today = V.find(v => v.daily); document.querySelector('.dt-dth').innerHTML = thumb(today).replace('class="dt-th"', 'class="dt-th" style="position:absolute;inset:0;padding:0;height:auto"') + '<span class="dt-play"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span>';

  /* sticky chips sit just under the header */
  const nav = document.querySelector('.nav'), chipsBar = $('dtChips');
  const stick = () => { if (nav) chipsBar.style.top = nav.offsetHeight + 'px'; };
  stick(); addEventListener('resize', stick);

  /* topics: All shows everything; a topic shows only its row */
  const sections = [...document.querySelectorAll('.dt-body > section')];
  let cat = 'all';
  const apply = () => { const q = $('dtQ').value.trim().toLowerCase(); let any = false;
    sections.forEach(s => { let show;
      if (s.id === 'dtFeat' || s.id === 'dtDaily') show = cat === 'all' && !q;
      else { show = cat === 'all' || s.dataset.cat === cat;
        if (show && q) { const cards = [...s.querySelectorAll('.dt-card[data-q]')]; let n = 0;
          cards.forEach(c => { const hit = c.dataset.q.includes(q); c.style.display = hit ? '' : 'none'; if (hit) n++; }); show = n > 0; }
        else s.querySelectorAll('.dt-card[data-q]').forEach(c => { c.style.display = ''; });
        if (s.dataset.cat === 'members' && q) show = false; }
      if (show) any = true;
      if (show && s.classList.contains('dt-hide')) { s.classList.add('dt-fade'); s.classList.remove('dt-hide'); requestAnimationFrame(() => requestAnimationFrame(() => s.classList.remove('dt-fade'))); }
      else if (!show) s.classList.add('dt-hide'); });
    $('dtEmpty').hidden = any; $('dtEmpty').querySelector('span').textContent = q; };
  const setCat = k => { cat = k; document.querySelectorAll('.dt-chip').forEach(c => { const on = c.dataset.cat === k; c.classList.toggle('on', on); c.setAttribute('aria-selected', on); });
    apply(); const top = chipsBar.getBoundingClientRect().top + scrollY - (nav ? nav.offsetHeight : 0); if (scrollY > top) scrollTo({ top, behavior: 'smooth' }); };
  document.querySelectorAll('.dt-chip').forEach(c => c.addEventListener('click', () => setCat(c.dataset.cat)));
  document.querySelectorAll('[data-goto]').forEach(b => b.addEventListener('click', () => setCat(b.dataset.goto)));
  $('dtQ').addEventListener('input', apply);

  /* modals */
  let last = null;
  const open = m => { last = document.activeElement; m.hidden = false; requestAnimationFrame(() => m.classList.add('on')); const x = m.querySelector('.dt-x'); if (x) x.focus({ preventScroll: true }); document.documentElement.style.overflow = 'hidden'; };
  const close = m => { m.classList.remove('on'); document.documentElement.style.overflow = ''; setTimeout(() => { m.hidden = true; }, 600); if (last) last.focus({ preventScroll: true }); };
  document.querySelectorAll('.dt-modal').forEach(m => m.addEventListener('click', e => { if (e.target.closest('[data-close]')) close(m); }));
  addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll('.dt-modal.on').forEach(close); });
  const watch = id => { const v = V.find(x => x.id === id); if (!v) return; const m = $('dtWatch');
    const pl = m.querySelector('.dt-wplay'); pl.classList.remove('tried');
    const bg = pl.querySelector('.dt-pbg'); bg.className = 'dt-pbg' + (v.bg ? '' : ' dt-tone-' + (v.tone || 'blue')); bg.style.backgroundImage = v.bg ? `url(${IMG[v.bg]})` : '';
    pl.querySelectorAll('.dt-fig, .dt-hook').forEach(n => n.remove());
    if (!v.bg) pl.insertAdjacentHTML('beforeend', `<img class="dt-fig${['dosh', 'dash', 'dusti'].includes(v.fig) ? ' dt-face' : ''}" alt="" src="${IMG[v.fig]}">`);
    pl.insertAdjacentHTML('beforeend', hook(v.hook)); pl.appendChild(pl.querySelector('.dt-play')); pl.appendChild(pl.querySelector('.dt-soon'));
    $('dtWT').textContent = v.t;
    const ch = m.querySelector('.dt-wch'); ch.querySelector('.dt-av').outerHTML = avatar(v.ch);
    ch.querySelector('b').textContent = v.ch; ch.querySelector('small').textContent = v.dur + (v.ai ? ' · AI-assisted, checked by the Dosh team' : '');
    m.querySelector('.dt-wd').textContent = v.d;
    m.querySelector('.dt-nh').textContent = v.ai ? `Key points · summary by ${v.ch}` : 'Key points';
    m.querySelector('.dt-notes ul').innerHTML = v.notes.map(n => `<li>${n}</li>`).join('');
    open(m); };
  document.addEventListener('click', e => { const t = e.target.closest('[data-v]'); if (t && !t.closest('.dt-modal')) return watch(t.dataset.v);
    if (e.target.closest('[data-upload]')) open($('dtUpload')); });
  $('dtWatch').querySelector('.dt-play').addEventListener('click', e => { e.currentTarget.closest('.dt-wplay').classList.add('tried'); });
})();
'''

import layout
MAIN, CSS, JS = layout.make(globals())   # YouTube-style layout (27 Nov)

def build(dest):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>Doshtube — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Doshtube: how DoshCapital works, daily market news, live trading and training videos, all in one place.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    main = MAIN
    for k, v in IMGS.items():
        main = main.replace(f'__IMG_{k}__', v)
    oldmain = t[a:b]; k2 = oldmain.index('<div id="signinOverlay"')
    main = main.replace('</main>', oldmain[k2:-len('</main>')] + '</main>')   # keep the template's sign-in pop-up
    t = t[:a] + main + t[b:]
    docs = {}
    if pathlib.Path(dest).resolve() != pathlib.Path(OUT).resolve():   # chat preview: carry the Stars page inside, since the iframe can't reach site files there
        for f in ('dosh-network', 'dosh-cosmos'):
            docs[f + '.html?hero&bare'] = (SITE / (f + '.html')).read_text().replace('<head>', '<head><script>window.DOSH_HERO = 1; window.DOSH_BARE = 1;</script>', 1)
    js = JS.replace('__EMBEDDOC__', json.dumps(docs).replace('</', '<\\/'))
    js = js.replace('__IMGS__', json.dumps(IMGS)).replace('__VIDEOS__', json.dumps(V)).replace('__SHORTS__', json.dumps(SHORTS))
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    pathlib.Path(dest).write_text(t)
    print('wrote', dest, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else OUT)
