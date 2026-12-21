import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "risk"))
import risk_wall as rw  # noqa: E402

LIMITS = json.loads((ROOT / "risk" / "limits.json").read_text())
ACCT = LIMITS["allowed_account"]
NOW = datetime(2026, 12, 16, 12, 0, tzinfo=ZoneInfo("America/New_York"))


def row(d, sym, side, qty, px):
    return {"date": d, "symbol": sym, "side": side, "quantity": str(qty), "price": str(px)}


def buy(**kw):
    a = {"account_number": ACCT, "symbol": "SGHC", "side": "buy", "type": "limit",
         "quantity": "1", "limit_price": "10.90"}
    a.update(kw)
    return a


def test_clean_buy_passes():
    assert rw.check(rw.EQUITY_ORDER, buy(), LIMITS, [], NOW) == []


def test_wrong_account_blocked():
    assert rw.check(rw.EQUITY_ORDER, buy(account_number="5SG83589"), LIMITS, [], NOW)


def test_missing_account_blocked():
    a = buy()
    del a["account_number"]
    assert rw.check(rw.EQUITY_ORDER, a, LIMITS, [], NOW)


def test_crypto_and_options_blocked():
    assert rw.check("mcp__Robinhood__place_crypto_order", {}, LIMITS, [], NOW)  # no account/symbol
    assert rw.check("mcp__Robinhood__place_option_order", {}, LIMITS, [], NOW)


def test_market_and_dollar_and_fractional_buys_blocked():
    assert rw.check(rw.EQUITY_ORDER, buy(type="market"), LIMITS, [], NOW)
    assert rw.check(rw.EQUITY_ORDER, buy(quantity=None, dollar_amount="10"), LIMITS, [], NOW)
    assert rw.check(rw.EQUITY_ORDER, buy(quantity="0.5"), LIMITS, [], NOW)


def test_price_range_and_size():
    assert rw.check(rw.EQUITY_ORDER, buy(limit_price="2.50"), LIMITS, [], NOW)
    assert rw.check(rw.EQUITY_ORDER, buy(limit_price="25"), LIMITS, [], NOW)
    assert rw.check(rw.EQUITY_ORDER, buy(quantity="5", limit_price="15"), LIMITS, [], NOW)


def test_position_count_limit():
    n = LIMITS["max_open_positions"]
    rows = [row("2026-12-15", f"S{i}", "buy", 1, 10) for i in range(n - 1)]
    assert rw.check(rw.EQUITY_ORDER, buy(), LIMITS, rows, NOW) == []
    rows.append(row("2026-12-15", "LAST", "buy", 1, 10))
    assert rw.check(rw.EQUITY_ORDER, buy(), LIMITS, rows, NOW)


def test_short_sell_blocked():
    assert rw.check(rw.EQUITY_ORDER, buy(side="sell_short"), LIMITS, [], NOW)


def test_fourth_day_trade_blocked_third_allowed():
    rows = [
        row("2026-12-14", "A", "buy", 1, 5), row("2026-12-14", "A", "sell", 1, 5),
        row("2026-12-15", "B", "buy", 1, 5), row("2026-12-15", "B", "sell", 1, 5),
        row("2026-12-16", "C", "buy", 1, 5),
    ]
    sell_c = {"account_number": ACCT, "symbol": "C", "side": "sell", "type": "market", "quantity": "1"}
    assert rw.check(rw.EQUITY_ORDER, sell_c, LIMITS, rows, NOW) == []  # 3rd
    rows += [row("2026-12-16", "C", "sell", 1, 5), row("2026-12-16", "D", "buy", 1, 5)]
    sell_d = dict(sell_c, symbol="D")
    assert rw.check(rw.EQUITY_ORDER, sell_d, LIMITS, rows, NOW)  # 4th


def test_oco_stop_limits():
    rows = [row("2026-12-15", "WT", "buy", 1, 17.67)]
    ok = {"account_number": ACCT, "symbol": "WT", "side": "sell", "quantity": "1",
          "take_profit_limit_price": "19.44", "stop_loss_stop_price": "16.79"}
    assert rw.check(rw.OCO_ORDER, ok, LIMITS, rows, NOW) == []
    wide = dict(ok, stop_loss_stop_price="15.00")
    assert rw.check(rw.OCO_ORDER, wide, LIMITS, rows, NOW)
    assert rw.check(rw.OCO_ORDER, ok, LIMITS, [], NOW)  # nothing to protect


def test_hook_exit_codes():
    script = str(ROOT / "risk" / "risk_wall.py")
    ok = subprocess.run([sys.executable, "-I", script], input=json.dumps(
        {"tool_name": "mcp__Robinhood__get_equity_quotes", "tool_input": {}}),
        capture_output=True, text=True)
    assert ok.returncode == 0
    bad = subprocess.run([sys.executable, "-I", script], input=json.dumps(
        {"tool_name": "mcp__Robinhood__place_crypto_order", "tool_input": {}}),
        capture_output=True, text=True)
    assert bad.returncode == 2 and "BLOCKED" in bad.stderr
    junk = subprocess.run([sys.executable, "-I", script], input="not json",
                          capture_output=True, text=True)
    assert junk.returncode == 2


def test_kill_switch_blocks_buys_not_sells():
    assert rw.check(rw.EQUITY_ORDER, buy(), LIMITS, [], NOW, halted=True)
    rows = [row("2026-12-15", "WT", "buy", 1, 17.67)]
    sell = {"account_number": ACCT, "symbol": "WT", "side": "sell", "type": "market", "quantity": "1"}
    assert rw.check(rw.EQUITY_ORDER, sell, LIMITS, rows, NOW, halted=True) == []
    oco = {"account_number": ACCT, "symbol": "WT", "side": "sell", "quantity": "1",
           "take_profit_limit_price": "19.44", "stop_loss_stop_price": "16.79"}
    assert rw.check(rw.OCO_ORDER, oco, LIMITS, rows, NOW, halted=True) == []


SIG = {"generated_at": "2026-12-16T10:00:00-05:00",
       "coins": {"BTC": {"above": True}, "ETH": {"above": False}}}


def cbuy(**kw):
    a = {"rhs_account_number": ACCT, "symbol": "BTC", "side": "buy", "type": "market",
         "dollar_amount": "10"}
    a.update(kw)
    return a


def test_crypto_buy_passes_only_on_fresh_uptrend_signal():
    assert rw.check(rw.CRYPTO_ORDER, cbuy(), LIMITS, [], NOW, signal=SIG) == []
    assert rw.check(rw.CRYPTO_ORDER, cbuy(symbol="ETH-USD"), LIMITS, [], NOW, signal=SIG)
    assert rw.check(rw.CRYPTO_ORDER, cbuy(), LIMITS, [], NOW, signal=None)
    stale = dict(SIG, generated_at="2026-12-14T10:00:00-05:00")
    assert rw.check(rw.CRYPTO_ORDER, cbuy(), LIMITS, [], NOW, signal=stale)


def test_crypto_only_btc_eth_and_right_account():
    assert rw.check(rw.CRYPTO_ORDER, cbuy(symbol="DOGE"), LIMITS, [], NOW, signal=SIG)
    assert rw.check(rw.CRYPTO_ORDER, cbuy(rhs_account_number="120835897"), LIMITS, [], NOW, signal=SIG)
    assert rw.check(rw.CRYPTO_ORDER, cbuy(rhs_account_number=None), LIMITS, [], NOW, signal=SIG)


def test_crypto_size_caps_and_order_shape():
    assert rw.check(rw.CRYPTO_ORDER, cbuy(dollar_amount="13"), LIMITS, [], NOW, signal=SIG)
    held = [row("2026-12-15", "BTC-USD", "buy", "0.0002", 50000)]  # $10 held
    assert rw.check(rw.CRYPTO_ORDER, cbuy(dollar_amount="3"), LIMITS, held, NOW, signal=SIG)
    assert rw.check(rw.CRYPTO_ORDER, cbuy(dollar_amount="2"), LIMITS, held, NOW, signal=SIG) == []
    assert rw.check(rw.CRYPTO_ORDER, cbuy(dollar_amount=None, quantity="0.0001"), LIMITS, [], NOW, signal=SIG)
    assert rw.check(rw.CRYPTO_ORDER, cbuy(type="stop_limit"), LIMITS, [], NOW, signal=SIG)


def test_crypto_sells_allowed_when_halted_or_in_downtrend():
    held = [row("2026-12-15", "ETH-USD", "buy", "0.005", 2000)]
    sell = cbuy(symbol="ETH", side="sell", dollar_amount=None, quantity="0.005")
    assert rw.check(rw.CRYPTO_ORDER, sell, LIMITS, held, NOW, halted=True, signal=None) == []
    assert rw.check(rw.CRYPTO_ORDER, cbuy(), LIMITS, [], NOW, halted=True, signal=SIG)


def test_crypto_does_not_use_a_stock_slot():
    rows = [row("2026-12-15", s, "buy", 1, 10) for s in ("WT", "AG", "KGC", "PR")]
    rows.append(row("2026-12-15", "BTC-USD", "buy", "0.0002", 50000))
    assert rw.check(rw.EQUITY_ORDER, buy(), LIMITS, rows, NOW) == []
