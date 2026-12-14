---
name: position-sizing
description: Use when working out how big a trade should be, or when a member asks how much they could lose on a trade.
---

1. Get the member's equity, account currency and risk % from `get_portfolio`. The default is 1%, and it is never above 2%.
2. Decide the stop from the chart first: below support for a buy, above resistance for a sell. Never move the stop to make the size fit.
3. Money at risk = equity × risk %. Example: $10,000 at 1% = $100.
4. Lots = money at risk ÷ (distance to the stop × contract size × exchange rate), rounded down to 0.01. Example: EUR/USD with a 30-pip stop, a USD account and $100 at risk gives 0.33 lots.
5. If the answer is below 0.01 lots, the stop is too far away for this account. Say so and don't trade it.
6. Show the member the stop in pips, the money at risk, the lots and the reward to risk, then hand the order to `risk-gate`.
