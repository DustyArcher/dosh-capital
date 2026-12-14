"""Trades that break the limits must be blocked. Plain code decides, never the AI."""
from risk import CONTRACTS, AccountState, MemberLimits, Order, check, normalise_symbol, position_size

EU = CONTRACTS["EURUSD"]
USD = MemberLimits(account_ccy="USD")
ACC = AccountState(balance=10_000, equity=10_000, peak_equity=10_000)


def order(**over):
    base = dict(member_id="D000", symbol="EURUSD", side="buy", lots=0.33, entry=1.0845,
                stop=1.0815, target=1.0905, source="dosh")
    return Order(**{**base, **over})


def test_page_example_sizes_to_033_lots_and_100_dollars():
    lots, money = position_size(10_000, 1.0, EU, 1.0845, 1.0815, 1.0)
    assert lots == 0.33
    assert money == 99.0


def test_sizing_rounds_down_never_up():
    lots, money = position_size(10_000, 1.0, EU, 1.0845, 1.0814, 1.0)   # 31 pips
    assert lots == 0.32 and money <= 100


def test_sizing_in_aud_uses_the_rate():
    # 1 USD = 1.50 AUD: 30 pips on 1 lot = $300 USD = $450 AUD; $100 AUD budget -> 0.22 lots
    lots, money = position_size(10_000, 1.0, EU, 1.0845, 1.0815, 1.5)
    assert lots == 0.22 and money <= 100


def test_too_wide_stop_gives_zero_lots():
    assert position_size(100, 1.0, EU, 1.0845, 1.0345, 1.0) == (0.0, 0.0)


def test_good_practice_trade_passes():
    v = check(order(), USD, ACC, 1.0)
    assert v.ok, v.reasons
    assert v.label == "PASS" and v.reward_risk == 2.0


def test_stop_all_blocks_everything():
    v = check(order(), MemberLimits(account_ccy="USD", stop_all=True), ACC, 1.0)
    assert not v.ok and "Stop all" in v.reasons[0]


def test_no_stop_is_blocked():
    v = check(order(stop=None), USD, ACC, 1.0)
    assert not v.ok and any("stop loss" in r for r in v.reasons)


def test_stop_on_wrong_side_is_blocked():
    assert not check(order(stop=1.0900), USD, ACC, 1.0).ok
    assert not check(order(side="sell", stop=1.0800, target=1.0700), USD, ACC, 1.0).ok


def test_too_much_risk_is_blocked():
    v = check(order(lots=1.0), USD, ACC, 1.0)    # $300 on a $10,000 account at 1%
    assert not v.ok and any("the limit is" in r for r in v.reasons)


def test_member_cannot_set_risk_above_hard_cap():
    assert MemberLimits(risk_per_trade_pct=10).risk_pct() == 2.0


def test_poor_reward_to_risk_is_blocked():
    v = check(order(target=1.0870), USD, ACC, 1.0)   # 25 pips reward for 30 risk
    assert not v.ok and any("Reward to risk" in r for r in v.reasons)


def test_market_not_allowed_is_blocked():
    v = check(order(symbol="NAS100", entry=20000, stop=19900, target=20300, lots=0.01),
              USD, ACC, 1.0)
    assert not v.ok and any("allowed markets" in r for r in v.reasons)


def test_real_money_needs_live_switch_and_member_yes():
    v = check(order(paper=False), USD, ACC, 1.0)
    assert not v.ok
    assert any("Practice account only" in r for r in v.reasons)
    assert any("confirm this exact order" in r for r in v.reasons)
    live = MemberLimits(account_ccy="USD", paper_only=False)
    assert not check(order(paper=False), live, ACC, 1.0).ok
    assert check(order(paper=False, confirmed_by_member=True), live, ACC, 1.0).ok


def test_daily_loss_and_drawdown_brakes():
    down_today = AccountState(balance=10_000, equity=9_700, peak_equity=10_000, today_pnl=-300)
    assert not check(order(), USD, down_today, 1.0).ok
    drawdown = AccountState(balance=9_000, equity=9_000, peak_equity=10_000)
    assert any("from its high" in r for r in check(order(lots=0.3), USD, drawdown, 1.0).reasons)


def test_too_many_open_trades():
    busy = AccountState(balance=10_000, equity=10_000, peak_equity=10_000, open_trades=5)
    assert not check(order(), USD, busy, 1.0).ok


def test_symbol_names_are_normalised():
    assert normalise_symbol("EUR/USD") == "EURUSD"
    assert normalise_symbol("xauusd.a") == "XAUUSD"
    assert normalise_symbol("Gold") == "XAUUSD"
    assert normalise_symbol("DOGE/USD") is None
