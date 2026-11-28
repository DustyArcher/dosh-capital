# Dosh Capital: website and AI agents

Private repository for **doshcapital.com.au**, the **DoshPool dashboard**, and the plan for the **Dosh** and **Dash** AI trading agents.

Owner: Dusty Archer (Dosh Capital). Keep this repository **private**.

## What's in here

```
site/       The website, ready to host. Each page is one self-contained HTML file
            (images embedded), so it opens straight from disk in any browser.
docs/       Developer Starter Brief, Test Checklist and Skills Guide, and developer notes.
previews/   business-model.html: the About page slider on its own, for design work.
archive/    Older versions kept for reference (old legal page, earlier AI Advisor).
```

### Pages in `site/`

| File | Page |
|---|---|
| `index.html` | Home |
| `services.html` | Services and pre-made portfolios |
| `about.html` | About: Dosh Cosmos and Dosh Stars (loads the two pages below), Business Model slider (sideways scroll on phones), How we Deliver, stats strip, team |
| `ai-advisor.html` | AI Advisor: chat, Meet the team (Dosh and Dash), Copy Trades |
| `product.html` | Trading robots |
| `doshcoin.html` | How DoshCoin works (template for new pages) |
| `privacy-legal.html` | Privacy & Legal (draft for legal review), blog, Leave a Reply |
| `dashboard-app.html` | Member dashboard template for new members: blank ($0.00) blue cards, a "See an example" pill, Lab view only, Heart shows the public versions (codes only). Wire real data in here. |
| `dashboard-demo.html` | Full dashboard demo with sample data (was `doshpool-app.html`). A guide for the developer, not for members. |
| `dosh-cosmos.html` | Dosh Cosmos: Growth Packs and currency pairs. `?hero` = the public About version, `?embed` = inside the dashboard |
| `dosh-network.html` | Dosh Stars: the member network around D000. `?hero` and `?embed` as above |
| `checkout.html`, `signup.html`, `memberships.html`, `pools.html`, `referrals.html`, `contact.html`, `faq.html`, `how-it-works.html` | Supporting pages |

## Start here (developer)

1. Read `docs/developer-notes.md` first: it lists corrections and the safety fix for the Dosh agent.
2. Then `docs/developer-starter-brief.md` (architecture, tools, guardrails, milestones).
3. Then `docs/test-checklist-and-skills-guide.md` (accounts, first-week order, the Dosh vs Dash test).

Live, editable copies of the two docs (Dusty can share them with you):

- Developer Starter Brief: https://claude.ai/artifact/TzRRdmfavCUJqsdGucLnHv
- Test Checklist and Skills Guide: https://claude.ai/artifact/LfbwvryMqW7ogDJLdQusw4

## Preview the site

Open any file in `site/` in a browser. Add `?light` to the address for light mode where a page supports it. Any static host can serve the `site/` folder as it is.

## Rules

- No API keys, passwords or member data in this repository. Keys live on the server only.
- Agent code and skills go in their own private repositories (`dosh-agents`, `dosh-skills`), as the brief describes.
- Legal text and any return figures are reviewed by a lawyer or compliance adviser before launch.

## Skills

`docs/skills/` holds skill cards the agents read before acting. `dominator-bot.md` (Dominator Intense) is the template for the other trading bots.
