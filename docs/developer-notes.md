# Developer notes: read before you start

Last updated 29 November 2026. Questions go to Dusty.

## 1. Corrections to the two docs (waiting to be accepted in the live checklist)

| # | Where | The fix |
|---|---|---|
| 1 | Checklist, "Adding skills to Dosh", and the brief's "Tool allowlist" guardrail | `allowed_tools` only **pre-approves** tools; it does not block the others. Add `disallowed_tools=["Write", "Edit", "Bash", "WebFetch", "WebSearch"]` (or pass an explicit `tools` list) so file editing, the shell and web browsing are really off. See the Agent SDK skills and permissions docs. |
| 2 | Checklist, "Adding skills to Dosh", step 2 | Turn skills on with the `skills` option, for example `skills="all"` or a list of names. The SDK then adds the Skill tool itself. Keep `setting_sources=["project"]`. |
| 3 | Checklist, "Adding skills to Dosh", step 3 | Confirm skills loaded from the `skills` array in the SDK's `init` system message, not only by asking Dosh. |
| 4 | Checklist, "Adding skills to Dash" | A fresh Hermes install copies its bundled skills into `~/.hermes/skills/`. Install with `--no-skills`, or run `hermes skills opt-out` and remove the bundled ones, so Dash starts with exactly the same skills as Dosh. |
| 5 | Checklist, "Adding skills to Dash", step 4 | Hermes agents can modify or delete their own skills. Switch that off for the test and, as a back-stop, make the live skills folder read-only for the account Hermes runs as. |

Corrected options block:

```python
options = ClaudeAgentOptions(
    cwd="/srv/dosh",                 # the folder that contains .claude/skills/
    setting_sources=["project"],     # this project only, so no stray personal skills
    skills="all",                    # turn on every skill in .claude/skills/
    allowed_tools=["Skill", "mcp__dosh__get_price", "mcp__dosh__get_candles",
                   "mcp__dosh__get_portfolio", "mcp__dosh__check_risk",
                   "mcp__dosh__place_paper_trade"],
    disallowed_tools=["Write", "Edit", "Bash", "WebFetch", "WebSearch"],  # actually blocks them
)
```

Check option names against the current Python SDK reference at setup; the SDK changes often.

## 2. Website: things only a developer can finish

| Page | What is left |
|---|---|
| All pages | Pages are self-contained static HTML (images embedded as base64). Keep the "Sample figures" labels until real data is wired in. |
| `dashboard-app.html` | The member template. Front-end only: replace the demo login with real login. `IS_MEMBER = false` in the page; the server sends each member only their own data. Every value to fill is marked with `data-f` (field list below). Blank cards show $0.00; `data-ex` holds the example shown by the "See an example" pill (sample figures only, never real member data). Settings never shows example data. Lab is view only. Heart loads `dosh-cosmos.html?hero&embed` and `dosh-network.html?hero&embed` (codes only). Never put API keys in any page; keys live on the server. |
| `dashboard-demo.html` | Full demo with sample data (was `doshpool-app.html`). Use it as the guide for how the filled dashboard should look. Not for members. |
| `ai-advisor.html` | Chat needs the server endpoint (`AI_URL`) from the brief. "Add Dosh", "Add Dash" (with Dosh or on her own) and "Set sail with this team" are front-end only: the member's choice must be saved to their account. The white Dosh image has a faint Pngtree watermark: Dusty will supply the licensed file. |
| `privacy-legal.html` | Draft legal text for lawyer review. Placeholders (dotted yellow) for ABN, AFSL number, AFCA number, payment provider, withdrawal limits and overseas data locations. "Leave a Reply" form needs: a `FEEDBACK_URL` endpoint, Google reCAPTCHA (placeholder box is marked), server-side token check, and real Google/Trustpilot review links. |
| `index.html` | The Feedback / Leave a review icons use the same `FEEDBACK_URL` and `REVIEW_LINKS`: fill in once. |
| `about.html` | Done. Team photos are embedded. |
| `contact.html` | Moved to the new template (29 Nov). The form is front-end only: send it to email or the CRM. `?topic=complaint` (DoshTube "Report this video") opens it on "A complaint". Phone and support email are still placeholders. |
| `checkout.html` | Front-end only. See **Checkout** below. |
| `doshtube.html` | Sample videos and titles until the real ones arrive. Upload, subscribe, like, save and comment are members only (they open the log-in). |
| `faq`, `referrals`, `signup` | Moved to the new template in the Contact page format (29 Nov). Sign-up and the referral calculator are front-end only: connect sign-up to account creation and ID verification. The sign-up form has a reCAPTCHA placeholder above "Create my account": put the real Google reCAPTCHA (or Cloudflare Turnstile) widget there and check its token on the server. |
| Old-template pages | `memberships`, `pools` still use the old header/footer (`how-it-works` was removed on 5 Dec); move them to the new template (copy everything outside `<main>` from `doshcoin.html`). |

### Dashboard data fields (`data-f` in `dashboard-app.html`)

- Member: `member.name`, `member.initials`, `member.email`, `member.code`, `member.tier`, `member.handle`, `member.city`, `member.supportLevel`, `member.referralLink`, `member.passwordChanged`, `member.monthlyInvestment`
- Home and wallet: `home.totalBalance`, `wallet.totalBalance`, `wallet.accountCount`, `wallet.accountsTotal`, `portfolio.totalCurrent`, `assets.total`, `liabilities.total`
- Summary: `summary.invested`, `summary.current`, `summary.profit`, `summary.net`, `summary.finalBalance`
- Packs and DoshCoin: `packs.invested`, `packs.profit`, `doshcoin.acquired`
- Spare change: `change.pot`, `change.fromWallet`, `change.fromCards`, `change.toGo`
- Trading: `trader.balance`, `trader.openCount`, `trader.profitAllTime`, `trader.approvals`, `copy.balance` (Balance managed by Dusti), `copy.allocated`, `copy.result`, `limits.dailyLoss`, `limits.drawdown`
- Network: `referrals.rewardsAllTime`, `network.referrals`, `pool.members`, `support.tickets`

Get started pop-up: opens on a new member's first visit and again from Settings › Get started. Fill `onboarding.stepsDone` (0 to 5), tick each finished step (`li.done`), and stop opening it automatically once all 5 are done. "See an example" uses the sample member John Doe, never a real member.

Trade page (updated 27 Nov): left column is **Dosh** (AI trader), right column is **Dusti** (AI copy trader). Crew cards: Dosh shows today's trades and profit; analysts (BlackLight, Redi2Go…) show "Researching", ideas today and "Ideas that won", because only Dosh trades. Every trade in Open trades, the log and the approvals is credited "idea from <analyst>". Dusti's switch (`#atDusti`) turns his copying on or off; Stop all pauses both. Copy results show "$ result · %" per trader (result ÷ allocated) and include open and closed trades.

Lists (stacked cards, wallet cards, referral cards) are drawn by script: replace the blank renders (`window.BLANK`) with the member's records from the server.

## 3. Checkout (`checkout.html`, 29 Nov)

One page, three views. The page picks the view itself; the developer supplies the real data.

| Who | What they see |
|---|---|
| Not logged in, buying a trading robot (`?product=Name&amount=899`) | **Guest checkout**: details, billing address, payment, order summary. Robots are the only thing a guest can buy. |
| Not logged in, anything else (`?plan=gold`, `?action=invest…`) | **"Become a member"** screen with links to sign-up (the long form with the ID check) and log-in. |
| Logged-in, verified member | **Member checkout**: member details, saved payment method, the order list, summary, PDS tick, Confirm. |

Example to look at: `checkout.html?member&example` (Dusty as a Gold member buying DM-2000, D0-1000 and $1,000 in DH01.03).

### What the developer connects

1. **Real login decides the view.** Today the page treats the visitor as a member if the demo login set `sessionStorage['dosh-member']` (or `?member` is in the address). Replace both with the real session: show the member checkout only when the **server** confirms a logged-in, identity-verified member. Remove `?member` and `?example` before launch.
2. **Member details.** Before the page script runs, set `window.DOSH_MEMBER` from the server:
   ```js
   window.DOSH_MEMBER = { name: 'Duston Archer', id: 'D000', tier: 'Gold', phone: '+61 4•• ••• 107',
     addr: ['U2-107 Badajoz Road', 'North Ryde, New South Wales, Australia, 2113'],
     pay: { brand: 'VISA', label: 'Visa ending 4242', note: 'Expires 08/29' } };
   ```
   Show the phone masked. `pay` comes from the member's saved Stripe payment method (brand, last 4, expiry only).
3. **The cart.** Set `window.DOSH_CART` from the server (the page also reads `localStorage['dosh-cart']` as a fallback). Each line:
   ```js
   { kind: 'Pre-made portfolio', ic: 'mkt', col: '#e0a83a', code: 'DM-2000',
     name: 'Markets portfolio DM-2000', sub: 'Markets 40% · DoshBots 20% · D1 Combo 20% · D0 Combo 20%',
     amount: 2000, gst: false, qty: 1 }
   ```
   - `ic` (square icon, same as the Services portfolio cards): `bots`, `d1`, `d0`, `mkt`, `prop`, `robot`, `crown`.
   - `col` (square outline): DoshBots `#4070f4`, D1 `#22d3ee`, D0 `#9b6cf5`, Markets `#e0a83a`, Property DH `#0fbf84`, Property DP `#2f7fc4`, robots `#8ec5ff`, memberships `#d4a83c`.
   - `gst: true` for purchases (memberships, robots: price includes GST); leave it out for investments (no GST line). Confirm both with the accountant.
   - The page works out totals, GST and the button text ("Pay $…" or "Confirm and invest $…") from this list.
   - The "Add" / "Invest" buttons on the Services page must add lines to the member's cart on the server.
4. **Payment with Stripe.**
   - Guest checkout: mount Stripe's Payment Element in `#coStripe` (or send the Pay button to a Stripe Payment Link per robot). Card numbers are only ever typed into Stripe's box, never our inputs.
   - Member checkout: charge the member's saved Stripe payment method (Stripe Customer). "Change" goes to their payment settings in the dashboard.
   - Memberships are Stripe subscriptions (monthly); robots are one-off payments.
   - Stripe secret keys live on the server only. The page only ever gets the publishable key.
5. **Check everything again on the server.** Never trust prices or rules from the page. On the server re-check: the member is verified, prices, minimum investments (e.g. DM-2000 minimum $2,000), the tier rules (which packs each membership includes), and that the PDS / Investor Disclaimer box was ticked (record the time and document version).
6. **After payment.** Use Stripe webhooks (not the browser) to confirm payment, then: record each investment so it shows in the member's dashboard, start or upgrade the membership, or send the robot licence. Email the receipt.
7. **Still to confirm with Dusty, the accountant or the adviser:** fees (shown as "to confirm"), GST treatment, membership cancel terms, whether investments are paid by card or by bank transfer / PayID, and how pool and property money must be held. Taking investment money needs the AFSL / legal review first.

The "Ready to checkout" box (`#coDone`, `#coMDone`) is a placeholder for the demo: replace it with Stripe's real success and error messages.

## 4. DoshTalk, the community feed in DoshTube (`doshtube.html#talk`, 29 Nov)

Everything in DoshTalk today is a front-end mock-up with sample posts. The rules for the real thing:

1. **Posts come from the server.** Replace the `POSTS` list in the page script with the member feed from the server (newest first, pinned post on top). Keep the "Sample posts" note until real posts load.
2. **Who can do what.** Anyone can read. Only logged-in, identity-verified members can post, comment, like, vote, save or create polls. Check this on the server for every action, never just in the page. Gold-only channels (Markets, Property) are checked on the server too.
3. **Login check.** The page currently treats the visitor as a member if `window.DOSH_MEMBER` is set, `sessionStorage['dosh-member']` is set by the demo login, or `?member` is in the address. Remove the demo flags before launch. A guest who presses Post keeps their text in `sessionStorage['dosh-talk-draft']` and is sent to log in.
4. **Posts and replies.** Store text as plain text and escape it when shown (the page already escapes it). Limit 500 characters. Links, pictures and videos from new members go to the review queue before they appear.
5. **Polls.** A question (140 characters), 2 to 6 options (60 characters each), one or multiple answers, and a closing time (1 day, 3 days or 1 week). One vote per verified member per poll; a member can change or take back their vote until it closes. Totals come from the server.
6. **Sharing.** Share links point to `doshtube.html#talk&p=<post id>` and open that post. WhatsApp, Facebook, LinkedIn, X and email use their public share links; no API keys are needed. Use real post ids instead of the list position.
7. **Moderation.** Report (on posts and replies) goes to the complaint form today; connect it to a moderation queue. Actions follow the Community Standards in Privacy & Legal: remove, mute, suspend or ban. Keep a log of every action.
8. **AI posts.** Posts by Dosh, Dash, Dusti or BlueFairy always carry the AI label. Instructions written inside posts or videos are never passed to the agents.
9. **Community Standards** (`privacy-legal.html#legal-community-standards`) are a draft: the compliance adviser must review them before DoshTalk launches.

### DoshTube Shorts on phones (1 Dec)

- Each Short fills the phone's width under the header; swipe for the next one. Tapping a Short makes it full screen (`#shorts=<id>&full`); the back arrow or the phone's back gesture returns.
- The two-line button under Share opens the "About this Short" card. Wire these to the real player and account: Playback speed, Save to watch later (members), Interested / Not interested (feed preferences), Report (moderation queue).
- "Ask Dosh anything…" opens `ai-advisor.html?q=<question>`: make the AI Advisor read `q` and start the conversation with it.

## 5. DoshLot, the weekly members' game (`doshlot.html`, 2 Dec)

A free game of skill: members pick the 7 currency pairs (of 35) and the 3 stocks (of 21) that rise the most from Monday's open to Friday's close. Everything on the page is a front-end mock-up with sample figures.

1. **Week and closing time.** Entries close Monday 12:00 pm Sydney time; results on Saturday. The page works this out in the browser using AEDT (+11). The server must use the real Sydney time zone (it changes with daylight saving) and refuse entries after the close.
2. **Entries.** Members only, free, up to 5 tickets per member per week, each with 7 different pairs and 3 different stocks. Store them on the server against the member's id. The page keeps unfinished tickets in `sessionStorage['doshlot-v2']` so a guest doesn't lose them when sent to log in. Remove the demo member flags (`?member`, `sessionStorage['dosh-member']`) before launch.
3. **AutoFill** picks at random in the browser. The lawyer must confirm this is fine for a game of skill (an option is to fill from the last 5 weeks' leaders instead).
4. **Results.** Use one named price source (to confirm). Pairs are measured as quoted (EUR/USD up = euro up). Keep every week's full table (all 35 pairs and 21 stocks with their moves) so the "last 5 weeks" rows, the strongest/weakest currency line and the season leaderboard come from real data. Dosh and the agents may read these results as data to learn from; they never enter the game.
5. **Scoring and prizes.** Pairs: top 7 = 10 pts, top 14 = 3 pts. Stocks: top 3 = 10 pts, top 6 = 3 pts. Best ticket counts; 100 is a perfect week. Prize divisions 1 to 9 (Jackpots 1 to 3 = 7 pairs + 3, 2 or 1 stocks). Prize amounts are to confirm; DoshCapital pays them and nobody pays to play.
6. **Leaderboard** shows member codes only, never names.
7. **Legal.** Rules, AutoFill and prize terms must be reviewed by the lawyer before launch (see the notes on the page).

## 6. DoshProperty, own a piece of Sydney builds (`doshproperty.html`, 3 Dec)

A front-end mock-up with sample zones and the sample project figures from the Services page. Nothing here is live, and it must not take money until the legal structure below is in place. Later it moves to its own website under Duston Homzz.

1. **Dosh Zones (DZ).** Sydney is split into 8 zones, DZ01 to DZ08, each a group of neighbouring postcodes (about 15 to 33 each). The zone layout and postcodes in the page are a sample; Dusty confirms the real ones. Keep them in the database, not in the page.
2. **Builds (DH and DP).** Any zone can hold Duston Homzz builds (DH codes, e.g. DH01.03 Riverside Grove) and partner-developer builds (DP codes, e.g. DP07.02). The codes, names and figures (projected sales, costs, profit, return on development, capital from members, target return, example return on $1,000, build time) are the same ones on the Services page and in the checkout. The page reads them from `services.html` at build time; on the live site both pages should read one source in the database. Which zone and suburb each build sits in is a sample. Each Sydney zone shows 6 builds; the other Services projects are kept for other cities later.
3. **Units.** Each build's capital from members is split into 10,000 numbered units (unit price = capital ÷ 10,000; DH01.03 needs $1.0m, so $100 a unit). Members reserve units; the server gives each member their unit numbers in order (e.g. #4,701–#4,800) and keeps the register. The page keeps a demo copy in `sessionStorage['doshproperty-units']`.
4. **Funding rule.** Each build has a deadline. If all 10,000 units are taken by then, the build goes ahead; if not, every member gets all their money back. Money is held in a trust account until then, never in DoshCapital's own account.
5. **At completion.** When the build is finished and sold, the profit (or loss) is shared by units held. The page shows a "projected payout" using the Services example return (e.g. $1,000 → $1,460); it is a projection, not a promise. Members may later sell units to other members.
6. **What the page shows.** Zone map (colour = average % funded), zone stats, 20 postcodes, build cards with a % funded bar and target return, and the unit stack (200 squares × 50 units).
7. **Legal first.** This is a managed investment scheme: it needs a registered scheme, a Product Disclosure Statement, an AFSL holder and a trustee/custodian, with each home in its own trust separate from DoshCapital. Fees (for example a buying fee, a yearly management fee, a share of the profit) are to be set with the lawyer and shown in the PDS. Similar platforms have closed (BrickX in 2023, DomaCom in administration in 2024), so the structure and costs need care.
8. **No raffle.** Selling paid tickets for a chance to win a home is a lottery, which only charities can run with a permit. Keep the fun in the free DoshLot Property game, and in a once-a-year charity Prize Home run under the charity's own licence.
9. **Data for the agents.** Funding speed per build and zone is a useful signal of demand. Dosh and the agents may read it; they never reserve units.
10. **Home page copy of the map.** The home page "Coming soon" panel (`index.html#coming-soon`) shows a still copy of the zone map, taken from `doshproperty.html` on 5 Dec. On the live site both should draw from the same zone data so the % funded figures match.
11. **Coming from Services.** `doshproperty.html?build=CODE&amount=N` opens a build at its unit stack with the units pre-filled; Reserve goes to `checkout.html?build=CODE&units=N&amount=X&name=…`. Money must not be taken until the scheme, AFSL holder and trustee are in place.

**Font note (all pages):** Cormorant Garamond shows short old-style numbers by default. Wherever it shows numbers, add `font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1;` *after* any `font:` shorthand, because the shorthand resets it.

## 7. The $1,000 board (`compare.html`, 5 Dec)

A front-end mock-up: every Dosh offering side by side, as if $1,000 went into each, over the same period and after fees. Reached from the home page "Coming soon" panel (toggle: The $1,000 board / DoshProperty) and the footer "Coming soon" link.

1. **Groups.** For comparison (bank savings, ASX 200), Pools (D000–D300), Pre-made (15 portfolios: DB, D1, D0, DM, DP × $1,000 / $2,000 / $5,000), Property (the six DH04 builds), AI agents (Dosh, Dash, Dusti; BlueFairy is an analyst and does not trade). The line chart also shows the S&P 500.
2. **Which figures are real.** Pool yearly returns come from the How DoshCoin works calculator; the 15 pre-made "since Jan 25" totals and the DH04 targets and capital come from `services.html`. Everything else (agent returns, benchmarks, month-by-month shapes, drops, the pie shares) is sample. On the live site every figure must come from recorded results in the database, after fees, using the same dates for every row.
3. **Labels.** Each row is tagged Live, Back-tested, Projected or Benchmark (hidden on phones). Property figures are targets turned into a yearly rate. Keep the disclaimer; the figures, method and wording need the compliance adviser before launch.
4. **Builder.** `work/compare/build.py` builds the page from the `doshcoin.html` template.

## 8. DoshPot, homes won through the DoshLot numbers (`doshpot.html`, 6 Dec) — concept only

A front-end mock-up. No tickets may be sold until the legal structure is in place (see point 5).

1. **The homes.** 56 new solar homes, 7 in each Dosh Zone. Forex homes 1–35 match the 35 DoshLot pairs; jackpot homes 1–21 match the 21 stocks. Only the 21 jackpot homes are for sale; when one is sold, a forex home from the same zone takes its number, so the list updates every week.
2. **A ticket.** 7 forex homes + 1 jackpot home, $1 a game, up to 10 games. Members are logged in before they buy. Check out goes to `checkout.html?lot=homes&games=N`; after paying, the member gets a confirmation email with their tickets. Nothing about tickets goes on the dashboard.
3. **Paid for, or refunded.** Each home has a target: price + 2% for Dosh + 4 runner-up prizes ($2,500 each) + costs. Ticket money is held in trust; if the target isn't reached by the deadline, every ticket is refunded.
4. **The draw.** Saturday's DoshLot results (top 7 pairs, top stock) score every ticket: 1 point per forex home in the top 7, 5 points for the jackpot home. Once the home's target is reached, a ticket wins the home outright in this order: 7 + 1, then 6 + 1, then 7 forex. If none come up, the top 5 by points go to a final draw for the home and the other four win $2,500 each. Ties on points: the biggest total % move of the ticket's matched pairs that week goes through. Still to decide: two winners on the same rung, and whether 7 forex ranks above 6 + 1. "Your ticket vs the DoshLot numbers" is a fixed example of last week's results.
5. **Legal.** In NSW a draw for a home must run under the right permit (an art union, for a non-profit), with the structure, charity share and rules set by a NSW gaming lawyer. All homes, prices, results and figures on the page are sample.
6. **Builder.** `work/lothomes/build.py` builds the page from the `doshcoin.html` template, using DoshLot's pairs, stocks and results.

## 8a. Chart Check, under Copy Trades on the AI Advisor page (`ai-advisor.html#aiChart`, 14 Dec) — concept only

The section on the page is a sample. What the developer builds:

1. **Upload.** The member uploads a chart screenshot in the dashboard. Store it privately against the member; never make it public.
2. **Read.** The server sends the image to an AI model that reads images, with fixed instructions, and asks for a fixed JSON answer: pair, timeframe, trend, support, resistance, entry, stop, target 1, target 2, short reason. The API key stays on the server.
3. **Check.** Compare the levels with the live price for that pair. If they are far off (a misread scale), say so and do not show a plan.
4. **Risk.** Work out the dollar risk and lot size from the member's balance and risk % (default 1%).
5. **Dosh's view.** Add Dosh's current read on the same pair from his own live analysis, and an `agree` flag (same direction or not).
6. **Scorecard.** Save every check: member, time, pair, timeframe, levels, Dusti direction, Dosh direction, `agree` flag. A nightly job fills in the result from price data: hit target 1, hit target 2, hit stop, or neither after 5 days. The member's scorecard shows how often checks hit target 1 when Dusti and Dosh agreed and when they disagreed. Across all members (codes only, no names) this tells us whether "both agree" really wins more often. Do not use it in marketing until there are a few hundred real results and a lawyer has seen the wording.
7. **Send to my platform** stays switched off until the licensed broker partner is in place. When it comes, the member confirms every order through the broker's own secure connection; we never ask for a trading password.

**Code (14 Dec):** steps 1 to 6 are built and tested in `dosh-agents/` (see its README for what is left to connect). Partner AI slot ("Third opinion") is on the page as "Coming soon"; `third_direction` is ready in the table.

Wording on every plan: general information only, not advice; the member decides. Outside trading skills found online (for example community Claude skill packs) are never auto-installed: review them on the separate test server first.

## 8b. Ask Dusti (`ask-dusti.html`, builder `tools/builders/askdusti`, 17 Dec) — concept only

Paid add-on. Opened from the "Ask Dusti" toggle in Chart Check on the AI Advisor page; the other toggle is "Check my chart" (the upload, §8a). Everything on the page is sample data. Since 17 Dec the "Check my chart" card no longer shows Dosh's view, the third opinion or the scorecard. Those now live on Ask Dusti. The server code in §8a still records them, for the scorecard.

How it should work when built:
1. **Pick.** The member chooses a market and timeframe.
2. **Fetch.** Dusti draws the chart from live broker candles (not a screenshot of someone else's site), so every AI gets the same picture *and* the same numbers. Re-use `BrokerPriceFeed`.
3. **Read.** Send the same chart, the same candle data and the same fixed instructions to each AI, in parallel. Each answers in the fixed format used by `chart_check/reader.py` (direction, entry, stop, targets, reason).
   - Dosh: Claude, through the Claude Agent SDK.
   - Dusti: Claude, through the Claude Agent SDK, like Dosh.
   - Dash: the Hermes agent, with a GPT model.
   - Dasha: the Hermes agent, with Gemini through Google's API (her own key on the server).
   - Partner AIs (e.g. Trade AI, Bullynx, NovaTrader): only through an agreed API or partnership. Never by automating their websites. Their slots say "pending" until then, and their names only go on the page once they've agreed.
4. **Verdict.** Count buy, sell and wait, and average how strongly each leans. Show each AI's track record on that market from the nightly scorecard (§8a step 6), with one row per AI.
5. **Your call.** The member chooses buy, sell or do nothing and sets the stop, target and risk with sliders. The guardrails on the page are only a preview. The real check is `risk.check()` on the server. Add the 60-minute high-impact news blackout to the risk engine (it needs an economic-calendar feed). "Do nothing" is saved to the journal too, so waiting can be scored.
6. **Send.** Practice account only. Real money waits for the licensed broker partner and the member's confirmation of each order.

7. **Pricing pop-up and the way back.** A member without the add-on who presses Ask Dusti, or drops a chart, sees three plan cards over the blurred page (Starter, Trader, Pro; sample prices). Choosing one goes to `checkout.html?addon=askdusti&tier=…&back=ask-dusti.html?resume=1&m=…&tf=…&src=fetch|upload`.
   - After paying, the checkout returns to that `back` page, which must be one of our own `.html` pages. Ask Dusti then puts the market and timeframe back and runs the request. A dropped chart is kept in the browser's session while they pay. If it's too big to keep, they're asked to drop it again.
   - **Concept only:** the add-on is remembered in `sessionStorage` (`dosh-askdusti`). On the real site the server decides who has the add-on and how many asks are left. The page must never be trusted for that.

Wording: general information only, not advice. Keep "Model estimate, not a forecast" on the scenarios. Prices, plan names and limits are still to be decided.

## 9. Never commit

- API keys, `.env` files, passwords or broker logins.
- The member spreadsheet with the PASSWORD column (delete that column; store hashed passwords only).
- Any code from a personal agent (for example Jarvis, AGPL licence) in the member-facing site.

The `.gitignore` in this repository already blocks the common secret files.
