---
name: doshlot-results
description: Read DoshLot's weekly results and the last 5 weeks to spot currency strength and compare the members' picks with what really happened. Use for market briefings and Lab notes. Never use it to enter or influence the game.
---

# DoshLot results — skill card

> **Draft for review.** DoshLot is a free weekly members' game: pick the 7 currency pairs (of 35) and 3 stocks (of 21) that rise the most from Monday's open to Friday's close.

## 1. What the data is

Each Saturday the server stores the full week:

- every pair's and stock's move (percentage, Monday open to Friday close, from one named price source **[confirm]**);
- the top 7 pairs and top 3 stocks;
- the members' picks **in total only** (how many tickets chose each pair or stock), never who picked what.

Pairs 1–28 are every pairing of the 8 major currencies (EUR, GBP, USD, JPY, CHF, AUD, NZD, CAD), so each week you can rank the 8 currencies by strength.

## 2. When to use it

- The weekly market briefing: "Last 5 weeks: strongest GBP, weakest JPY; GBP/JPY in the top 7 in 4 of 5 weeks."
- Lab notes: compare the crowd's favourite picks with the real winners, and with Kronos and the agents' own views.
- Before suggesting a combo change: currency strength over several weeks is one input, never the only one.

## 3. Rules

1. **Agents never enter DoshLot** and never post picks that could steer members while entries are open.
2. **Past results are information, not a forecast.** Say "over the last 5 weeks", never "will".
3. **Members' privacy:** use totals only. Never mention a member's picks or code unless it is the public leaderboard.
4. **General information only:** no personal advice in any summary.

## 4. Steps

1. Call `get_doshlot_results(weeks=5)`.
2. Work out each currency's score: +1 when it is the first currency of a top-7 pair, −1 when it is the second. Rank the 8.
3. Note pairs that appear in the top 7 in 3 or more of the 5 weeks.
4. Compare with the crowd: which picks were most popular, and how did they finish?
5. Write it in 3 lines or fewer, labelled "Information from past results, not advice."

## 5. Tools it needs (developer)

- `get_doshlot_results(weeks)` → per week: all moves, top 7 pairs, top 3 stocks, pick totals. Read-only.
