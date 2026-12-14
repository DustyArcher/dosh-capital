"""The DoshCapital risk engine: plain code, no AI.

Every order from Dosh, Dash, Dusti or Chart Check passes through `check()`.
The answer is PASS or BLOCK with plain-English reasons. The AI never gets the
final say on money.

Contract details below are typical values. Before going live, the developer
replaces them with the broker's own contract specifications.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

# ---------------------------------------------------------------- contracts


@dataclass(frozen=True)
class Contract:
    symbol: str
    contract_size: float   # units per 1 standard lot
    pip_size: float        # the price step traders call "1 pip"
    quote_ccy: str         # currency the price is quoted in
    min_lot: float = 0.01
    lot_step: float = 0.01


CONTRACTS: dict[str, Contract] = {
    c.symbol: c
    for c in [
        Contract("EURUSD", 100_000, 0.0001, "USD"),
        Contract("GBPUSD", 100_000, 0.0001, "USD"),
        Contract("AUDUSD", 100_000, 0.0001, "USD"),
        Contract("NZDUSD", 100_000, 0.0001, "USD"),
        Contract("USDJPY", 100_000, 0.01, "JPY"),
        Contract("USDCAD", 100_000, 0.0001, "CAD"),
        Contract("USDCHF", 100_000, 0.0001, "CHF"),
        Contract("XAUUSD", 100, 0.1, "USD"),      # gold: 1 lot = 100 oz
        Contract("NAS100", 1, 1.0, "USD"),        # index CFD: check the broker's size
    ]
}


def normalise_symbol(raw: str | None) -> str | None:
    """'EUR/USD', 'eur usd', 'EURUSD.a' -> 'EURUSD'. Unknown -> None."""
    if not raw:
        return None
    s = "".join(ch for ch in raw.upper().split(".")[0] if ch.isalnum())
    aliases = {"GOLD": "XAUUSD", "XAU": "XAUUSD", "NASDAQ": "NAS100", "US100": "NAS100", "USTEC": "NAS100"}
    s = aliases.get(s, s)
    return s if s in CONTRACTS else None


# ---------------------------------------------------------------- member settings


HARD_MAX_RISK_PCT = 2.0   # no member setting can go above this


@dataclass
class MemberLimits:
    """The member's own settings from the dashboard, with safe defaults."""
    account_ccy: str = "AUD"
    risk_per_trade_pct: float = 1.0
    max_lots: float = 1.0
    max_open_trades: int = 5
    daily_loss_limit_pct: float = 3.0
    max_drawdown_pct: float = 10.0
    min_reward_risk: float = 1.5
    allowed_symbols: tuple[str, ...] = ("EURUSD", "GBPUSD", "AUDUSD", "USDJPY", "XAUUSD")
    paper_only: bool = True        # practice money until the member and DoshCapital switch live on
    stop_all: bool = False         # the dashboard's Stop all switch

    def risk_pct(self) -> float:
        return max(0.0, min(self.risk_per_trade_pct, HARD_MAX_RISK_PCT))


@dataclass
class AccountState:
    balance: float
    equity: float
    peak_equity: float
    today_pnl: float = 0.0
    open_trades: int = 0


@dataclass
class Order:
    member_id: str
    symbol: str
    side: str                 # "buy" or "sell"
    lots: float
    entry: float
    stop: float | None
    target: float | None
    source: str               # "dosh", "dash", "dusti" or "chart-check"
    paper: bool = True
    confirmed_by_member: bool = False


@dataclass
class Verdict:
    ok: bool
    reasons: list[str] = field(default_factory=list)
    dollar_risk: float = 0.0
    reward_risk: float | None = None

    @property
    def label(self) -> str:
        return "PASS" if self.ok else "BLOCK"


# ---------------------------------------------------------------- maths


def risk_per_lot(contract: Contract, entry: float, stop: float, quote_to_account: float) -> float:
    """Money lost on 1 lot if the stop is hit, in the account currency."""
    return abs(entry - stop) * contract.contract_size * quote_to_account


def position_size(equity: float, risk_pct: float, contract: Contract,
                  entry: float, stop: float, quote_to_account: float) -> tuple[float, float]:
    """Lots for a given % risk, rounded DOWN to the broker's lot step.

    Returns (lots, money at risk). lots is 0 when even the smallest lot
    would risk more than allowed.
    """
    per_lot = risk_per_lot(contract, entry, stop, quote_to_account)
    if per_lot <= 0:
        return 0.0, 0.0
    budget = equity * min(risk_pct, HARD_MAX_RISK_PCT) / 100
    steps = math.floor(budget / per_lot / contract.lot_step + 1e-9)
    lots = round(steps * contract.lot_step, 2)
    if lots < contract.min_lot:
        return 0.0, 0.0
    return lots, round(lots * per_lot, 2)


def pips(contract: Contract, a: float, b: float) -> float:
    return round(abs(a - b) / contract.pip_size, 1)


# ---------------------------------------------------------------- the check


def check(order: Order, limits: MemberLimits, state: AccountState, quote_to_account: float) -> Verdict:
    """PASS or BLOCK, with every reason it failed."""
    if limits.stop_all:
        return Verdict(False, ["Stop all is on. No trades until the member switches it off."])

    reasons: list[str] = []
    contract = CONTRACTS.get(order.symbol)
    if contract is None:
        return Verdict(False, [f"{order.symbol} is not a market DoshCapital trades."])
    if order.symbol not in limits.allowed_symbols:
        reasons.append(f"{order.symbol} is not in this member's allowed markets.")
    if order.side not in ("buy", "sell"):
        reasons.append("The order must be a buy or a sell.")

    # Every trade needs a stop on the right side, and a target.
    long = order.side == "buy"
    stop_ok = target_ok = False
    if order.stop is None:
        reasons.append("Every trade needs a stop loss.")
    elif (long and order.stop >= order.entry) or (not long and order.stop <= order.entry):
        reasons.append("The stop is on the wrong side of the entry.")
    else:
        stop_ok = True
    if order.target is None:
        reasons.append("Every trade needs a target.")
    elif (long and order.target <= order.entry) or (not long and order.target >= order.entry):
        reasons.append("The target is on the wrong side of the entry.")
    else:
        target_ok = True

    # Practice money first; real money only with the member's yes.
    if not order.paper and limits.paper_only:
        reasons.append("Live trading is not switched on for this member. Practice account only.")
    if not order.paper and not order.confirmed_by_member:
        reasons.append("Real-money orders need the member to confirm this exact order.")

    # Size and money at risk.
    dollar_risk, rr = 0.0, None
    if order.lots <= 0 or order.lots < contract.min_lot:
        reasons.append(f"The smallest order is {contract.min_lot} lots.")
    if order.lots > limits.max_lots:
        reasons.append(f"{order.lots} lots is above this member's limit of {limits.max_lots}.")
    if stop_ok:
        dollar_risk = round(order.lots * risk_per_lot(contract, order.entry, order.stop, quote_to_account), 2)
        allowed = state.equity * limits.risk_pct() / 100
        if dollar_risk > allowed * 1.01:   # 1% leeway for lot rounding
            reasons.append(f"Risks {dollar_risk:,.2f} {limits.account_ccy}; the limit is "
                           f"{allowed:,.2f} ({limits.risk_pct():g}% of the account).")
        if target_ok:
            rr = round(abs(order.target - order.entry) / abs(order.entry - order.stop), 2)
            if rr < limits.min_reward_risk:
                reasons.append(f"Reward to risk is {rr:g} : 1; the minimum is {limits.min_reward_risk:g} : 1.")

    # Account-level brakes.
    if state.open_trades >= limits.max_open_trades:
        reasons.append(f"Already {state.open_trades} open trades; the limit is {limits.max_open_trades}.")
    if state.today_pnl <= -state.balance * limits.daily_loss_limit_pct / 100:
        reasons.append(f"Today's loss has reached the {limits.daily_loss_limit_pct:g}% daily limit.")
    if state.peak_equity > 0 and (state.peak_equity - state.equity) / state.peak_equity * 100 >= limits.max_drawdown_pct:
        reasons.append(f"The account is down {limits.max_drawdown_pct:g}% or more from its high. Trading pauses.")

    return Verdict(not reasons, reasons, dollar_risk, rr)
