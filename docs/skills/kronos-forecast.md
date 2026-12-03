---
name: kronos-forecast
description: Get a Kronos price and volatility forecast for a symbol as one extra input before starting a grid bot, changing a combo, or making DoshLot picks. Never use it on its own to open or close a trade.
---

# Kronos forecast — skill card

> **Draft for review.** Kronos is in its shadow trial. Until Dusty signs off the trial results, this skill only logs forecasts; it does not feed any decision. Values marked **[confirm]** are starting suggestions.

## 1. What Kronos is (plain English)

Kronos is an open-source AI model that has only ever studied candlestick charts: open, high, low, close and volume, from more than 45 exchanges. Give it the recent candles for a symbol and it sketches what the next candles might look like, how big the swings might be, and it can also make up realistic practice price histories.

It is a forecast, not a fact. It can be confidently wrong, especially around news.

- Paper: "Kronos: A Foundation Model for the Language of Financial Markets" (arXiv:2508.02739).
- Code: github.com/shiyu-coder/Kronos. Models on Hugging Face (MIT licence).
- It runs on our own server. The developer installed and reviewed it on the test server first. Agents never install or update it.

## 2. When to use it

- **Before starting Dominator or another grid bot:** ask for the volatility forecast. A calm, sideways forecast supports starting; a big-swing or trending forecast is a reason to wait. The Dominator card's own rules still decide.
- **Before Dosh or Dash suggests a combo change in the Lab:** add the Kronos view as one line of evidence.
- **DoshLot "Dosh's picks":** rank the 35 pairs and 21 stocks by forecast weekly move to fill a ticket.
- **Stress tests:** ask for generated price histories to test a robot on weeks it has never seen (test server only).

## 3. When NOT to use it

- Never as the only reason to open, close or size a trade.
- Not within **[confirm: 12 hours]** of major news. It doesn't know the news calendar.
- Not on a symbol or timeframe that wasn't part of the shadow trial.
- Not if the latest candles are missing or stale. Say so and stop.

## 4. Steps

1. Call `get_candles` for the symbol and timeframe (at least **[confirm: 400]** candles; Kronos-small and -base read up to 512).
2. Call `kronos_forecast` with those candles and the number of candles ahead (**[confirm: e.g. 24 × 1h]**).
3. Read back three things: the expected direction (up, down or flat), the expected range (high/low band), and how much the forecast paths disagree (low, medium or high uncertainty).
4. Log the forecast with a time stamp so it can be scored against what really happened.
5. Report it in one line, for example: "Kronos: EURUSD flat, range 1.0820–1.0890 over 24h, uncertainty medium." Then carry on with the normal skill and risk checks.

## 5. Scoring (the shadow trial and after)

- Every forecast is scored when its period ends: did the direction match, did price stay inside the range, how far off was it?
- Results go to the Lab page as "Kronos vs actual", next to Dosh and Dash.
- If its record drops below **[confirm]** for **[confirm: 4 weeks]**, the skill switches back to log-only until Dusty reviews it.

## 6. Tools it needs (developer)

- `get_candles` (already planned).
- `kronos_forecast(symbol, timeframe, candles, horizon)` → forecast paths, range, uncertainty. Runs the model on our server; no outside API and no member data.
- `log_forecast` → stores each forecast for scoring.
