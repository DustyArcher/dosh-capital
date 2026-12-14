"""Connections the developer plugs in: live prices, candles, exchange rates,
the member's account and limits, and Dosh's own view of a market.

Each is a small interface. The `Broker...` classes are the places to connect
the real broker (for example BlackBull's API or the MT4 bridge). Until then
they refuse to run, so nothing silently uses made-up numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from risk import AccountState, MemberLimits


@dataclass
class Candle:
    time: datetime        # candle open time, UTC
    open: float
    high: float
    low: float
    close: float


@dataclass
class DoshView:
    direction: str        # "buy", "sell" or "none"
    note: str             # one sentence shown under "Dosh's view"


class PriceFeed(Protocol):
    def last_price(self, symbol: str) -> float: ...
    def candles(self, symbol: str, start: datetime, end: datetime, timeframe: str = "1h") -> list[Candle]: ...
    def rate(self, from_ccy: str, to_ccy: str) -> float: ...


class MemberAccounts(Protocol):
    def limits(self, member_id: str) -> MemberLimits: ...
    def state(self, member_id: str) -> AccountState: ...


class DoshViews(Protocol):
    def view(self, symbol: str, timeframe: str | None) -> DoshView | None: ...


class BrokerPriceFeed:
    """DEVELOPER: connect the broker's price API here (demo account first)."""

    def last_price(self, symbol: str) -> float:
        raise NotImplementedError("Connect the broker price feed (see dosh-agents/README.md).")

    def candles(self, symbol, start, end, timeframe="1h"):
        raise NotImplementedError("Connect the broker candle history (see dosh-agents/README.md).")

    def rate(self, from_ccy: str, to_ccy: str) -> float:
        if from_ccy == to_ccy:
            return 1.0
        raise NotImplementedError("Connect an exchange-rate source (see dosh-agents/README.md).")


class DatabaseMemberAccounts:
    """DEVELOPER: read the member's dashboard settings and account from the database."""

    def limits(self, member_id: str) -> MemberLimits:
        raise NotImplementedError("Read the member's limits from the database.")

    def state(self, member_id: str) -> AccountState:
        raise NotImplementedError("Read the member's balance and open trades from the broker or database.")


class DoshAgentViews:
    """DEVELOPER: return Dosh's latest analysis for the symbol from the Dosh agent."""

    def view(self, symbol, timeframe):
        return None   # no view yet: the page shows "Dosh hasn't looked at this market today"
