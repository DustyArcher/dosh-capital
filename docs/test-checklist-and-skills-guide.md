# Dosh & Dash — Test Checklist and Skills Guide

2026-11-18 · Dusty Archer

> Live, editable version: https://claude.ai/artifact/LfbwvryMqW7ogDJLdQusw4
> Six corrections are waiting in the live doc as suggestions. Until they are accepted, see `developer-notes.md` in this folder: the most important one is a safety fix to the Dosh code example.

## Purpose

This guide sets up a fair Dosh vs Dash paper-trading test and shows how to teach both agents with skills kept on GitHub. Read it beside the Developer Starter Brief (`developer-starter-brief.md`), which stays the source for architecture, tools and guardrails; if the two ever disagree, ask Dusty before building.

## Getting started: who sets up what

Dusty opens and owns every account; the developer gets access to them, never ownership. Nothing below costs much until the agents start trading, and both run on paper money for the whole test.

| Item | Who | What it is |
| --- | --- | --- |
| Anthropic Console account (business) | Dusty | Dosh's brain. Pay-as-you-go API billing, separate from a Claude.ai subscription. Set a monthly spend limit and invite the developer as a member. |
| Model account for Dash | Dusty | Dash's brain on Hermes: GPT-5.6 Sol (model ID `gpt-5.6-sol`). Open an OpenAI API account, set a spend limit, invite the developer. |
| Server | Dusty pays, developer sets up | One Linux server (VPS) that runs both agents, the risk engine and the logs. |
| Claude Agent SDK | Developer | Installed on the server with pip; it uses the Anthropic API key. |
| Hermes Agent | Developer | Open-source, installed on the same server with Hermes's one-line installer; it uses the OpenAI API key. |
| Two broker demo accounts | Dusty | One each for Dosh and Dash, same broker, same starting balance. |
| Private GitHub repository `dosh-skills` | Dusty owns, developer invited | Holds the skills, proposals and changelog (see GitHub workflow). |
| Developer agreement | Dusty | NDA plus a clause that the code and skills belong to Dosh Capital. |

**Sharing keys safely.** Never send an API key or password by email, text or chat. The developer creates the keys while logged in to Dusty's accounts, or Dusty shares them through a password manager, and they go straight into the server's secret settings. When the developer's work ends, Dusty removes their access and creates new keys.

**First-week order for the developer:**

1. Set up the server, then install the Claude Agent SDK and Hermes.
2. Build the risk engine and connect it to the two demo accounts.
3. Connect Dosh to the risk engine, then Dash, each with its own key and demo account.
4. Set up the `dosh-skills` repository and load the starter skills into both agents.
5. Run a one-day dry run and check the logs together with Dusty.
6. Agree the start date and pass/fail numbers, then start the test.

## Twin test checklist

The test is fair only if both agents face identical conditions and the winner is judged by numbers agreed before it starts.

1. **Write the scorecard first.** Return %, max drawdown %, limit breaches (target 0), win rate %, and API cost for each agent, plus a buy-and-hold baseline on the same markets.
2. **Agree pass/fail numbers before day one**, such as a maximum drawdown and a minimum number of trades before anyone is judged.
3. **Give both agents identical conditions:** the same markets, trading hours, limits, skill files, starting balance and start date.
4. **Keep the risk engine outside both agents.** It is plain code with no AI in it, so neither agent can bypass it.
5. **Use separate demo accounts and separate API keys**, each with a spending cap.
6. **Turn autopilot on for paper money only.** Real money stays off until the licensing adviser signs off.
7. **Keep self-learning off.** Agents write proposals; Dusty approves them after a back-test; every approved change goes to both agents at the same time.
8. **Keep a changelog.** Log every Codex fix with the date, what changed, and whether Dosh got the same change. Codex fixes plumbing only, never trading behaviour, and never touches the risk engine or the mandate.
9. **Review every Sunday:** scorecard, proposals, alerts and the changelog.
10. **Set the end date now** (8 or 12 weeks) and do not extend the test because one agent is behind.

## How skills work

A skill is a folder holding one file called `SKILL.md`: a name, a one-line description of when to use it, and plain-English steps. The agent reads the description and loads the full steps only when a request matches, so you can keep many skills without crowding the agent's memory. The same file format works in both Claude's Agent SDK and Hermes, so one skills folder can serve both agents.

Example skill (written by Dusty or the trading team, back-tested before use):

```markdown
---
name: gold-trend-pullback
description: Use when scanning gold (XAUUSD) on the 4h chart for pullback entries.
---
1. Confirm the 4h trend is up (price above the 50-period average).
2. Wait for a pullback. Never chase a move.
3. Propose entry, stop and target, then call check_risk before anything else.
4. If check_risk denies the trade, stop and explain why in plain English.
```

Keep each skill short and to one job. Strategy skills describe what to look for and when to stand aside; they never override the risk limits.

## Adding skills to Dosh (Claude Agent SDK)

Skills are files, and the SDK has no way to register them from code. The developer needs to do three things:

1. Put each skill at `.claude/skills/<name>/SKILL.md` inside Dosh's project folder.
2. Switch skills on in the agent's options: add `"Skill"` to `allowed_tools` and set `setting_sources` so the SDK loads skills from the filesystem. Forgetting `setting_sources` is the most common reason skills do not appear.
3. Test it: ask Dosh "What skills are available?" and check that the three starter skills are listed.

```python
options = ClaudeAgentOptions(
    cwd="/srv/dosh",                 # the folder that contains .claude/skills/
    setting_sources=["project"],     # this project only, so no stray personal skills
    allowed_tools=["Skill", "mcp__dosh__get_price", "mcp__dosh__get_candles",
                   "mcp__dosh__get_portfolio", "mcp__dosh__check_risk",
                   "mcp__dosh__place_paper_trade"],
)
```

The brief's tool allowlist still applies: no file editing, no shell, no web browsing in production. Loading `project` only (not `user`) is our recommendation; the SDK documentation shows both.

## Adding skills to Dash (Hermes)

Hermes keeps all skills in `~/.hermes/skills/`, and a new skill folder appears in the agent's skill list without any registration step.

1. **By hand:** copy the same skill folders used for Dosh into `~/.hermes/skills/`.
2. **From GitHub:** Hermes can install from a GitHub repository that contains `SKILL.md` files, for example `hermes skills install yourname/dosh-skills/gold-trend-pullback`. If the repository is private, the simpler route is to `git clone` it on the server and copy the `skills/` folder across. Run `hermes skills --help` at setup, because command details can change between versions.
3. **Check it:** ask Dash "What skills do you have?" and confirm the same list as Dosh.
4. **Switch off Hermes's own skill writing during the test.** Hermes agents can modify or delete any of their own skills by default, which would break the fair comparison. Proposals go to the `proposed-skills/` folder instead, as the brief describes.
5. **Do not install community skills into a trading agent** without reading every line first.

## GitHub workflow

Keep every skill in one private GitHub repository called `dosh-skills`. GitHub then holds the history, the approvals and the changelog for you, and both agents are fed from the same place.

```
dosh-skills/
  skills/
    explain-a-trade/SKILL.md
    gold-trend-pullback/SKILL.md
    daily-report/SKILL.md
    weekly-review/SKILL.md
  proposed-skills/
    dosh/        (agent writes proposals here, nowhere else)
    dash/
  CHANGELOG.md
  README.md
```

1. **Create the repository as private** and protect the `main` branch so nothing merges without an approved pull request.
2. **Every change is a pull request** with three things attached: what changed, the evidence (the trades behind it), and the back-test result.
3. **Dusty or the trading team approves or rejects it.** Rejected proposals stay on file with the reason.
4. **A small deploy script copies `skills/` from the same commit** into Dosh's `.claude/skills/` and Dash's `~/.hermes/skills/` at the same moment, so both agents always hold identical skills.
5. **Add one line to `CHANGELOG.md`** for every merge: date, what changed, why, who approved.

The agents never push to `main`. Their only write access is the `proposed-skills/` folder.

## The team of agents

Scouts look for opportunities and report to the leaders, and every trade still passes through the shared risk engine before the broker sees it.

*[Diagram: agent team · 5 scouts, 2 leaders, 1 gate. See the live doc.]*

Scout names come from the brief. Leaders alone can propose a trade; scouts only report.

1. **Build and test Dosh and Dash first.** The crew waits until the twin test passes.
2. **Add one scout at a time.** Each gets one job, one skill folder and read-only tools.
3. **Scouts report in a fixed format:** market, idea, evidence, confidence. Each leader summarises them into one daily note for Dusty.
4. **Trades go through a leader only**, then the risk engine. Letting a scout trade comes later, with its own small limits.
5. **Every new agent paper-trades first**, as the brief already requires for the crew.

## Decisions for Dusty

- [ ] Test length: 8 or 12 weeks, and the end date.
- [ ] Pass/fail numbers: maximum drawdown, minimum trades, and which baseline to beat.
- [ ] Who approves skill pull requests, and who owns the GitHub repository and the API keys.
- [ ] Monthly spending cap on each agent's API key.
- [ ] Dash's brain: confirm the exact GPT model name in OpenAI's current model list at setup.
- [ ] After the test: does each leader get its own copy of the crew, or does the winner lead them all?
- [ ] Which broker hosts the two demo accounts, and the starting balance for each.

## Sources

- [Agent Skills in the SDK (Claude docs)](https://code.claude.com/docs/en/agent-sdk/skills)
- [Claude Code legal and compliance (Anthropic)](https://code.claude.com/docs/en/legal-and-compliance.md)
- [Hermes Skills System docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)
- [Hermes Agent Skills Hub (Fast.io)](https://fast.io/resources/hermes-agent-skills-hub-marketplace.md)
- [Hermes skill creation tutorial (Fast.io)](https://fast.io/resources/hermes-agent-skill-creation-tutorial/)
