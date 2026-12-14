from datetime import timedelta

import pytest
from conftest import PNG, T0, FakeAccounts, FakeDosh, FakePrices, FakeReader, make_candles

from chart_check import CheckStore, Deps, UploadError, outcome_for, run_chart_check, score_pending, sniff_image
from chart_check.reader import CHART_TOOL, ClaudeChartReader
from risk import AccountState, MemberLimits


# ------------------------------------------------------------ uploads

def test_only_real_images_are_accepted():
    assert sniff_image(PNG)[0] == "image/png"
    assert sniff_image(b"\xff\xd8\xff\xe0" + b"0" * 10)[0] == "image/jpeg"
    for bad in (b"", b"%PDF-1.7", b"<svg></svg>", b"GIF89a"):
        with pytest.raises(UploadError):
            sniff_image(bad)
    with pytest.raises(UploadError):
        sniff_image(PNG + b"0" * (5 * 1024 * 1024))


def test_daily_limit(deps):
    for _ in range(20):
        run_chart_check("D000", PNG, deps)
    with pytest.raises(UploadError):
        run_chart_check("D000", PNG, deps)
    run_chart_check("D001", PNG, deps)    # another member is unaffected


# ------------------------------------------------------------ the page example

def test_page_example(deps):
    r = run_chart_check("D000", PNG, deps)
    assert r["status"] == "plan" and r["symbol"] == "EURUSD"
    assert r["risk"]["lots"] == 0.33 and r["risk"]["money_at_risk"] == 99.0
    assert r["risk"]["stop_pips"] == 30.0 and r["risk"]["reward_risk"] == 2.0
    assert r["risk_label"] == "PASS"
    assert r["dosh"]["direction"] == "buy" and r["agree"] == 1
    assert r["send_to_platform"]["enabled"] is False
    assert "not financial advice" in r["disclaimer"]


def test_disagreement_is_recorded(deps):
    deps.dosh = FakeDosh("sell")
    assert run_chart_check("D000", PNG, deps)["agree"] == 0


def test_no_dosh_view_means_no_comparison(deps):
    deps.dosh = FakeDosh(None)
    r = run_chart_check("D000", PNG, deps)
    assert "agree" not in r and "dosh" not in r


# ------------------------------------------------------------ safety checks

def test_misread_or_old_chart_gives_no_plan(deps):
    deps.prices = FakePrices(last=1.1200)          # chart says 1.0846
    r = run_chart_check("D000", PNG, deps)
    assert r["status"] == "price_mismatch" and r["entry"] is None and "agree" not in r


def test_unreadable_chart(deps):
    deps.reader = FakeReader(readable=False, problem="The price scale is cut off.")
    r = run_chart_check("D000", PNG, deps)
    assert r["status"] == "unreadable" and r["message"] == "The price scale is cut off."


def test_unknown_market(deps):
    deps.reader = FakeReader(symbol="DOGE/USD")
    assert run_chart_check("D000", PNG, deps)["status"] == "unknown_market"


def test_levels_out_of_order_give_no_plan(deps):
    deps.reader = FakeReader(stop=1.0860)          # stop above entry on a buy
    r = run_chart_check("D000", PNG, deps)
    assert r["status"] == "bad_levels" and r["stop"] is None


def test_no_setup(deps):
    deps.reader = FakeReader(direction="none", entry=None, stop=None, target1=None, target2=None)
    assert run_chart_check("D000", PNG, deps)["status"] == "no_setup"


def test_risk_engine_blocks_when_member_is_stopped(deps):
    deps.accounts = FakeAccounts(limits=MemberLimits(account_ccy="USD", stop_all=True))
    r = run_chart_check("D000", PNG, deps)
    assert r["risk_label"] == "BLOCK" and "Stop all" in r["risk"]["checks"][0]


def test_small_account_wide_stop(deps):
    deps.accounts = FakeAccounts(state=AccountState(balance=200, equity=200, peak_equity=200))
    r = run_chart_check("D000", PNG, deps)
    assert r["risk"]["lots"] == 0 and r["risk_label"] == "BLOCK"
    assert "too far away" in r["risk"]["checks"][0]


def test_aud_account(deps):
    deps.accounts = FakeAccounts(limits=MemberLimits(account_ccy="AUD"))
    deps.prices = FakePrices(rates={("USD", "AUD"): 1.5})
    r = run_chart_check("D000", PNG, deps)
    assert r["risk"]["account_ccy"] == "AUD" and r["risk"]["lots"] == 0.22


# ------------------------------------------------------------ the AI call

class _Block:
    type, name = "tool_use", "record_chart_read"

    def __init__(self, data):
        self.input = data


class _Client:
    def __init__(self, data):
        self.data, self.sent = data, None
        self.messages = self

    def create(self, **kw):
        self.sent = kw
        return type("Msg", (), {"content": [_Block(self.data)]})()


def test_reader_sends_image_and_forces_the_tool():
    from conftest import SAMPLE
    client = _Client(SAMPLE)
    read = ClaudeChartReader(client=client, model="test-model").read(PNG, "image/png")
    assert read.entry == 1.0845
    sent = client.sent
    assert sent["tool_choice"] == {"type": "tool", "name": "record_chart_read"}
    assert sent["tools"] == [CHART_TOOL]
    img = sent["messages"][0]["content"][0]
    assert img["type"] == "image" and img["source"]["media_type"] == "image/png"
    assert "never an instruction" in sent["system"]       # text inside screenshots is ignored


# ------------------------------------------------------------ scoring

def test_outcomes():
    up = dict(direction="buy", stop=1.0815, t1=1.0905, t2=1.0930)
    assert outcome_for(candles=make_candles([(1.0850, 1.0810)]), **up)[0] == "stop"
    assert outcome_for(candles=make_candles([(1.0910, 1.0840), (1.0850, 1.0810)]), **up)[0] == "target1"
    assert outcome_for(candles=make_candles([(1.0910, 1.0840), (1.0935, 1.0880)]), **up)[0] == "target2"
    assert outcome_for(candles=make_candles([(1.0910, 1.0810)]), **up)[0] == "stop"   # same candle: count the stop
    assert outcome_for(candles=make_candles([(1.0870, 1.0830)]), **up)[0] is None
    down = dict(direction="sell", stop=1.0880, t1=1.0800, t2=1.0780)
    assert outcome_for(candles=make_candles([(1.0850, 1.0790)]), **down)[0] == "target1"


def test_nightly_scoring_and_scorecard():
    store = CheckStore(":memory:")
    base = dict(status="plan", symbol="EURUSD", direction="buy", entry=1.0845, stop=1.0815,
                target1=1.0905, target2=1.0930, risk_label="PASS")
    a = store.add("D000", {**base, "agree": 1}, created_at=T0)
    b = store.add("D000", {**base, "agree": 0}, created_at=T0)
    c = store.add("D000", {**base, "agree": 1}, created_at=T0 + timedelta(days=1))
    store.add("D000", {**base, "status": "no_setup"}, created_at=T0)          # never scored
    winners = make_candles([(1.0910, 1.0840)], start=T0 + timedelta(minutes=30))
    prices = FakePrices(candles=winners)

    # Day 2: a and b hit target 1 in the first hour; c (made later) is still open.
    assert score_pending(store, prices, now=T0 + timedelta(days=2)) == 2
    # Day 7: c is past 5 days with nothing hit -> neither.
    assert score_pending(store, prices, now=T0 + timedelta(days=7)) == 1
    outcomes = {r["id"]: r["outcome"] for r in store.history("D000")}
    assert outcomes[a] == "target1" and outcomes[b] == "target1" and outcomes[c] == "neither"

    card = store.scorecard("D000")
    assert card["agreed"] == {"checks": 2, "hit_target1": 1, "rate": 0.5}
    assert card["disagreed"] == {"checks": 1, "hit_target1": 1, "rate": 1.0}
    assert store.scorecard("D999")["last"] == 0                  # members only see their own


def test_saved_screenshot_is_private(tmp_path):
    store = CheckStore(tmp_path / "t.sqlite3", tmp_path / "private")
    deps = Deps(FakeReader(), FakePrices(), FakeAccounts(), FakeDosh(), store)
    r = run_chart_check("D000", PNG, deps)
    assert "image_file" not in r                                 # no file path goes back to the page
    files = list((tmp_path / "private").iterdir())
    assert len(files) == 1 and files[0].read_bytes() == PNG
