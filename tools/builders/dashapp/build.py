# Builds site/dashboard-app.html (the blank member template) from site/dashboard-demo.html (the full example).
# Blank by default; "See an example" adds html.example, which shows the demo figures again.
#   .ex-only    = example markup (also shows the developer what the server should render there)
#   .blank-only = what a brand-new member sees
#   data-ex     = an element's example content; its own content is the blank value
#   data-f      = the data field the developer fills from the server
import html, re, sys

SITE = '/home/claude/dosh-capital/site/'
t = open(SITE + 'dashboard-demo.html').read()

def rep(a, b, n=1):
    global t
    c = t.count(a)
    assert c == n, (c, a[:120])
    t = t.replace(a, b)

def val(open_tag, old_inner, blank_inner, field=None):
    """open_tag + old_inner  ->  open_tag(+data-ex, data-f) + blank_inner"""
    attrs = f' data-ex="{html.escape(old_inner, quote=True)}"' + (f' data-f="{field}"' if field else '')
    rep(open_tag + old_inner, open_tag[:-1] + attrs + '>' + blank_inner)

def exonly(tag, add_after=''):
    """add class ex-only to a unique opening tag, optionally followed by blank-only markup"""
    m = re.match(r'<(\w+) class="([^"]*)"', tag)
    new = tag.replace(f'class="{m.group(2)}"', f'class="{m.group(2)} ex-only"', 1) if m else re.sub(r'^<(\w+)', r'<\1 class="ex-only"', tag)
    rep(tag, new + add_after)

def ghost(tag, em_html=''):
    """keep the element's size (hidden), with the empty state laid over it"""
    m = re.match(r'<(\w+) class="([^"]*)"', tag)
    new = tag.replace(f'class="{m.group(2)}"', f'class="{m.group(2)} gh"', 1) if m else re.sub(r'^<(\w+)', r'<\1 class="gh"', tag)
    em_html = em_html.replace('<div class="em blank-only', '<div class="em gh-em blank-only', 1)
    rep(tag, em_html + new)

def empty(icon, title, line, btn=None, go=None, cls=''):
    b = f'<a class="em-btn" href="#{go}" data-go="{go}">{btn}</a>' if btn else ''
    return f'<div class="em blank-only {cls}"><span class="em-i">{icon}</span><b>{title}</b><p>{line}</p>{b}</div>'

I_LIST = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M8 7h11M8 12h11M8 17h7"/><circle cx="4.5" cy="7" r=".9" fill="currentColor"/><circle cx="4.5" cy="12" r=".9" fill="currentColor"/><circle cx="4.5" cy="17" r=".9" fill="currentColor"/></svg>'
I_PIE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M12 3a9 9 0 1 0 9 9h-9z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15z"/></svg>'
I_UP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 18l5-6 4 3 7-9"/><path d="M15 6h5v5"/></svg>'
I_ACC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18"/></svg>'
I_PPL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="9" cy="8.5" r="3"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><circle cx="17" cy="9.5" r="2.4"/><path d="M15.5 14.2A4.6 4.6 0 0 1 21 18.5"/></svg>'
I_BOT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01" stroke-linecap="round"/></svg>'
I_CHK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
I_USER = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 20a7.2 7.2 0 0 1 14.4 0"/></svg>'
Z = '$0<span class="c">.00</span>'

# ── page title ──
t = t.replace('<title>DoshPool', '<title>DoshPool', 1)

# ── top bar: who, avatar, profile pop-out ──
val('<div class="who"><b>', 'Duston Archer', 'Your name', 'member.name')
val('<span class="mute">', 'Member D101 · Gold', 'New member', 'member.code, member.tier')
val('<button class="avatar" id="avatarBtn" aria-haspopup="true" aria-expanded="false" aria-label="Profile menu">', 'DA', I_USER, 'member.initials')
val('<span class="prof-av">', 'DA<i class="dot"></i>', I_USER + '<i class="dot"></i>', 'member.initials')
val('<div><b>', 'Duston Archer', 'Your name', 'member.name')
val('<small>', 'dustyarcher@dosh.com', 'you@email.com', 'member.email')
# example switch in the top bar + the note shown on the Lab
rep('<div class="right">\n        <div class="who">', '<div class="right">\n        <button type="button" class="ex-pill" id="exPill"><i></i><span>See an example</span></button>\n        <div class="who">')

# ── HOME ──
val('<div class="cap">Total balance</div><div class="money big">', '$6,641<span class="c">.60</span>', Z, 'home.totalBalance')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+42.8% this year</span>')
GS = '''<div class="gs blank-only" id="gs">
            <div class="gs-hd"><span class="gs-av" id="gsAv"></span><div><div class="gs-eb">Get started</div><b>Welcome to Dosh</b></div>
              <div class="gs-ring" data-f="onboarding.stepsDone"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15.5"/><circle class="gs-arc" cx="18" cy="18" r="15.5" pathLength="100" stroke-dasharray="0 100"/></svg><span><b>0</b>/5</span></div></div>
            <ol class="gs-list">
              <li data-step="verify"><span class="gs-n">1</span><div><b>Verify your identity</b><small>A one-time check, about two minutes.</small></div><a href="#wallet" data-go="wallet" data-gs="verify">Start</a></li>
              <li data-step="bank"><span class="gs-n">2</span><div><b>Link a bank or card</b><small>For deposits and withdrawals.</small></div><a href="#settings" data-go="settings">Link</a></li>
              <li data-step="pool"><span class="gs-n">3</span><div><b>Join or create a pool</b><small>Join a pool of 20, or start your own.</small></div><a href="#wallet" data-go="wallet" data-gs="pool">Choose</a></li>
              <li data-step="deposit"><span class="gs-n">4</span><div><b>Make your first deposit</b><small>Add funds from your linked account.</small></div><a href="#wallet" data-go="wallet">Add funds</a></li>
              <li data-step="meet"><span class="gs-n">5</span><div><b>Meet Dosh and Dash</b><small>See how your AI trading crew works.</small></div><a href="#lab" data-go="lab">Meet</a></li>
            </ol>
            <button type="button" class="gs-ex" data-ex-on>See an example of your dashboard &rarr;</button>
          </div>'''

# transactions
rep('''          <div class="tx-row"><div><b>Monthly contribution · Dosh Pool D100</b>''', '''          ''' + empty(I_LIST, 'No transactions yet', 'Your deposits, contributions and withdrawals will show here.', cls='em-row').replace('<div class="em blank-only', '<div class="em gh-em blank-only', 1) + '''<div class="gh tx-list"><div class="tx-row"><div><b>Monthly contribution · Dosh Pool D100</b>''')
rep('''<div class="amt">$0.00<small>ytd</small></div></div>
        </div>''', '''<div class="amt">$0.00<small>ytd</small></div></div></div>
        </div>''')
exonly('<span class="see">See all <svg width="10" height="10" viewBox="0 0 10 10"><path d="M3 1.5L6.5 5 3 8.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></span>')
# top holdings + allocation
exonly('<div class="expand" data-pop="top" title="Breakdown">')
ghost('<div id="topAssets"></div>', empty(I_UP, 'No holdings yet', 'Your best-performing holdings appear here once you invest.'))
ghost('<div class="amid"><div class="legend" id="legend"></div><div class="donut-wrap" id="donut"></div></div>', empty(I_PIE, 'Nothing allocated yet', 'See how your money is spread once you invest.'))
val('<div class="money" style="font-size:22px">', '$6,275<span class="c">.00</span>', Z, 'portfolio.totalCurrent')
exonly('<span class="see" style="font-size:12px">See All</span>')

# ── PORTFOLIO ──
val('<div class="cap">Total assets current</div><div class="money big">', '$6,275<span class="c">.00</span>', Z, 'portfolio.totalCurrent')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+$1,625.00 profit</span>')
val('<span class="note" style="margin-right:46px">', 'Invested <b class="inv">$4,650</b> · Profit <b class="pos">+$1,625</b>', 'Invested <b class="inv">$0</b> · Profit <b>$0</b>', 'packs.invested, packs.profit')
exonly('<div class="expand" data-pop="packs" title="Breakdown">')
ghost('<div class="plist" id="packs"></div>', empty(I_BOT, 'No Growth Packs yet', 'DoshBots, D1 and D0 Combos, Markets and Property appear here once you invest.', 'Join a pool', 'wallet'))
val('<span class="note">', 'Assets <b class="pos">$848.10</b> · Liabilities <b class="neg">−$481.50</b>', 'Assets <b>$0.00</b> · Liabilities <b>$0.00</b>', 'assets.total, liabilities.total')
ghost('<div class="plist" id="others"></div>', empty(I_ACC, 'Nothing here yet', 'DoshCoin, earnings, network and membership show here as your account grows.'))
for lab, old, cls in [('Total assets investment', '<b style="color:var(--inv)">$4,650.00</b>', 'summary.invested'), ('Total asset profit', '<b class="pos">$1,625.00</b>', 'summary.profit'),
                      ('Total assets current', '<b>$6,275.00</b>', 'summary.current'), ('Total assets less liabilities', '<b class="pos">$366.60</b>', 'summary.net')]:
    o = f'<div class="net"><span>{lab}</span>{old}</div>'
    tag = old[:old.index('>') + 1]; inner = old[len(tag):-4]
    rep(o, f'<div class="net"><span>{lab}</span>{tag[:-1]} data-ex="{html.escape(inner, quote=True)}" data-f="{cls}">$0.00</b></div>')
val('<div class="net final"><span>Final balance</span><b class="money">', '$6,641<span class="c">.60</span>', Z, 'summary.finalBalance')

# ── AI TRADER ──
val('<div class="cap">Balance managed by Dosh</div><div class="money big">', '$2,500<span class="c">.00</span>', Z, 'trader.balance')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+3.4% this month</span>')
exonly('<div class="card at-ctl">', '')
rep('''<div><small>AI profit</small><b class="pos at-big">+$412.60</b></div></div>
        </div>''', '''<div><small>AI profit</small><b class="pos at-big">+$412.60</b></div></div>
        </div>
        <div class="card at-ctl at-off blank-only">
          <div class="at-auto"><button class="toggle" disabled aria-pressed="false" aria-label="Autopilot"></button><div><b>Autopilot off</b><small>Dosh isn&#8217;t trading for you yet. You can switch it on after your first deposit.</small></div></div>
          <div class="at-ks"><div><small>Today</small><b>$0.00</b></div><div><small>Open</small><b>0</b></div><div><small>Win rate</small><b>&mdash;</b></div><div><small>AI profit</small><b class="at-big" data-f="trader.profitAllTime">$0.00</b></div></div>
        </div>''')
val('<div class="at-lim"><div class="at-lt"><span>Drawdown limit</span><b>', '1.8% used of 12%', '0% used of 12%', 'limits.drawdown')
val('<div class="at-lim"><div class="at-lt"><span>Daily loss limit</span><b>', '$12 used of $75', '$0 used of $75', 'limits.dailyLoss')
rep('<div class="at-bar"><i style="width:15%"></i></div>', '<div class="at-bar"><i class="ex-only" style="width:15%"></i></div>')
rep('<div class="at-bar"><i style="width:16%"></i></div>', '<div class="at-bar"><i class="ex-only" style="width:16%"></i></div>')
val('<span class="at-cnt" id="atCnt">', '', 'None', 'trader.approvals')
exonly('<button class="at-stop" id="atStop" title="Stops Dosh&#8217;s trading and Dusti&#8217;s copying">')
_dsw = '<span class="at-dsw"><span id="atDustiTxt">Dusti on</span><button type="button" class="toggle on" id="atDusti" aria-pressed="true" aria-label="Dusti takes copy trades"></button></span>'
rep(_dsw, _dsw.replace('class="at-dsw"', 'class="at-dsw ex-only"', 1) + '<span class="at-dsw blank-only"><span>Dusti off</span><button type="button" class="toggle" disabled aria-pressed="false" aria-label="Dusti takes copy trades"></button></span>')
ghost('<div id="atAppr"></div>', empty(I_CHK, 'Nothing to approve', 'Trades that need your OK will wait here.'))
ghost('<div id="atCopy"></div>', empty(I_PPL, 'You&#8217;re not copying anyone yet', 'Follow a trader and their trades are copied inside your limits.', 'Find traders', None).replace('href="#None" data-go="None"', 'href="ai-advisor.html#aiCopy"'))
val('<div class="at-csum">', '<span>Allocated <b>$500</b> of your $1,000 copy limit</span><span>Result <b class="pos">+$45.15 <i class="at-pct">· +9.0%</i></b></span>', '<span>Allocated <b>$0</b> of your $1,000 copy limit</span><span>Result <b>$0.00</b></span>', 'copy.allocated, copy.result')
rep('<div class="at-cbar"><i style="width:50%"></i></div>', '<div class="at-cbar"><i class="ex-only" style="width:50%"></i></div>')
val('<div class="cap">Balance managed by Dusti</div><div class="money big">', '$500<span class="c">.00</span>', Z, 'copy.balance')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+$45.15 since start</span>')
ghost('<div class="at-svg" id="atSvg"></div>', empty(I_UP, 'No trades yet', 'Your trading chart appears after Dosh&#8217;s first trade for you.'))
ghost('<small id="atTr"></small>')
val('<div class="at-hd"><div class="panel-title">Open trades</div><span class="at-cnt">', '3 open', '0 open', 'trader.openCount')
ghost('<div class="at-tbl" id="atOpen"></div>', empty(I_LIST, 'No open trades', 'Trades Dosh opens for you will show here.'))
val('<div class="at-hd"><div class="panel-title">Activity log</div><span class="at-cnt">', 'Today', 'Today', None)
ghost('<div class="at-ll" id="atLog"></div>', empty(I_BOT, 'No activity yet', 'Every step Dosh takes is written here in plain English.'))

# ── SETTINGS ──
m = re.search(r'<span class="st-av st-photo"><img src="[^"]+" alt="Profile photo"></span>', t)
ph = m.group(0)
rep(ph, f'<span class="st-av st-blank">{I_USER}</span>')   # no demo photo in the template
val('<div class="money big st-nm">', 'Duston Archer', 'Your name', 'member.name')
val('<div class="st-hd">', '@duston-archer · 📍 Sydney, Australia · Member D101 · Gold', 'New member · your member code appears when you join a pool', 'member.handle, member.city, member.code, member.tier')
# personal details: inputs start empty
pers = t[t.index('<div class="card st-card st-pers">'):t.index('<div class="card st-card st-fill"><div class="at-hd"><div class="panel-title">Preferences')]
assert 'Duston' in pers
pers2 = re.sub(r'<input([^>]*?) value="([^"]+)"', lambda mm: mm.group(0) if mm.group(2) == 'Australia' else f'<input{mm.group(1)} value="" data-ex="{mm.group(2)}"', pers)
pers2 = re.sub(r'<option value="([^"]*)" selected>', r'<option value="\1">', pers2)
rep(pers, pers2)
val('<div class="st-row"><div><b>Email</b><small>', 'duston@doshpool.com', 'you@email.com', 'member.email')
val('<div class="st-row"><div><b>Password</b><small>', 'Last changed 3 months ago', 'Set when you signed up', 'member.passwordChanged')
rep('''            <div class="st-row"><div><b>Visa •••• 4558</b>''', '''            <div class="ex-only"><div class="st-row"><div><b>Visa •••• 4558</b>''')
rep('''<span class="st-tag">Default</span></div>
            <div class="st-row"><div><b>CommBank •••• 2291</b><small>Everyday account · verified</small></div><button type="button" class="st-btn">Remove</button></div>''',
    '''<span class="st-tag">Default</span></div>
            <div class="st-row"><div><b>CommBank •••• 2291</b><small>Everyday account · verified</small></div><button type="button" class="st-btn">Remove</button></div></div>''')
val('<div><div class="cap">Need help? We’re here.</div><div class="money big">', 'Priority support', 'Support', 'member.supportLevel')
rep('<span class="st-trophy">🏆</span>', '<span class="st-trophy st-chat"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0674f" stroke-width="1.8" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/></svg></span>')
val('<span class="st-trophy st-chat"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a0674f" stroke-width="1.8" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/></svg></span><div>', '<b>Gold member</b><small>Priority support · replies in about 24 hours</small>', '<b>Member support</b><small>Ask Dosh any time, or create a ticket</small>', 'member.tier')
val('<div class="st-tk"><div><small>My tickets</small><b>', '1 open · 3 resolved', 'No tickets yet', 'support.tickets')
rep('<span class="st-prog">In progress</span>', '')

rep('<p>Set up your pools, make a first deposit and track your portfolio.</p><button type="button" class="st-btn">Get started</button>', '<p>Set up your pools, make a first deposit and track your portfolio.</p><button type="button" class="st-btn" data-gs-open>Get started</button>')

# settings never show the demo member: drop the demo cards and every example value in this view
s = t.index('<div class="ex-only"><div class="st-row"><div><b>Visa'); e = t.index('Remove</button></div></div>', s) + len('Remove</button></div></div>')
t = t[:s] + t[e:]
a = t.index('data-view="settings"'); b = t.index('data-view="lab"')
t = t[:a] + re.sub(r' data-ex="[^"]*"', '', t[a:b]) + t[b:]
assert 'Duston' not in t[a:t.index('data-view="lab"')]

# ── WALLET ──
val('<div class="cap">Total balance</div><div class="money big">', '$16,526<span class="c">.60</span>', Z, 'wallet.totalBalance')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+4.2% this month</span>')

exonly('<div class="mm">', '')
rep('''              <button class="mm-go" id="mmGo" disabled>Withdraw money</button>
            </div>
          </div>''', '''              <button class="mm-go" id="mmGo" disabled>Withdraw money</button>
            </div>
          </div>
          <div class="mm mm-blank blank-only">
            <div class="seg"><span class="on"><i><svg width="9" height="9" viewBox="0 0 10 10"><path d="M5 2v6M2 5h6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></i>Add funds</span><span class="off">Withdraw</span></div>
            <div class="mm-body"><div class="mm-field empty"><span class="dot"></span><div><b>No account linked yet</b><small>Link a bank or card to add funds</small></div></div>
              <a class="mm-go" href="#settings" data-go="settings">Link a bank or card</a></div>
          </div>''')
val('<span class="note" style="margin-right:46px">', '3 accounts · <b class="inv">$16,526.60</b>', 'No accounts yet', 'wallet.accountCount, wallet.accountsTotal')
ghost('<div id="accts"></div>', empty(I_ACC, 'No accounts yet', 'Your pool, Dosh Wallet and DoshCoin accounts appear here when you join or create a pool.', cls='em-light'))
# val('<div><div class="cap">DoshCoin value</div><div class="money">', '$22,398<span class="c">.50</span>', Z, 'doshcoin.value')
# exonly('<span class="chip up"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+12.0%</span>')
# ghost('<div class="gauge" data-tip="Account performance · 74%">', '<div class="em blank-only coin-em"><p>New members start at $0. Your DoshCoin share grows with your profit, monthly investing and referrals.</p></div>')
rep('''<div class="ends"><span>0%</span><span>100%</span></div>
            </div>''', '''<div class="ends"><span>0%</span><span>100%</span></div>
            </div>
''')
for lab, old, new, f in [('DoshCoin acquired', '<b class="pos">$338.10</b>', '$0.00', 'doshcoin.acquired'), ('Monthly investment', '<b>$100.00</b>', '$0.00', 'member.monthlyInvestment'),
                         ('No. of members', '<b>20</b>', '0', 'pool.members'), ('Network referrals', '<b>178</b>', '0', 'network.referrals')]:
    tag = old[:old.index('>') + 1]; inner = old[len(tag):-4]
    rep(f'<div><span>{lab}</span>{old}</div>', f'<div><span>{lab}</span>{tag[:-1].replace(" class=\"pos\"", "")} data-ex="{inner}" data-f="{f}">{new}</b></div>')
ghost('<div class="ar-sum">')
ghost('<div class="ar-chart" id="arChart"></div>', empty(I_PPL, 'No referrers yet', 'When friends join through your link, their activity shows here.'))
val('<div><div class="cap">Rewards all time</div><div class="money big">', '$1.68K', Z, 'referrals.rewardsAllTime')
exonly('<span class="chip up chip-lg"><svg viewBox="0 0 10 10"><path d="M2 8L8 2M3.5 2H8v4.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>+9.1% rewards</span>')

val('<span id="refUrl">', 'doshcapital.com/referral=8724659873', 'doshcapital.com/referral=your-code', 'member.referralLink')
rep('<button class="toggle on" id="roundups" aria-pressed="true" aria-label="Round-ups on"></button>', '<button class="toggle" id="roundups" aria-pressed="false" aria-label="Round-ups off"></button>')
val('<div><div class="cap">Spare change pot</div><div class="money">', '$7<span class="c">.20</span>', Z, 'change.pot')
val('<div class="togo">', '<b>$2.80</b> to go', '<b>$10.00</b> to go', 'change.toGo')
rep('<div class="pbar" data-tip="$7.20 of $10.00"><span id="potBar" data-w="72%"></span></div>', '<div class="pbar" data-tip="$0.00 of $10.00"><span id="potBar" class="ex-only" data-w="72%"></span></div>')
val('<div class="src"><span>From Dosh Wallet spending</span><b>', '$4.40', '$0.00', 'change.fromWallet')
val('<div class="src"><span>From linked card spending</span><b>', '$2.80', '$0.00', 'change.fromCards')

# ── LAB note + HEART (public versions) ──
rep('''<label class="search">''', '''<div class="lab-note" id="labNote"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>View only &middot; You&#8217;re watching the Dosh team&#8217;s live test · sample data</div>
      <label class="search">''')
rep("const SRC = { stars: 'dosh-network.html?embed', cosmos: 'dosh-cosmos.html?embed' };", "const SRC = { stars: 'dosh-network.html?hero&embed', cosmos: 'dosh-cosmos.html?hero&embed' };   // public versions: codes only, start-state cards")
rep("if (e.data.doshGo === 'dash') location.hash = '#dashboard'; });", "if (e.data.doshGo === 'dash' || e.data.doshGo === 'join') location.hash = '#dashboard'; });")

# ── blue card stacks and referral cards: same cards, $0 for a new member ──
rep("""      <div><div class="money">${fmt(s.v)}</div><div class="sub">${s.sub}</div></div>
    </div>` : `""", """      <div><div class="money">${fmt(BLANK() ? 0 : s.v)}</div><div class="sub">${BLANK() ? (BSUB[s.k] || s.sub) : s.sub}</div></div>
    </div>` : `""")
rep("<span class=\"label\">${s.k}</span><span class=\"chip up\">${UP}+ ${s.pct}</span></div>\n      <div><div", "<span class=\"label\">${s.k}</span>${BLANK() ? '<span class=\"chip nt\">0.0%</span>' : `<span class=\"chip up\">${UP}+ ${s.pct}</span>`}</div>\n      <div><div")
rep("<div class=\"stk\" data-k=\"${s.k}\"><div class=\"row1\"><span class=\"tile\">${s.icon}</span><span class=\"label\">${s.k}</span><span class=\"chip up\">${UP}+ ${s.pct}</span></div></div>",
    "<div class=\"stk\" data-k=\"${s.k}\"><div class=\"row1\"><span class=\"tile\">${s.icon}</span><span class=\"label\">${s.k}</span>${BLANK() ? '<span class=\"chip nt\">0.0%</span>' : `<span class=\"chip up\">${UP}+ ${s.pct}</span>`}</div></div>")
rep("""$('stack').addEventListener('click', e => { const s = e.target.closest('.stk[data-k]'); if (s) { front = s.dataset.k; renderStack(); } });
renderStack();""", """$('stack').addEventListener('click', e => { const s = e.target.closest('.stk[data-k]'); if (s) { front = s.dataset.k; renderStack(); } });
renderStack(); window.reHomeStack = renderStack;""")
rep("<span class=\"chip card-no\">${s.no}</span></div>\n      <div class=\"foot\"><div><div class=\"money\">${fmt(s.v)}</div><div class=\"sub\">${s.sub}</div></div>",
    "<span class=\"chip card-no\">${BLANK() ? '•••• ····' : s.no}</span></div>\n      <div class=\"foot\"><div><div class=\"money\">${fmt(BLANK() ? 0 : s.v)}</div><div class=\"sub\">${BLANK() ? (BSUB[s.k] || '') : s.sub}</div></div>")
rep("<span class=\"label\">${s.k}</span><span class=\"chip card-no\">${s.no}</span></div></div>`).join('');",
    "<span class=\"label\">${s.k}</span><span class=\"chip card-no\">${BLANK() ? '•••• ····' : s.no}</span></div></div>`).join('');")
rep("""$('wStack').addEventListener('click', e => { const s = e.target.closest('.stk[data-k]'); if (s) { front = s.dataset.k; renderStack(); } });
renderStack();""", """$('wStack').addEventListener('click', e => { const s = e.target.closest('.stk[data-k]'); if (s) { front = s.dataset.k; renderStack(); } });
renderStack(); window.reWalletStack = renderStack;""")
rep("$('refs').innerHTML = REFS.map((m, i) => `", "window.reRefs = () => $('refs').innerHTML = REFS.map((m, i) => BLANK() ? `<div class=\"card mcard\">\n  <div class=\"mhead\"><span class=\"tile\">${IC[m.i]}</span><div><div class=\"mname\">${m.n}</div><div class=\"mcode\">${m.c}</div></div></div>\n  <div class=\"spark-flat\"></div><div class=\"money mval\">${/^\\$/.test(m.v) ? '$0' : '0'}</div><div><span class=\"chip nt\">Not yet</span></div></div>` : `")
i = t.index("window.reRefs = () =>"); j = t.index(".join('');", i) + len(".join('');")
t = t[:j] + "\nreRefs();" + t[j:]
rep("<head>", "<head>\n<script>window.BLANK = () => !document.documentElement.classList.contains('example');   /* blank member template until 'See an example' */\nwindow.BSUB = { Earnings: 'Other earnings, net of liabilities', Investment: 'Not invested yet', Profit: 'Total asset profit', Savings: 'Dosh Savings', 'Visa Debit': 'Link a card to use round-ups', 'Dosh Wallet': 'Your Dosh Wallet' };</script>")

rep("const IS_MEMBER = !/[?&]new\\b/.test(location.search);", "const IS_MEMBER = false;   // template: the Join / Invest panel shows the new-member offers")
# ── styles ──
CSS = '''/* ═════════ BLANK MEMBER TEMPLATE (22 Nov) ═════════ */
html:not(.example) .ex-only { display: none !important; }
html.example .blank-only { display: none !important; }
/* Lab is view only for members: switches and tabs are locked */
[data-view="lab"] .toggle, [data-view="lab"] .lb-tabs button { pointer-events: none; cursor: default; }
[data-view="lab"] .toggle { opacity: .6; }
/* no example on Settings */
html.on-settings .ex-pill { visibility: hidden; }
html:not(.example) .gh { visibility: hidden !important; }
.gh-em, .blue > .gh-em { position: absolute !important; z-index: 2; box-sizing: border-box; padding: 8px 14px; overflow: hidden; }
.em.coin-em p { max-width: 260px; }
.stk .chip.nt { background: rgba(12,22,34,.16); color: #0c1622; } html.light .stk .chip.nt { background: rgba(255,255,255,.6); color: #15191f; }
html:not(.example) #atTabs i { visibility: hidden; }   /* trade counts per market */
.refs .spark-flat { height: 18px; margin: 2px 0 18px; border-bottom: 1px dashed rgba(255,255,255,.16); }
html.light .refs .spark-flat { border-color: #ddd8cc; }
.em { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 6px; padding: 18px 16px; flex: 1; min-height: 0; color: var(--mute); }
.em .em-i { width: 42px; height: 42px; border-radius: 50%; display: grid; place-items: center; background: rgba(255,255,255,.06); border: 1px solid var(--line); color: #C48870; margin-bottom: 4px; }
.em .em-i svg { width: 20px; height: 20px; }
.em b { color: var(--text); font-size: 14.5px; font-weight: 700; }
.em p { margin: 0; font-size: 12.5px; line-height: 1.5; max-width: 300px; }
.em-btn { margin-top: 8px; display: inline-flex; align-items: center; justify-content: center; height: 34px; padding: 0 16px; border-radius: 999px; background: #fff; color: #0f1724; font-size: 12.5px; font-weight: 700; text-decoration: none; border: 0; cursor: pointer; font-family: inherit; transition: transform .4s ease, opacity .4s ease; }
.em-btn:hover { transform: translateY(-1px); }
.em-btn.em-ghost { background: transparent; color: var(--text); border: 1px solid var(--line); }
.em.em-row { display: grid; grid-template-columns: 42px 1fr; column-gap: 14px; row-gap: 2px; align-items: center; align-content: center; text-align: left; padding: 6px 0 0; }
.em.em-row .em-i { margin: 0; grid-row: span 2; } .em.em-row b { align-self: end; } .em.em-row p { align-self: start; max-width: none; }
html:not(.example) .summary .net b, html:not(.example) .note b, html:not(.example) .cstats b { color: var(--text) !important; }
.mini .spark-flat { height: 18px; margin: 2px 0 18px; border-bottom: 1px dashed rgba(255,255,255,.16); }
html.light .mini .spark-flat { border-color: #ddd8cc; }
.blue .em b, .blue .em { color: #12304e; } .blue .em p { color: rgba(18,48,78,.75); } .blue .em .em-i { background: rgba(255,255,255,.45); border-color: rgba(18,48,78,.15); color: #8a5a44; }
.em-card { padding: 24px; }
/* the example switch */
.ex-pill { display: inline-flex; align-items: center; gap: 8px; height: 34px; padding: 0 15px 0 12px; border-radius: 999px; border: 1px solid rgba(196,136,112,.55); background: rgba(196,136,112,.1); color: #e0b39f; font: 700 12px 'Manrope', sans-serif; cursor: pointer; white-space: nowrap; transition: background .6s ease, color .6s ease; }
.ex-pill i { width: 7px; height: 7px; border-radius: 50%; background: #C48870; }
html.example .ex-pill { background: #C48870; color: #fff; border-color: #C48870; } html.example .ex-pill i { background: #fff; animation: exPing 2.4s ease-out infinite; }
@keyframes exPing { 0% { box-shadow: 0 0 0 0 rgba(255,255,255,.7); } 70%, 100% { box-shadow: 0 0 0 7px rgba(255,255,255,0); } }
.ex-banner { position: fixed; z-index: 60; left: 50%; bottom: 22px; transform: translate(-50%, 30px); opacity: 0; pointer-events: none; display: flex; align-items: center; gap: 14px; padding: 10px 10px 10px 18px; border-radius: 999px; background: #C48870; color: #fff; font-size: 13px; box-shadow: 0 14px 36px rgba(0,0,0,.35); transition: opacity .8s ease, transform .8s ease; white-space: nowrap; }
.ex-banner b { font-weight: 800; letter-spacing: .04em; }
.ex-banner button { height: 30px; padding: 0 14px; border-radius: 999px; border: 0; background: #fff; color: #7a4a36; font: 700 12px 'Manrope', sans-serif; cursor: pointer; }
html.example .ex-banner { opacity: 1; transform: translate(-50%, 0); pointer-events: auto; }
/* get started */
.gs { display: flex; flex-direction: column; min-height: 0; padding: 14px 16px 10px; border-radius: 16px; background: linear-gradient(160deg, rgba(196,136,112,.16), rgba(255,255,255,.04) 55%); border: 1px solid rgba(196,136,112,.35); }
.gs-hd { display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }
.gs-av { width: 38px; height: 38px; border-radius: 50%; flex: none; background: #fff center / cover no-repeat; box-shadow: 0 0 0 2px #d4a83c; }
.gs-eb { font-size: 10px; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; color: #C48870; }
.gs-hd b { font-size: 17px; font-weight: 700; }
.gs-ring { margin-left: auto; position: relative; width: 40px; height: 40px; flex: none; }
.gs-ring svg { width: 40px; height: 40px; transform: rotate(-90deg); } .gs-ring circle { fill: none; stroke: rgba(255,255,255,.12); stroke-width: 3; } .gs-ring .gs-arc { stroke: #C48870; stroke-linecap: round; }
.gs-ring span { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; gap: 1px; font-size: 10.5px; color: var(--mute); } .gs-ring span b { font-size: 12px; color: var(--text); }
.gs-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; flex: 1; justify-content: space-between; }
.gs-list li { display: grid; grid-template-columns: 22px 1fr auto; align-items: center; gap: 10px; padding: 3px 0; }
.gs-n { width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center; font-size: 11px; font-weight: 800; border: 1px solid rgba(196,136,112,.6); color: #e0b39f; }
.gs-list b { display: block; font-size: 12.5px; font-weight: 700; } .gs-list small { display: block; font-size: 11px; color: var(--mute); }
.gs-list a { font-size: 11.5px; font-weight: 700; color: var(--text); text-decoration: none; padding: 5px 11px; border-radius: 999px; border: 1px solid var(--line); white-space: nowrap; transition: background .5s ease; }
.gs-list a:hover { background: rgba(255,255,255,.08); }
.gs-list li.done .gs-n { background: #C48870; color: #fff; border-color: #C48870; } .gs-list li.done b { text-decoration: line-through; opacity: .6; }
.gs-ex { margin-top: 6px; align-self: flex-start; border: 0; background: none; padding: 2px 0; color: #e0b39f; font: 700 12px 'Manrope', sans-serif; cursor: pointer; text-decoration: underline; text-underline-offset: 3px; }
/* wallet blanks */
.w-first { display: flex; flex-direction: column; justify-content: center; gap: 8px; padding: 18px 20px; border-radius: 16px; background: linear-gradient(160deg, rgba(196,136,112,.16), rgba(255,255,255,.04) 55%); border: 1px solid rgba(196,136,112,.35); }
.w-first .money { font-size: 30px; } .w-first p { margin: 0; font-size: 12.5px; color: var(--mute); line-height: 1.5; max-width: 320px; }
.w-first-btns { display: flex; gap: 8px; flex-wrap: wrap; } .w-first-btns .em-btn { margin-top: 4px; }
.mm-blank .seg .off { opacity: .45; } .mm-blank .mm-body { display: flex; flex-direction: column; gap: 10px; }
.mm-blank a.mm-go { display: grid; place-items: center; text-decoration: none; }
.coin-new { margin: 10px 0 12px; font-size: 12.5px; line-height: 1.5; color: var(--mute); }
.at-off .toggle { opacity: .55; cursor: default; }
.at-st.at-ready { color: var(--mute) !important; } .at-st.at-ready::before { background: var(--mute) !important; box-shadow: none !important; }
.st-blank { display: grid; place-items: center; background: rgba(255,255,255,.08); color: var(--mute); }
.st-blank svg { width: 34px; height: 34px; }
/* lab note */
.lab-note { display: none; align-items: center; gap: 8px; margin-right: 14px; height: 34px; padding: 0 14px; border-radius: 999px; border: 1px solid var(--line); font-size: 12px; color: var(--mute); white-space: nowrap; }
.lab-note i { width: 7px; height: 7px; border-radius: 50%; background: var(--up, #3fd0a4); }
.lab-note.on { display: inline-flex; }
/* light mode */
html.light .em .em-i { background: #f4f2ed; border-color: #e7e3da; }
html.light .gs, html.light .w-first { background: linear-gradient(160deg, rgba(196,136,112,.14), #fff 60%); }
html.light .gs-ring circle { stroke: #e7e3da; } html.light .gs-ring .gs-arc { stroke: #C48870; }
html.light .gs-n { color: #a0674f; } html.light .gs-ex { color: #a0674f; }
html.light .gs-list a { border-color: #e2ded4; } html.light .em-btn { background: #15191f; color: #fff; } html.light .em-btn.em-ghost { background: transparent; color: #15191f; border-color: #e2ded4; }
html.light .ex-pill { color: #a0674f; } html.light.example .ex-pill { color: #fff; } html.light .st-blank { background: #f2efe8; }
@media (max-width: 899px) {
  .ex-pill span { display: none; } .ex-pill { padding: 0 11px; } .ex-pill::after { content: 'Example'; }
  html.example .ex-pill::after { content: 'Exit'; }
  .ex-banner { bottom: 86px; font-size: 12px; } .ex-banner span { display: none; }
  .lab-note { display: none !important; }
  .gs { min-height: 320px; }
}
'''
k = t.index('</style>\n</head>'); t = t[:k] + CSS + t[k:]
rep('<div id="stage">', '<div class="ex-banner" role="status"><b>EXAMPLE FIGURES</b><span>This is how your dashboard looks once you&#8217;ve joined a pool and invested.</span><button type="button" data-ex-off>Back to my dashboard</button></div>\n<div id="stage">')

# ── script ──
JS = r'''
/* ═════════ BLANK MEMBER TEMPLATE ═════════
   The page opens blank. "See an example" fills it with sample figures for a moment (nothing is saved),
   "Back to my dashboard" empties it again. The server fills every [data-f] for a real member. */
(function () {
  const root = document.documentElement;
  /* category tiles: a blank copy of the six tiles with $0 */
  const mini = $('mini');
  if (mini) { const mb = mini.cloneNode(true); mb.id = 'miniBlank'; mb.classList.add('blank-only');
    mb.querySelectorAll('.spark').forEach(s => { const d = document.createElement('div'); d.className = 'spark-flat'; s.replaceWith(d); }); mb.querySelectorAll('[data-tip]').forEach(x => x.removeAttribute('data-tip'));
    mb.querySelectorAll('.mval').forEach(v => { v.innerHTML = '$0'; v.dataset.f = 'categories[].value'; });
    mb.querySelectorAll('.chip').forEach(c => { c.className = 'chip nt'; c.textContent = 'Not yet'; });
    const c0 = mb.querySelector('.mcode'); if (c0) c0.textContent = 'AI TRADING';
    mini.classList.add('ex-only'); mini.after(mb); }
  /* AI Trader crew: a new member starts with Dosh ready and room to add agents */
  const crew = $('atCrew');
  if (crew) { const cb = crew.cloneNode(true); cb.id = 'atCrewBlank'; cb.classList.add('blank-only');
    cb.querySelectorAll('.at-ag:not(.at-add)').forEach((c, i) => { if (i) { c.remove(); return; }
      const st = c.querySelector('.at-st'); if (st) { st.textContent = 'Ready'; st.classList.add('at-ready'); }
      c.querySelectorAll('.r b').forEach(b => { b.className = ''; b.textContent = '\u2014'; }); });
    const add = cb.querySelector('.at-add'); if (add) { cb.insertBefore(add.cloneNode(true), add); cb.insertBefore(add.cloneNode(true), add); }
    crew.classList.add('ex-only'); crew.after(cb); }
  /* Dosh's photo on the Get started card */
  const dp = document.querySelector('.lb-av-dosh img'); if (dp && $('gsAv')) $('gsAv').style.backgroundImage = 'url(' + dp.src + ')';
  /* example on / off */
  const swap = on => document.querySelectorAll('[data-ex]').forEach(el => {
    if (!('bl' in el.dataset)) el.dataset.bl = el.tagName === 'INPUT' ? el.value : el.innerHTML;
    const v = on ? el.dataset.ex : el.dataset.bl; if (el.tagName === 'INPUT') el.value = v; else el.innerHTML = v; });
  window.dashExample = on => {
    root.classList.toggle('example', on); swap(on);
    const p = $('exPill'); if (p) p.querySelector('span').textContent = on ? 'Back to my dashboard' : 'See an example';
    ['reHomeStack', 'reWalletStack', 'reRefs'].forEach(f => window[f] && window[f]());
    requestAnimationFrame(() => { dispatchEvent(new Event('resize')); placeGh(); if (on && $('potBar')) $('potBar').style.width = $('potBar').dataset.w; });
  };
  $('exPill').addEventListener('click', () => dashExample(!root.classList.contains('example')));
  document.querySelectorAll('[data-ex-on]').forEach(b => b.addEventListener('click', () => dashExample(true)));
  document.querySelectorAll('[data-ex-off]').forEach(b => b.addEventListener('click', () => dashExample(false)));
  /* Verify / Join or create a pool open the identity check (with the pool chooser for pools) */
  document.querySelectorAll('[data-gs]').forEach(a => a.addEventListener('click', () => setTimeout(() => {
    if (window.doshVerify) doshVerify(a.dataset.gs === 'pool' ? { pool: true } : {}); }, 350)));
  /* empty states sit exactly over the space the filled content takes, so every card keeps the demo's size */
  const ghs = [...document.querySelectorAll('.gh-em')];
  ghs.forEach(em => { const p = em.parentElement; if (getComputedStyle(p).position === 'static') p.style.position = 'relative'; });
  function placeGh() { ghs.forEach(em => { const g = em.nextElementSibling; if (!g) return;
    Object.assign(em.style, { top: g.offsetTop + 'px', left: g.offsetLeft + 'px', width: g.offsetWidth + 'px', height: g.offsetHeight + 'px' }); }); }
  window.placeGh = placeGh;
  addEventListener('resize', placeGh); addEventListener('hashchange', () => setTimeout(placeGh, 60)); addEventListener('load', placeGh);
  if (window.ResizeObserver) { const ro = new ResizeObserver(placeGh); ghs.forEach(em => em.nextElementSibling && ro.observe(em.nextElementSibling)); }
  setTimeout(placeGh, 300);
  /* the Lab note shows only on the Lab */
  const lab = () => { $('labNote').classList.toggle('on', location.hash === '#lab');
    const st = location.hash === '#settings'; root.classList.toggle('on-settings', st); if (st && root.classList.contains('example')) dashExample(false); };
  addEventListener('hashchange', lab); lab();
})();
'''
k = t.rindex('</script>'); t = t[:k] + JS + t[k:]

# ── Get started pop-up (opens on a new member's first visit; Settings › Get started opens it again) ──
POP = GS.replace('<div class="gs blank-only" id="gs">', '<div class="gs-pop" id="gsPop" aria-hidden="true"><div class="gs-scrim" data-gs-close></div><div class="gs blank-only" id="gs" role="dialog" aria-modal="true" aria-labelledby="gsTitle"><button type="button" class="gs-x" data-gs-close aria-label="Close">&times;</button>', 1)
POP = POP.replace('<b>Welcome to Dosh</b>', '<b id="gsTitle">Welcome to Dosh</b>', 1)
POP = POP.replace('<button type="button" class="gs-ex" data-ex-on>See an example of your dashboard &rarr;</button>', '<div class="gs-ft"><button type="button" class="gs-ex" data-ex-on>See an example of your dashboard &rarr;</button><button type="button" class="gs-later" data-gs-close>Maybe later</button></div>', 1)
POP += '</div>'
rep('<div id="stage">', POP + '\n<div id="stage">')
POPCSS = """
.gs-pop { position: fixed; inset: 0; z-index: 900; display: flex; align-items: center; justify-content: center; padding: 20px; opacity: 0; visibility: hidden; transition: opacity .7s ease, visibility 0s linear .7s; }
.gs-pop.on { opacity: 1; visibility: visible; transition: opacity .7s ease; }
.gs-scrim { position: absolute; inset: 0; background: rgba(4,7,12,.66); }
.gs-pop .gs { position: relative; width: 100%; max-width: 460px; max-height: calc(100vh - 40px); overflow-y: auto; min-height: 0; padding: 22px 24px 18px; background: linear-gradient(160deg, rgba(196,136,112,.18), rgba(17,24,35,0) 55%), #111823; box-shadow: 0 40px 90px -30px rgba(0,0,0,.85); transform: translateY(16px); transition: transform .7s ease; }
.gs-pop.on .gs { transform: none; }
.gs-pop .gs-hd { padding-right: 34px; margin-bottom: 14px; }
.gs-pop .gs-list { flex: none; }
.gs-pop .gs-list li { padding: 7px 0; }
.gs-x { position: absolute; top: 12px; right: 12px; width: 28px; height: 28px; border-radius: 50%; border: 1px solid var(--line); background: none; color: var(--mute); font-size: 17px; line-height: 1; cursor: pointer; transition: background .5s ease; }
.gs-x:hover { background: rgba(255,255,255,.08); }
.gs-ft { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 14px; }
.gs-ft .gs-ex { margin-top: 0; }
.gs-later { border: 0; background: none; padding: 2px 0; color: var(--mute); font: 600 12px 'Manrope', sans-serif; cursor: pointer; }
html.light .gs-pop .gs { background: linear-gradient(160deg, rgba(196,136,112,.14), rgba(255,255,255,0) 60%), #fff; box-shadow: 0 40px 90px -30px rgba(15,23,36,.45); }
html.light .gs-scrim { background: rgba(21,25,31,.36); }
html.light .gs-x:hover { background: #f2efe8; }
@media (max-width: 899px) { .gs-pop { padding: 16px; } .gs-pop .gs { min-height: 0; padding: 20px 18px 16px; } .gs-ft { flex-wrap: wrap; } }
"""
k = t.index('</style>\n</head>'); t = t[:k] + POPCSS + t[k:]
POPJS = r"""
/* Get started pop-up: opens on a new member's first visit (the server should stop showing it once
   onboarding.stepsDone = 5); closes with ×, Maybe later, Esc or a click outside; Settings › Get started reopens it */
(function () {
  const pop = $('gsPop'); if (!pop) return;
  const open = () => { pop.classList.add('on'); pop.setAttribute('aria-hidden', 'false'); };
  const close = () => { pop.classList.remove('on'); pop.setAttribute('aria-hidden', 'true'); try { sessionStorage.setItem('doshGsSeen', '1'); } catch (e) {} };
  window.doshGetStarted = open;
  pop.querySelectorAll('[data-gs-close], a[data-go], [data-ex-on]').forEach(b => b.addEventListener('click', close));
  document.querySelectorAll('[data-gs-open]').forEach(b => b.addEventListener('click', open));
  addEventListener('keydown', e => { if (e.key === 'Escape' && pop.classList.contains('on')) close(); });
  let seen = false; try { seen = sessionStorage.getItem('doshGsSeen') === '1'; } catch (e) {}
  const member = typeof IS_MEMBER !== 'undefined' && IS_MEMBER;
  if (!member && !seen && !/^#(settings|lab|heart)/.test(location.hash)) setTimeout(() => { if (!document.documentElement.classList.contains('example')) open(); }, 900);
})();
"""
k = t.rindex('</script>'); t = t[:k] + POPJS + t[k:]

# ── example mode shows the famous dev John Doe, not Dusty ──
for a, b, n in [('data-ex="Duston Archer"', 'data-ex="John Doe"', 2), ('data-ex="dustyarcher@dosh.com"', 'data-ex="johndoe@dosh.com"', 1),
                ("sub: 'All 3 accounts · Duston Archer · 09/29'", "sub: 'All 3 accounts · John Doe · 09/29'", 1),
                ("sub: 'Duston · License FSA'", "sub: 'John · License FSA'", 1), ("sub: 'Duston Archer · License FSA'", "sub: 'John Doe · License FSA'", 1),
                ("// Dusty Archer's own referrals", "// the example member's referrals", 1)]:
    rep(a, b, n)
for a in re.findall(r'data-ex="DA(?:&lt;i class=&quot;dot&quot;&gt;&lt;/i&gt;)?"', t): t = t.replace(a, a.replace('"DA', '"JD', 1))
assert 'Duston' not in t, re.findall(r'.{40}Duston.{40}', t)[:3]
open(SITE + 'dashboard-app.html', 'w').write(t)
print('ok', len(t))
