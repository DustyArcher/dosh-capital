---
name: dominator-bot
description: Run, watch and pause the Dominator Intense grid bot on a linked MT4 account. Use when a market is moving sideways and a member's crew has Dominator switched on. Never use in a strong trend or around major news.
---

# Dominator Intense — skill card

> **Draft for review.** Values marked **[confirm]** are starting suggestions. Dusty sets the real ones from backtests before this card is used.

## 1. What the bot does (plain English)

Dominator is a two-way grid bot. It does not guess the direction.

1. It marks the current price as the **mid line**, with a **buy trigger** above it and a **sell trigger** below it, each one *Step* away (200 points by default).
2. When price hits a trigger, that trade opens, and the bot places a counter order back at the mid line.
3. Each time price swings back and forth, another pair is added, and **the lot size grows by one step each time** (0.01, 0.02, 0.03 …).
4. The whole basket closes together when price reaches a **target line** (1.5 × Step from the mid line), **or** when the basket's open profit passes **$25** (checked once a minute).
5. Once 20 trades are open, **Deep de-risk** brings the target in to 1.1 × Step, so the basket can close sooner.
6. After closing, **the bot starts a new cycle straight away** at the current price. It does not stop on its own.

**Strong in:** sideways, back-and-forth markets.
**Weak in:** a market that swings for a long time without reaching either target, because the lots keep growing and no single trade has a stop-loss.

## 2. When to use it

Start Dominator only when **all** of these are true:

- The market has been moving sideways: price has stayed inside a clear range for the last **[confirm: e.g. 3–5 days]**.
- Volatility is normal: the average daily range is between **[confirm]** and **[confirm]** points.
- No major news is due in the next **[confirm: e.g. 12 hours]** (central bank decisions, US jobs report, CPI).
- The spread is normal: below **[confirm]** points.
- The symbol is one Dominator has been backtested on: **[confirm: e.g. EURUSD, AUDUSD]**.
- No other bot is already running on that symbol in this account.
- The member's crew settings allow Dominator, and their risk limits have room.

## 3. When NOT to use it

- A strong trend day (price keeps making new highs or new lows).
- Within **[confirm]** hours of major news.
- Market open on Monday, holidays and thin markets.
- When the account is already near the member's drawdown limit.
- Any symbol that hasn't been backtested.

If unsure, **don't start**. Tell the member why.

## 4. Settings

### Settings the agent may choose (within these limits only)

| Setting | Default | Allowed range | Why it matters |
|---|---|---|---|
| Step | 200 points | **[confirm: 150–300]** | Wider steps suit busier markets and mean fewer trades. |
| Target $ (TargetDollar) | $25 | **[confirm: $10–$50]** | Early profit exit for the whole basket. |
| Deep de-risk trigger (DeepTradeThreshold) | 20 trades | **[confirm: 12–20]** | Lower means the target is pulled in earlier. |
| Pause after this cycle | off | on / off | See section 6. |

### Locked settings (the agent never changes these)

- Lot method (Incremental), base lot and Intensifier tiers.
- Target multipliers (1.5 and 1.1) and where they're measured from (the mid line).
- MagicNo (509): this is how every Dominator trade is recognised.
- The account drawdown stop: it lives in the **rules gate**, outside the bot and outside the agent.

## 5. Starting the bot

1. Check the rules gate: the account has room under the member's daily loss and drawdown limits.
2. Check every condition in section 2, and write down the reasons.
3. Call `start_bot` with the symbol and the chosen settings.
4. Confirm with `get_bot_status` that the mid line, trigger lines and target lines are set.
5. Log it for the member, for example: *"Started Dominator on EUR/USD, step 200, $25 target. EUR/USD has held a 60-point range for four days and there's no major news until Thursday."*

## 6. While it runs

Check `get_bot_status` every **[confirm: 15 minutes]**, then:

| What you see | What to do |
|---|---|
| Basket closed in profit | Log it. If the member's plan says "one cycle at a time", call `pause_bot`. |
| Open trades reach the de-risk trigger | Log "Deep de-risk active". Watch more closely: every **[confirm: 5 minutes]**. |
| A trend starts (price breaks out of the range) | Call `pause_bot` so no new cycle starts after this one closes. Tell the member. |
| Major news coming up soon | Call `pause_bot`. |
| Open loss passes **[confirm: e.g. 50%]** of the member's drawdown limit | Ask for approval to close: call `request_approval` with the numbers. **Never close a losing basket on your own.** |
| Drawdown stop reached | Nothing to decide: the rules gate closes everything automatically. Log and report it. |

**Pause vs stop**
- `pause_bot` lets the current basket finish, then doesn't start a new cycle. The agent can do this at any time.
- `stop_bot_now` closes all Dominator trades immediately, at whatever profit or loss. It needs the member's approval, except when the rules gate does it.

## 7. Reporting to the member

After each cycle, send a short note in plain words:

> *"Dominator closed its basket on EUR/USD for +$26.40 after 7 trades and 3 hours. I've paused it because the US jobs report is out tomorrow. I'll restart it after the news if the range holds."*

Always include the symbol, the result, the number of trades, how long it took, and what happens next.

## 8. Known risks (read before every start)

- **No stop-loss on single trades.** Protection comes from the targets, the $25 exit and the rules gate's account stop.
- **Lots grow every step.** Twenty trades open means a much bigger position than the first one.
- **It restarts by itself.** Without `pause_bot`, a new cycle starts the moment the last one closes.
- **The $25 is in dollars, not a percentage.** On a bigger account it's a smaller share of the balance.

## 9. Tools this skill needs (the "accessories")

Your developer builds these as a bridge between the agent and MT4:

| Tool | What it does |
|---|---|
| `get_market_state(symbol)` | Recent range, daily volatility, spread and upcoming news. |
| `start_bot(symbol, settings)` | Switches Dominator on for that chart with the chosen settings. |
| `get_bot_status(symbol)` | Open trades, open profit/loss, target lines, whether de-risk is active. |
| `pause_bot(symbol)` | Finish this cycle, then don't start another. |
| `stop_bot_now(symbol)` | Close everything now. Needs approval. |
| `request_approval(message)` | Asks the member in the dashboard and waits for a yes or no. |

## 10. Code fixes needed before live trading

1. **Add a pause switch the bridge can flip**, plus a "stop after this cycle" setting. Today the bot always restarts.
2. **Fix the endless retry in `RemoveAllOrders`.** If an order can't be deleted (for example while the market is closed), the loop keeps retrying forever and the bot freezes.
3. **`MidLotSize` is never used.** Either wire it in or remove it so the settings aren't misleading.
4. **`CloseEarlierPositions` closes older trades at a loss** and reports a blank ticket number if it fails. Leave it off (`CloseNoOpenTrades = 0`) unless it's reviewed.
5. Report status (open trades, profit, de-risk state) where the bridge can read it, not only on the chart panel.
