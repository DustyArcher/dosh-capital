"""Nightly job: fills in what happened after each chart check.

For every saved plan it walks the 1-hour candles from the time of the check:
- stop hit before target 1            -> "stop"
- target 1 hit, then stop             -> "target1"
- target 2 hit before the stop        -> "target2"
- nothing hit within 5 days           -> "neither" (or target1 if target 1 was hit)
If the stop and a target fall inside the same candle, it counts as "stop",
because we can't tell which came first and it's safer not to flatter the score.

This scores whether the read worked, not a member's actual profit: the plan
may not have been traded, and the entry may never have filled.

Run it once a day, e.g. cron: 15 7 * * *  python -m chart_check.score
"""
from __future__ import annotations

from datetime import datetime, timedelta

from .feeds import Candle, PriceFeed
from .store import CheckStore, utcnow

HORIZON = timedelta(days=5)


def outcome_for(direction: str, stop: float, t1: float, t2: float | None,
                candles: list[Candle]) -> tuple[str | None, datetime | None]:
    t2 = t2 if t2 is not None else t1
    long = direction == "buy"
    hit_t1 = None
    for c in candles:
        stop_hit = c.low <= stop if long else c.high >= stop
        t1_hit = c.high >= t1 if long else c.low <= t1
        t2_hit = c.high >= t2 if long else c.low <= t2
        if hit_t1 is None:
            if stop_hit:
                return "stop", c.time
            if t2_hit:
                return "target2", c.time
            if t1_hit:
                hit_t1 = c.time
        else:
            if stop_hit:
                return "target1", hit_t1
            if t2_hit:
                return "target2", c.time
    return ("target1", hit_t1) if hit_t1 else (None, None)


def score_pending(store: CheckStore, prices: PriceFeed, now: datetime | None = None) -> int:
    """Scores every open plan it can. Returns how many were finished."""
    now = now or utcnow()
    done = 0
    for row in store.open_plans():
        created = datetime.fromisoformat(row["created_at"])
        end = min(now, created + HORIZON)
        candles = prices.candles(row["symbol"], created, end, "1h")
        result, at = outcome_for(row["direction"], row["stop"], row["target1"], row["target2"], candles)
        if result is None and now >= created + HORIZON:
            result = "neither"
        if result is not None:
            store.set_outcome(row["id"], result, at, now)
            done += 1
    return done


if __name__ == "__main__":   # pragma: no cover
    from server import build_deps
    deps = build_deps()
    print(f"Scored {score_pending(deps.store, deps.prices)} chart checks.")
