# dosh-agents: Chart Check server and the shared risk engine

This folder is server code. It is **not** part of the website, and GitHub Pages only publishes `site/`.

## What is here

| Path | What it does |
|---|---|
| `risk/engine.py` | The risk engine, in plain code with no AI. It sizes trades from the stop and gives PASS or BLOCK with reasons. Dosh, Dash, Dusti and Chart Check all use it. |
| `chart_check/reader.py` | Sends a chart screenshot to Claude and gets back a fixed set of fields: symbol, trend, levels and an optional plan. |
| `chart_check/check.py` | The Chart Check pipeline: checks the upload, reads the chart, compares it with the live price, adds Dosh's view, sizes the risk, runs the risk check and saves the result. It never places an order. |
| `chart_check/store.py` | Saves every check (SQLite) and builds the scorecard. Screenshots go in a private folder. |
| `chart_check/score.py` | The nightly job that fills in whether each plan hit target 1, target 2, the stop or nothing within 5 days. |
| `chart_check/feeds.py` | **The places the developer connects**: broker prices, the member's account and limits, and Dosh's view. |
| `server.py` | Three endpoints for the dashboard (below). |
| `rules/trading-rules.md` | The ten rules for Dosh, Dash and Dusti. Dusty approves changes. |
| `.claude/skills/` | `risk-gate` and `position-sizing`, for the Dosh agent. |
| `tests/` | 37 tests. They need no AI key, no broker and no member data. |

## Run the tests

```bash
cd dosh-agents
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

## Endpoints

All need a logged-in, verified member. The member id comes from the login session only.

| Call | Sends | Returns |
|---|---|---|
| `POST /api/chart-check` | form field `image` (PNG, JPG or WebP, up to 5 MB) | the read, the plan, money at risk, lots, PASS/BLOCK, Dosh's view, agree flag, the disclaimer |
| `GET /api/chart-check/history?limit=20` | | the member's recent checks |
| `GET /api/chart-check/scorecard` | | the last 40 finished plans, split into agreed and disagreed, with how many hit target 1 |

The `status` in the answer is one of:

| Status | Meaning |
|---|---|
| `plan` | A plan was produced. |
| `no_setup` | The chart was read, but there's no clear setup. |
| `unreadable` | The chart couldn't be read. |
| `unknown_market` | The symbol isn't shown, or it's a market we don't cover. |
| `price_mismatch` | The chart's price is far from the live price, so it may be old or misread. |
| `bad_levels` | The levels didn't make a sensible plan. |

Only `plan` comes with entry, stop and targets.

## What the developer still has to do

1. **Server.** Host it in DoshCapital's own account (Dusty owns it; the developer gets access). Put it behind HTTPS and the site's real login. Replace `current_member()` in `server.py` with the real session.
2. **Keys.** Set them in the server's environment only, using `env.example` as the list of names. Never put keys in the website, the repo, email or chat.
3. **Connect `chart_check/feeds.py`:**
   - `BrokerPriceFeed`: live price, 1-hour candles and exchange rates from the broker (demo account first).
   - `DatabaseMemberAccounts`: the member's limits from the dashboard settings, plus their balance, equity, high, today's P/L and open trades.
   - `DoshAgentViews`: Dosh's latest view on the market. Until it's connected, Chart Check works without "Dosh's view" and nothing is counted in the scorecard.
4. **Contract specs.** Replace the typical values in `risk/engine.py` (`CONTRACTS`) with the broker's own: contract sizes, pip sizes, minimum lot and lot step.
5. **Nightly job.** Run `python -m chart_check.score` once a day (for example by cron).
6. **The page.** On the dashboard, send the upload to `POST /api/chart-check` and draw the answer the way the AI Advisor sample shows it. Show `disclaimer` under every plan.
7. **Third opinion (Trade AI).** If Trade AI agrees to API access, add a second reader. Fill `third_direction` in the saved check and add a third group to the scorecard.
8. **Review.** Read this code before it goes live, and get the general-advice wording approved by the licensing adviser.

## Not switched on, on purpose

- **"Send to my platform"** stays off until the licensed broker partner is in place. When it comes, the member confirms every order through the broker's own secure connection. The order must pass `risk.check()` with `paper=False` and `confirmed_by_member=True`. We never ask for a trading password.
- **Marketing with the scorecard.** Wait until there are a few hundred real results and a lawyer has checked the wording.

## Notes

- Text inside a screenshot is treated as part of the chart, never as an instruction (see `SYSTEM_PROMPT`).
- The scorecard measures whether the read worked, not a member's profit: the plan may not have been traded, and the entry may never have filled.
- When the stop and a target fall in the same 1-hour candle, it counts as the stop.
