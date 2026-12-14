"""Chart Check: screenshot in, checked plan out.

Steps (matching docs/developer-notes.md, section 8a):
1. Check the upload is a real image of a sensible size.
2. The AI reads the chart (Dusti's read).
3. The levels are compared with the live price, so a misread scale is caught.
4. The risk is worked out in the member's currency and sized to their limit.
5. Dosh's own view is added, with an agree flag.
6. The risk engine gives PASS or BLOCK (practice order; nothing is placed).
7. Everything is saved for the scorecard.

Nothing here places an order. "Send to my platform" stays off until the
licensed broker partner is in place.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from risk import CONTRACTS, Order, check, normalise_symbol, pips, position_size

from .feeds import DoshViews, MemberAccounts, PriceFeed
from .reader import ChartRead, ChartReader
from .store import CheckStore

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_CHECKS_PER_DAY = 20
MAX_PRICE_GAP_PCT = {"default": 1.0, "XAUUSD": 2.0, "NAS100": 2.0}
DISCLAIMER = ("General information only, not financial advice. It does not consider your objectives, "
              "financial situation or needs. You decide whether to trade.")


class UploadError(ValueError):
    """Shown to the member as is."""


def sniff_image(data: bytes) -> tuple[str, str]:
    """Trust the file's own bytes, not its name or the browser's label."""
    if len(data) == 0:
        raise UploadError("The file is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        raise UploadError("The screenshot is over 5 MB. Please send a smaller one.")
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png", "png"
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg", "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    raise UploadError("Please upload a PNG, JPG or WebP screenshot.")


@dataclass
class Deps:
    reader: ChartReader
    prices: PriceFeed
    accounts: MemberAccounts
    dosh: DoshViews
    store: CheckStore


def _levels_in_order(r: ChartRead) -> bool:
    vals = [r.stop, r.entry, r.target1]
    if any(v is None for v in vals):
        return False
    t2 = r.target2 if r.target2 is not None else r.target1
    if r.direction == "buy":
        return r.stop < r.entry < r.target1 <= t2
    if r.direction == "sell":
        return r.stop > r.entry > r.target1 >= t2
    return False


def run_chart_check(member_id: str, image: bytes, deps: Deps) -> dict:
    media_type, ext = sniff_image(image)
    if deps.store.count_today(member_id) >= MAX_CHECKS_PER_DAY:
        raise UploadError(f"You've used today's {MAX_CHECKS_PER_DAY} chart checks. More tomorrow.")

    read = deps.reader.read(image, media_type)
    symbol = normalise_symbol(read.symbol)
    out: dict = {"status": "plan", "read": asdict(read), "symbol": symbol,
                 "timeframe": read.timeframe, "direction": read.direction,
                 "entry": read.entry, "stop": read.stop, "target1": read.target1, "target2": read.target2,
                 "disclaimer": DISCLAIMER}

    def finish(status: str, message: str) -> dict:
        out["status"], out["message"] = status, message
        if status != "plan":
            for k in ("entry", "stop", "target1", "target2"):
                out[k] = None
        out["image_file"] = deps.store.save_image(image, ext)
        out["id"] = deps.store.add(member_id, out)
        out.pop("image_file", None)
        return out

    # 1. Could the AI read it, and is it a market we cover?
    if not read.readable:
        return finish("unreadable", read.problem or "The chart couldn't be read clearly. Try a sharper screenshot "
                                                    "with the price scale and symbol showing.")
    if symbol is None:
        return finish("unknown_market", "The symbol isn't shown, or it's a market DoshCapital doesn't cover yet.")
    contract = CONTRACTS[symbol]

    # 2. Dosh's view, shown even when there's no plan.
    view = deps.dosh.view(symbol, read.timeframe)
    if view:
        out["dosh"] = {"direction": view.direction, "note": view.note}
        out["dosh_direction"] = view.direction
        if read.direction in ("buy", "sell") and view.direction in ("buy", "sell"):
            out["agree"] = 1 if view.direction == read.direction else 0

    # 3. Does the chart match the live market?
    live = deps.prices.last_price(symbol)
    out["live_price"] = live
    if read.last_price:
        gap = abs(read.last_price - live) / live * 100
        limit = MAX_PRICE_GAP_PCT.get(symbol, MAX_PRICE_GAP_PCT["default"])
        if gap > limit:
            out.pop("agree", None)
            return finish("price_mismatch",
                          f"The chart shows {read.last_price} but {symbol} is at {live} now. "
                          "It may be an old chart or the scale was misread, so there's no plan.")

    if read.direction == "none":
        out.pop("agree", None)
        return finish("no_setup", "No clear setup on this chart right now.")
    if not _levels_in_order(read):
        out.pop("agree", None)
        return finish("bad_levels", "The levels didn't line up into a sensible plan, so there's no plan.")

    # 4. Risk in the member's own currency, sized to their limit.
    limits, state = deps.accounts.limits(member_id), deps.accounts.state(member_id)
    rate = deps.prices.rate(contract.quote_ccy, limits.account_ccy)
    lots, money = position_size(state.equity, limits.risk_pct(), contract, read.entry, read.stop, rate)
    out["risk"] = {"account_ccy": limits.account_ccy, "equity": state.equity, "risk_pct": limits.risk_pct(),
                   "lots": lots, "money_at_risk": money, "stop_pips": pips(contract, read.entry, read.stop),
                   "reward_risk": round(abs(read.target1 - read.entry) / abs(read.entry - read.stop), 2)}

    # 5. The risk engine's verdict on this as a practice order. Nothing is placed.
    verdict = check(Order(member_id, symbol, read.direction, lots, read.entry, read.stop, read.target1,
                          source="chart-check", paper=True), limits, state, rate)
    out["risk_label"] = verdict.label
    out["risk"]["checks"] = verdict.reasons or ["Within your limits."]
    if lots == 0:
        out["risk"]["checks"] = ["The stop is too far away for your risk limit, even at the smallest size."] + \
            [r for r in verdict.reasons if "smallest order" not in r]

    out["send_to_platform"] = {"enabled": False, "note": "Coming soon, after the licensed broker partner is in place."}
    return finish("plan", "Chart checked.")
