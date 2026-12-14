"""Fakes so the tests run with no AI key, no broker and no member data."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chart_check import Candle, ChartRead, CheckStore, Deps, DoshView  # noqa: E402
from risk import AccountState, MemberLimits  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
T0 = datetime(2026, 12, 14, 0, 0, tzinfo=timezone.utc)

# The same example as the AI Advisor page: EUR/USD 4h, $10,000 account, 1% risk.
SAMPLE = dict(readable=True, symbol="EUR/USD", timeframe="4h", last_price=1.0846, trend="up",
              support=[1.0820], resistance=[1.0905], direction="buy",
              entry=1.0845, stop=1.0815, target1=1.0905, target2=1.0930,
              reason="Uptrend pulling back to support.")


class FakeReader:
    def __init__(self, **over):
        self.data = {**SAMPLE, **over}
        self.calls = 0

    def read(self, image, media_type):
        self.calls += 1
        return ChartRead.from_dict(self.data)


class FakePrices:
    def __init__(self, last=1.0846, candles=None, rates=None):
        self.last, self._candles, self.rates = last, candles or [], rates or {}

    def last_price(self, symbol):
        return self.last

    def candles(self, symbol, start, end, timeframe="1h"):
        return [c for c in self._candles if start <= c.time <= end]

    def rate(self, a, b):
        return 1.0 if a == b else self.rates[(a, b)]


class FakeAccounts:
    def __init__(self, limits=None, state=None):
        self._l = limits or MemberLimits(account_ccy="USD")
        self._s = state or AccountState(balance=10_000, equity=10_000, peak_equity=10_000)

    def limits(self, m):
        return self._l

    def state(self, m):
        return self._s


class FakeDosh:
    def __init__(self, direction="buy"):
        self.direction = direction

    def view(self, symbol, tf):
        if self.direction is None:
            return None
        return DoshView(self.direction, "Agrees the trend is up. Waits for a 4-hour close above 1.0850.")


def make_candles(rows, start=T0):
    """rows: list of (high, low); one candle per hour."""
    return [Candle(start + timedelta(hours=i), (h + l) / 2, h, l, (h + l) / 2) for i, (h, l) in enumerate(rows)]


@pytest.fixture
def deps():
    return Deps(reader=FakeReader(), prices=FakePrices(), accounts=FakeAccounts(),
                dosh=FakeDosh(), store=CheckStore(":memory:"))
