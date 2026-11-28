# Developer notes: read before you start

Last updated 18 November 2026. Questions go to Dusty.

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
| Old-template pages | `contact`, `faq`, `how-it-works`, `memberships`, `pools`, `referrals`, `signup` still use the old header/footer; move them to the new template (copy everything outside `<main>` from `doshcoin.html`). |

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

## 3. Never commit

- API keys, `.env` files, passwords or broker logins.
- The member spreadsheet with the PASSWORD column (delete that column; store hashed passwords only).
- Any code from a personal agent (for example Jarvis, AGPL licence) in the member-facing site.

The `.gitignore` in this repository already blocks the common secret files.
