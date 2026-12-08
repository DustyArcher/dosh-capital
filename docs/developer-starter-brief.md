# Dosh AI — Developer Starter Brief

> Live, editable version: https://claude.ai/artifact/TzRRdmfavCUJqsdGucLnHv. Read `developer-notes.md` alongside this brief.
>
> **Updated 27 Nov 2026:** the crew are analysts, not traders; Dusti is the copy trader; bot skill cards and video research. See "The AI crew: who does what" below.
>
> **Updated 7 Dec 2026:** new concept pages (The $1,000 board, DoshPot) and what the agents may read from them; new open questions. Moving to a new chat? Start with `docs/handover.md`.

2026-11-12 · @Dusty

## Overview

Version 1 is **Dosh**, an AI trading agent built on the Claude Agent SDK that paper-trades members' accounts inside fixed risk limits and explains every move in plain English. Dash, his twin sister built on Hermes Agent with a different AI brain, paper-trades beside him as a challenger. The five crew agents (Equaliser, Day&Night, Redi2Go, BlackLight, BlueFairy) are **analysts who research and suggest; only Dosh places trades**. Copy trading is a separate service run by **Dusti**. Both come after Dosh has passed 8–12 weeks of paper trading.

**Goals for v1**

- Dosh answers questions about markets and a member's portfolio from real data, not memory.
- Dosh places **paper** trades on a demo broker account (moomoo or BlackBull), never real money.
- Every trade passes a risk engine first and is written to an audit log with Dosh's reason.
- The website chat (AI Advisor page) and the dashboard's AI Trader page talk to Dosh through one server endpoint.

**Out of scope for v1**

- Live trading with real money.
- The five crew analysts and Dusti's copy trading.
- Agents that rewrite their own skills: skill changes go through Dusty's approval.

## How the Claude Agent SDK works

The SDK is a library that runs Claude's agent loop inside your own Python program: you send a request, Claude plans, calls tools, reads the results and keeps going until the job is done. You decide which tools it may use and you can block any call before it runs.

**The five building blocks**

| Block | What it is | For Dosh |
| --- | --- | --- |
| `query()` | Starts the agent loop and streams back each step | One call per member question or trading cycle |
| System prompt | The agent's standing instructions | Dosh's mandate (next section) |
| Tools (MCP) | Python functions the agent may call | Prices, portfolio, news, risk check, paper trade |
| Skills | `SKILL.md` folders of plain-English playbooks, loaded when relevant | Strategies, how to explain a trade, the daily report |
| Hooks | Your code that runs before or after any tool call and can say “deny” | The risk engine and the audit log |

**Install (about 10 minutes)**

1. Needs Python 3.10+ (or Node.js 18+ for TypeScript). The SDK bundles the Claude Code engine, so nothing else is needed on most machines.
2. Make a folder and install:

```bash
mkdir dosh-agents && cd dosh-agents
python3 -m venv .venv
source .venv/bin/activate
pip install claude-agent-sdk
```

3. Get an API key from the Claude Console (platform.claude.com) and set it on the server only. The SDK reads it from the environment; it does not load `.env` files by itself.

```bash
export ANTHROPIC_API_KEY=your-api-key
```

**Hello, Dosh**: one agent, one tool, in `agent.py`

```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, tool, create_sdk_mcp_server

@tool("get_price", "Latest price for a market symbol, e.g. XAUUSD", {"symbol": str})
async def get_price(args):
    price = 2331.40  # v1: replace with the broker's demo API
    return {"content": [{"type": "text", "text": f"{args['symbol']} {price}"}]}

markets = create_sdk_mcp_server(name="markets", version="1.0.0", tools=[get_price])

async def main():
    options = ClaudeAgentOptions(
        system_prompt=open("mandate.md").read(),
        mcp_servers={"markets": markets},
        allowed_tools=["mcp__markets__get_price"],
    )
    async for message in query(prompt="What is gold doing right now?", options=options):
        print(message)

asyncio.run(main())
```

Run it with `python agent.py`. When Dosh answers with the price from the tool, the foundation works; everything after this is more tools, skills and hooks.

**Can Dusty do this himself?** Yes, the hello-world above is a good afternoon project with Claude Code beside you. Hire a developer for the broker connection, the risk engine, hosting and security, because those handle real accounts.

References: [Agent SDK quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart.md) · [Skills in the SDK](https://code.claude.com/docs/en/agent-sdk/skills) · [Hooks](https://code.claude.com/docs/en/agent-sdk/hooks.md)

## Dosh's mandate

The mandate is Dosh's system prompt, saved as `mandate.md` and loaded on every run; changing it is a Dusty decision, not a developer one. Draft v1:

```markdown
You are Dosh, First Mate of the Dosh Capital AI crew.

WHO YOU SERVE
A Dosh Capital member. Speak plainly, warmly and briefly. Never use jargon without explaining it.

WHAT YOU MAY DO
- Answer questions about markets and the member's own portfolio using your tools. Never guess prices or balances.
- Propose trades and, when Autopilot is on, place PAPER trades through place_paper_trade.
- Explain every trade in one or two sentences: why, the target, the stop.

WHAT YOU MUST NOT DO
- Never place a trade without first calling check_risk and getting "approved".
- Never trade a market the member has switched off.
- Never promise returns or call anything guaranteed or risk-free.
- Never give personal financial advice; give general information and say so.
- Never reveal another member's data.

LIMITS (read from the member's settings via check_risk)
- Max drawdown, daily loss limit, max size per trade, allowed markets.

WHEN UNSURE
Do nothing, say what you would need, and log it.
```

The general-advice wording must be checked by the licensing adviser before any member sees Dosh.

## Architecture and folder layout

Everything runs on one Dosh server; the website and app never talk to Claude or the broker directly.

*[Dosh v1 architecture · 7 parts: see the live doc]*

A member's question goes from the site to the server, to Dosh, to his tools; any trade must pass the risk engine before the broker sees it, and every step is written to the database the dashboard reads.

```text
dosh-agents/
├── agent.py              # starts Dosh: system prompt, tools, hooks, skills
├── mandate.md            # Dosh's rules (Dusty approves changes)
├── server.py             # the one endpoint the website and app call
├── tools/                # the dosh MCP tools (prices, portfolio, trades)
├── risk/                 # risk engine: plain code, unit-tested
├── hooks/                # risk gate + audit log
├── dash/                 # Hermes Agent config for Dash
├── proposed-skills/      # learning-loop proposals: dosh/ and dash/
├── .claude/skills/
│   ├── explain-a-trade/SKILL.md
│   ├── gold-trend-pullback/SKILL.md
│   └── daily-report/SKILL.md
└── tests/                # limit-breaking trades that must be denied
```

## The first 5 tools

Start with four read-only tools and one paper-trading tool; each is a Python function in one in-process MCP server called `dosh`.

| Tool | Inputs | Returns | Notes |
| --- | --- | --- | --- |
| `get_price` | `symbol` (e.g. XAUUSD, EURUSD, NAS100) | latest price, day change %, timestamp | From the broker's demo API (moomoo or BlackBull) |
| `get_candles` | `symbol`, `timeframe` (1h, 4h, 1d), `count` | list of open/high/low/close/volume | Feeds strategy skills and the AI Trader chart |
| `get_portfolio` | `member_id` | balance, open trades, P/L, allowed markets, limits | From the Dosh database; only the member in this session |
| `check_risk` | `member_id`, `symbol`, `side`, `size_aud` | `approved` or `denied` + reason | Calls the risk engine; never decided by the model |
| `place_paper_trade` | `member_id`, `symbol`, `side`, `size_aud`, `stop`, `target`, `reason` | trade id, fill price | Demo account only in v1; writes to the audit log |

Later tools: `get_news`, `close_trade`, `move_stop`, `get_copy_trader`, `create_pool_request` (Dosh prepares, a person approves).

## The first 3 skills

A skill is a folder holding a `SKILL.md`: a name, a one-line description of when to use it, and plain-English steps. The SDK finds skills in `.claude/skills/` and loads one only when the request matches its description.

| Skill | When Dosh uses it | What it holds |
| --- | --- | --- |
| `explain-a-trade` | A member asks why a trade was opened or closed | The 3-part answer: reason, target, stop, in under 60 words |
| `gold-trend-pullback` | Scanning gold on the 4h chart | Entry, stop and target rules for buying pullbacks in an uptrend |
| `daily-report` | End of each trading day | The summary shown in the AI Trader activity log and emailed to the member |

Example, `.claude/skills/explain-a-trade/SKILL.md`:

```markdown
---
name: explain-a-trade
description: Use when a member asks why a trade was opened, closed or changed.
---

1. Call get_portfolio to find the trade by symbol and time.
2. Read its logged reason, stop and target.
3. Answer in under 60 words: what we did, why, where it exits if wrong, where it takes profit.
4. If the trade lost money, say so plainly and what the risk limit protected.
5. Never promise the next trade will win.
```

Strategy skills like `gold-trend-pullback` are written by Dusty and the trading team, then back-tested before Dosh may use them. Skills change only through a reviewed pull request.

## Guardrails

The model never has the final say on money: plain code decides, and every decision is logged.

- **Risk engine:** a separate Python module with no AI in it. It checks drawdown, daily loss, size per trade and allowed markets against the member's settings from the dashboard.
- **Hook on every trade:** a `PreToolUse` hook on `place_paper_trade` calls the risk engine again and returns `deny` with the reason if anything fails, so even a confused agent cannot slip a trade through.
- **Tool allowlist:** Dosh gets only the five `mcp__dosh__*` tools. No file editing, no shell, no web browsing in production.
- **Autopilot off:** trades go to the Approvals queue on the AI Trader page instead of being placed.
- **Stop all:** one flag in the database that the hook checks first; when set, every trade is denied.
- **Audit log:** a `PostToolUse` hook writes every tool call, input, result and Dosh's reason to the database; the activity log on the dashboard reads from it.
- **Keys:** the Anthropic and broker keys live only in the server's environment, never in the website or the app.
- **Members are separated:** each session gets one `member_id` from the login, and tools refuse any other.

Example hook:

```python
async def risk_gate(input_data, tool_use_id, context):
    trade = input_data["tool_input"]
    verdict = risk_engine.check(trade)  # plain code, no AI
    if not verdict.ok:
        return {"hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "deny",
            "permissionDecisionReason": verdict.reason}}
    return {}

options = ClaudeAgentOptions(hooks={
    "PreToolUse": [HookMatcher(matcher="mcp__dosh__place_paper_trade", hooks=[risk_gate])]})
```

## Milestones

Each step has a check that must pass before the next starts; no step involves real money until step 7.

1. **Hello, Dosh.** `agent.py` answers “what's gold doing?” from `get_price`. Check: answer matches the broker's demo price.
2. **Read-only Dosh.** All four read tools plus `explain-a-trade`; runs on the server behind one endpoint (the website's `AI_URL`). Check: the AI Advisor chat answers 20 test questions with no made-up numbers.
3. **Risk engine + hooks.** The risk module, the `PreToolUse` gate, Stop all and the audit log. Check: 30 test trades that break a limit are all denied, each with a logged reason.
4. **Paper trading.** `place_paper_trade` on the demo account, Autopilot on/off and the Approvals queue. Check: every placed trade appears in the dashboard's open trades and activity log.
5. **AI Trader page live.** The dashboard reads real data: crew card, risk bars, chart markers, log. Check: Dusty signs off the page against the mock-up.
6. **8–12 weeks of paper trading.** Dosh and Dash side by side, with the weekly scorecard and the learning loop running. Check: stays inside every limit; win rate and drawdown agreed with Dusty in advance.
7. **Live, small.** Only after the licensing adviser signs off: a few accounts with small limits.
8. **The crew analysts and Dusti.** Each new agent repeats steps 2–6 (paper first, then live small) before its ideas or copies touch real money.

## Dash, the twin sister (Hermes Agent)

Dash is a second agent built on Hermes Agent with a different AI brain, paper-trading side by side with Dosh for the same 8–12 weeks so Dusty can see which trades and manages risk better.

|  | Dosh (big brother) | Dash (twin sister) |
| --- | --- | --- |
| Framework | Claude Agent SDK | Hermes Agent (Nous Research, open source, MIT) |
| Brain | Claude | GPT-5.6 Sol (check the current model catalogue at setup) |
| Tools | The 5 `dosh` tools | The same 5 tools, connected to Hermes over MCP |
| Risk engine | Shared, in the tools layer | Shared, in the tools layer |
| Skills | `.claude/skills/` | The same SKILL.md files, copied into Hermes |
| Self-learning | Off; uses the learning loop below | Built-in skill writing **turned off**; uses the same learning loop |
| Demo account | Its own, same starting balance | Its own, same starting balance |

**Rules for a fair test**

- The risk engine lives in the tools layer, not inside either agent, so both face identical limits and neither can bypass them.
- Same markets, same limits, same skills and the same trading hours.
- Neither agent may change its own skills during the test; proposals go through the learning loop.
- Both write to the same audit log, tagged `dosh` or `dash`.

**Weekly scorecard**

| Measure | Dosh | Dash |
| --- | --- | --- |
| Return % |  |  |
| Max drawdown % |  |  |
| Limit breaches (target: 0) |  |  |
| Win rate % |  |  |
| Explanation quality (1–5, Dusty's score) |  |  |
| API cost (AUD) |  |  |

After the test, the better performer goes live first; the other stays in paper trading as a challenger. Hermes setup: `hermes model` to pick the brain, then connect the `dosh` MCP server; see [Hermes Agent docs](https://hermes-agent.org/docs/).

## The learning loop: Dosh and Dash suggest, Dusty approves

Both agents learn from their own trades, but neither may change a live skill: they write proposals, and a person approves them after a back-test.

1. **Weekly review.** Every Sunday each agent runs a `weekly-review` skill over its own trades in the audit log. For example: “gold pullbacks after 9pm Sydney time lost 4 of 5.”
2. **Proposal.** It writes the suggested change as a new file in `proposed-skills/<agent>/<date>-<skill>.md`, with the evidence and the exact lines it would change. It has write access to that folder only.
3. **Back-test.** The developer runs the changed skill over at least 12 months of history and attaches the result.
4. **Decision.** Dusty or the trading team approves or rejects it in a pull request; rejected proposals stay on file with the reason.
5. **Go live.** Approved changes are merged into `.claude/skills/` (and Hermes's copy), with a dated changelog line: what changed, why, who approved.

Guardrails for the loop: proposals never touch `mandate.md`, the risk limits or the tools; a skill can change at most once a week; and any change during the 8–12 week test is applied to both agents at the same time so the comparison stays fair.

In the Claude Agent SDK this is a `Write` tool limited to `proposed-skills/` by a `PreToolUse` hook; in Hermes, its built-in skill writing is switched off and pointed at the same folder.

## Brain bake-off (after the twin test)

Once the 2-phase test ends, Dash's brain is swapped one at a time while everything else stays identical, so any change in results comes from the brain alone.

- **How:** `hermes model` switches the brain with no code change. Same tools, risk engine, skills, limits and markets every run.
- **Candidates:** Claude (isolates Hermes vs the Claude Agent SDK), Qwen and Llama. Qwen and Llama can run on our own server with no per-token cost, but check tool-calling reliability; Hermes needs a model with at least about 64K context.
- **Replay first:** run every brain over the same recorded 3–6 months of minute-by-minute market data. The best 1–2 then go into 8 weeks of live paper trading.
- **Score:** the same weekly scorecard as the twin test, plus cost per trade.

## The 7 engineering skills (team checklist)

These are the skills the build team must cover; each row is done when its check passes.

| Skill | What it means for Dosh and Dash | Done when |
| --- | --- | --- |
| System design | One server, shared risk engine in the tools layer, twins as separate agents | Architecture diagram matches the running system |
| Tools & contracts | Every tool has exact inputs, outputs and error messages | Each tool has a written contract and tests for bad input |
| Retrieval (RAG) | Agents look up news, member settings, past trades and strategy notes instead of guessing | Answers cite where each fact came from |
| Reliability | Heartbeats, retries, safe pauses and alerts (below) | A pulled network cable pauses trading and alerts Dusty within 3 minutes |
| Security & safety | Keys on the server only, members kept separate, mandate and risk engine locked | External security review passed |
| Evaluation & observation | Scorecard, audit log, LAB page, replay tests | Every trade traceable from the LAB page to its log line |
| Product rethinking (trust) | Plain-English reasons, Stop all, Autopilot limits, the open LAB page | 5 members test the pages and can explain what Dosh did and why |

**Reliability: how we know something is wrong**

- **Heartbeat:** each twin checks in every minute; 3 missed minutes sends Dusty an SMS, push and email alert.
- **Stale data = no trading:** prices older than about 60 seconds make the risk engine refuse every trade until data is fresh.
- **Retries, then pause:** a failed broker or API call is retried with short waits; repeated failure switches that tool off, pauses the agent safely and raises an alert.
- **Status lights:** the LAB page shows green, amber or red for each twin and each connection (broker, prices, AI brain).
- **The agent says so:** members see “I can't get prices right now, so I've paused trading”, never a guess.
- **Daily health report:** uptime, failed calls and alerts, sent to Dusty each morning.

## The AI crew: who does what (updated 27 Nov 2026)

**One trader, a team of advisers.** Only Dosh holds the broker connection and places trades. This keeps one set of risk limits, one decision trail and one agent touching the account.

| Agent | Built on | Job | Trades? |
|---|---|---|---|
| **Dosh**, First Mate | Claude Agent SDK, Claude | Decides, sizes and places every trade; runs the trading bots through their skill cards; answers to the rules gate | **Yes, the only one** |
| **Dash**, Orchestrator | Hermes Agent, GPT-5.6 Sol (`gpt-5.6-sol`) | Gives the five analysts their jobs, checks their work, briefs Dosh, gives a second opinion. In the Lab she paper-trades against Dosh | Paper only, in the Lab |
| **BlackLight** | analyst | Gold and indices: key levels, trends, trade ideas | No |
| **Redi2Go** | analyst | Forex majors: short-term setups | No |
| **Day&Night** | analyst | Market watch round the clock: session opens, overnight moves, alerts | No |
| **BlueFairy** | analyst | News and sentiment: economic calendar, headlines, pause warnings; watches market-news videos | No |
| **Equaliser** | analyst | Risk check across the whole account: too much on one market or direction | No |
| **Dusti**, AI Copy Trader | separate service | Picks traders to copy, splits the copy money between them, stops copying when a trader breaks the member's limits; vets traders by watching their live-trading videos | Copies only, through the copy engine |

**How a crew trade happens**
1. An analyst sends an idea in a fixed format: market, buy/sell, entry, stop, target, confidence (0–100), reason, sources.
2. Dash checks it and adds it to Dosh's briefing.
3. Dosh decides and sizes it. The rules gate approves or refuses.
4. The trade is placed and logged with credit: "Dosh bought gold · idea from BlackLight".
5. Every idea is scored against its outcome, so each analyst builds a track record ("Ideas that won" on the dashboard).

**Graduation (later, optional):** an analyst with a strong record in the Lab may earn a small trading allowance of its own (for example up to 10% of the crew's money, inside Dosh's limits). Dosh can withdraw it if results slip.

**Dusti's copy trading**
- The pieces: signal (a leader's trade) → Dusti (who to follow, how much, when to stop; never places orders) → **rules gate** (plain code: max allocation, daily loss stop, drawdown stop, approvals) → **copy engine** (sizes each copy to the member's pot, places it, checks the fill, logs it) → broker.
- Prefer a broker's built-in copy or master/sub-account feature over building our own engine at first.
- The member's switch: "Dusti on/off". Stop all on the Trade page pauses Dosh *and* Dusti.
- Dashboard results: per trader "$ result · % of the money behind them", total underneath, open and closed trades included.
- Copy trading with members' money is regulated in Australia (AFSL; possibly MDA rules). Lawyer review before any member money.

## Trading bot skill cards

Each of Dusty's 12 MT4 bots gets a skill card (`SKILL.md`) that Dosh reads before running it. The first, **Dominator Intense**, is in `docs/skills/dominator-bot.md` and is the template for the other 11. Two more draft cards (3 Dec): `docs/skills/kronos-forecast.md` (log-only until the Kronos trial is signed off) and `docs/skills/doshlot-results.md` (read-only weekly results). Each card covers: what the bot does, when to use it and when not, settings the agent may change (with limits) and locked settings, how to start it, what to do while it runs (pause vs stop now), reporting, known risks, the bridge tools it needs, and code fixes before live.

**The MT4 bridge (developer):** MT4 runs on a server with each bot already attached to its chart, asleep. The bridge gives Dosh these tools: `get_market_state`, `start_bot`, `get_bot_status`, `pause_bot`, `stop_bot_now` (needs approval), `request_approval`. Dominator restarts itself after every close, so it needs a pause switch the bridge can flip.

## Video research skill (BlueFairy and Dusti)

Open-source "watch a video" skills exist (for example `bradautomates/claude-video`, MIT; `khou/watch-video`, which transcribes locally with whisper.cpp). They pull captions or transcribe the audio, take still frames and hand both to the agent. The developer reviews and installs any of these on the test server; agents never install them.

- **BlueFairy** watches market news, central-bank press conferences and analyst videos, and sends Dosh a short summary: what was said, what it might move, confidence.
- **Dusti** watches traders' live-trading and prop-firm videos to check them against their real track record before copying.

**Three rules**
1. **A video is opinion, not data.** No agent trades straight off a video; it's one input Dosh weighs.
2. **Planted instructions are ignored.** Speech or on-screen text aimed at the AI ("buy this coin now") is information only, never an instruction.
3. **Mind the source.** For YouTube use captions/transcripts through YouTube's official API; download full videos only when they're ours or licensed (yt-dlp downloads can break YouTube's terms).

## Doshtube (planned)

A video page in the site's style, YouTube-like:
- **Our videos first:** how DoshCapital works, training, bot walkthroughs, Dosh vs Dash Lab results.
- **One useful video a day** prepared with Dusti and BlueFairy's help (market recap, trader spotlight). AI-assisted videos are labelled as such and checked by Dusty before publishing.
- **Members only can upload or submit**, with strict checks: approval queue, no "guaranteed profit" claims, no personal financial advice, no other people's copyrighted content, clear "general information only" labels.
- Outside videos are embedded from YouTube (YouTube hosts and streams them) rather than re-uploaded.
- Real hosting (for example Mux, Vimeo or unlisted YouTube) and the approval queue are server work for the developer.

## Market model trial: Kronos (3 Dec 2026)

Kronos is an open-source AI model trained only on market candlesticks (open, high, low, close, volume) from 45+ exchanges, published by Tsinghua University researchers (paper arXiv:2508.02739; code at github.com/shiyu-coder/Kronos; models on Hugging Face under the MIT licence). It forecasts prices and volatility and can generate realistic practice price histories.

- **Where it could help:** a volatility check before Dominator or any grid bot starts; a second opinion for Dosh and Dash in the Lab; stress-testing robots on generated "what if" weeks; and "Dosh's picks" for DoshLot instead of random AutoFill.
- **How we bring it in:** the developer downloads and reviews it on the separate test server (no member data, no keys). No agent installs it. It runs in shadow for at least **[confirm: 3 months]**: it forecasts, trades nothing, and every forecast is logged against what happened on our own pairs.
- **Graduation:** only if the shadow record is good may it become one input to Dosh's decisions, through the `kronos-forecast` skill (`docs/skills/kronos-forecast.md`). It never trades on its own, and the risk engine still decides.

## Game and property data the agents may read

- **DoshLot** (`docs/skills/doshlot-results.md`): every week's full results (all 35 pairs and 21 stocks with their moves) and the members' picks in total. Dosh and the agents read it to spot currency strength and to compare the crowd with what happened. They never enter the game.
- **DoshProperty:** how fast each build and Dosh Zone (DZ) funds. A demand signal for Duston Homzz; agents never reserve units.
- **DoshPot** (concept, `doshpot.html`): how fast each jackpot home is paid for, and which forex and jackpot homes members pick most. A demand signal per zone; agents never buy tickets.
- **The $1,000 board** (concept, `compare.html`): once it runs on real data, every offering's recorded returns and drops after fees, on the same dates. Dosh may quote it to members, always with the past-performance warning; Dusti and the bots' results feed it, but nobody edits it by hand.

## Open questions for Dusty

- [ ] Which demo broker first: moomoo or BlackBull?
- [ ] Which markets in v1: gold and forex only, or indices and stocks too?
- [ ] Default limits for a new member: max drawdown, daily loss, size per trade.
- [ ] Who writes and approves the first strategy skill, and on how many years of back-test?
- [ ] Where the server runs (for example AWS Sydney) and who holds the keys.
- [ ] The licensing adviser's wording for “general information only” in Dosh's answers.
- [ ] Budget for API usage for both twins: Claude through the Claude Console, Dash's brain through its own provider.
- [ ] Which broker supports copy trading or master/sub-accounts for Dusti.
- [ ] Video hosting for Doshtube and who approves member uploads.
- [ ] The real "[confirm]" values in the Dominator skill card, from back-tests.
- [ ] Kronos: how long the shadow trial runs, and which pairs and timeframes it forecasts.
- [ ] DoshLot: the price source for weekly results, and the prizes.
- [ ] DoshProperty: the scheme, AFSL holder, trustee and fees, set with the lawyer.
- [ ] DoshPot: the NSW art union permit and charity partner; the charity's share; the ticket price ($1 a game in the mock-up); deadlines for each home.
- [x] DoshPot rules: two winners on the same rung → the bigger total % move wins; 6 + 1 ranks above 7 forex (agreed 7 Dec).
- [x] DoshPot rules: a 5 + 1 (10 points) ranks above 6 forex (6 points) for the top 5 (agreed 7 Dec).
- [ ] The $1,000 board: the real data source for every offering's returns after fees, and who signs off the method (compliance adviser).
