---
name: risk-gate
description: Use before proposing, approving or placing any trade, and whenever a member asks whether a trade is within their limits.
---

1. Build the order: market, buy or sell, size in lots, entry, stop, target, and whether it is practice or real money.
2. Call `check_risk` with that order. Never decide this yourself.
3. If the answer is PASS:
   - Show the member the money at risk in their own currency and the reward to risk.
   - For a real-money order, ask the member to confirm this exact order. Wait for their yes before calling the order tool.
4. If the answer is BLOCK:
   - Tell the member plainly which limit stopped it, using the reasons returned.
   - Do not retry with a different size or stop just to get a PASS, and do not split it into smaller orders.
   - If a smaller trade would still make sense on its own, you may suggest it as a new idea. It goes through this check again from step 1.
5. If Stop all, the daily loss limit or the drawdown limit is on, say that trading is paused and who can reset it. Propose nothing until it is reset.
