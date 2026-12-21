"""Crypto backtest: does a simple trend or momentum rule beat holding?

Data: daily candles (UTC days) for every coin Robinhood offers, from Coinbase,
in backtest/data/crypto/<COIN>.csv (date,open,high,low,close,volume).

Signals use a day's close; trades happen at the next day's open. Each side of
a trade costs COST (Robinhood earns on the spread, so this is an estimate).

Strategies, each run over the same window:
  hold        buy every coin with enough history and hold it (equal weight)
  trend       per coin: own it only while close > its 50-day average
  rotation    each week, hold the top N coins by 30-day return among coins
              above their 50-day average, only while BTC is above its own
              50-day average; otherwise cash
  btc_trend   Bitcoin only, trend rule
"""
import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crypto"
STABLE = {"USDC", "USDG", "PAXG"}  # dollar and gold tokens: no trend to trade


def load():
    coins = {}
    for f in sorted(DATA.glob("*.csv")):
        if f.stem in STABLE:
            continue
        rows = list(csv.DictReader(open(f)))
        bars = {r["date"]: (float(r["open"]), float(r["close"]), float(r["volume"]) * float(r["close"]))
                for r in rows}
        if len(bars) >= 120:
            coins[f.stem] = bars
    return coins


def sma(vals, n):
    out, s = [None] * len(vals), 0.0
    for i, v in enumerate(vals):
        s += v
        if i >= n:
            s -= vals[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def stats(equity, days_per_year=365):
    rets = [equity[i] / equity[i - 1] - 1 for i in range(1, len(equity))]
    peak, mdd = equity[0], 0.0
    for v in equity:
        peak = max(peak, v)
        mdd = max(mdd, 1 - v / peak)
    yrs = len(rets) / days_per_year
    cagr = equity[-1] ** (1 / yrs) - 1 if yrs > 0 and equity[-1] > 0 else -1
    mu = sum(rets) / len(rets)
    sd = math.sqrt(sum((r - mu) ** 2 for r in rets) / len(rets)) or 1e-9
    return {"total": equity[-1] - 1, "cagr": cagr, "mdd": mdd,
            "sharpe": mu / sd * math.sqrt(days_per_year)}


def run(coins, dates, weights_fn, cost):
    """weights_fn(i) -> {coin: weight} decided at close of dates[i]; held from
    the open of dates[i+1]. Returns daily equity (marked at close)."""
    eq, held = [1.0], {}
    for i in range(len(dates) - 1):
        d, nd = dates[i], dates[i + 1]
        target = weights_fn(i)
        turnover = sum(abs(target.get(c, 0) - held.get(c, 0)) for c in set(target) | set(held))
        v = eq[-1] * (1 - turnover * cost)
        # close(d) -> open(nd) gap on old holdings, open(nd) -> close(nd) on new
        gap = sum(w * (coins[c][nd][0] / coins[c][d][1] - 1) for c, w in held.items()
                  if nd in coins[c] and d in coins[c])
        intra = sum(w * (coins[c][nd][1] / coins[c][nd][0] - 1) for c, w in target.items()
                    if nd in coins[c])
        # rebalance happens at the open: apply the gap to the pre-trade value
        v = v * (1 + gap) * (1 + intra) if held or target else v
        eq.append(v)
        held = target
    return eq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost", type=float, default=0.005)
    ap.add_argument("--sma", type=int, default=50)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--lookback", type=int, default=30)
    ap.add_argument("--min-dollar-vol", type=float, default=1e6)
    ap.add_argument("--out", default=str(ROOT.parent / "reports" / "crypto_backtest.md"))
    a = ap.parse_args()

    coins = load()
    dates = sorted(set().union(*[set(b) for b in coins.values()]))
    idx = {d: i for i, d in enumerate(dates)}
    closes, ma, mom, dv = {}, {}, {}, {}
    for c, bars in coins.items():
        cd = sorted(bars)
        cl = [bars[d][1] for d in cd]
        m = sma(cl, a.sma)
        v = sma([bars[d][2] for d in cd], 30)
        closes[c] = dict(zip(cd, cl))
        ma[c] = dict(zip(cd, m))
        dv[c] = dict(zip(cd, v))
        mom[c] = {cd[k]: cl[k] / cl[k - a.lookback] - 1 for k in range(a.lookback, len(cd))}

    start = idx[dates[0]] + 200  # warm-up so the averages exist for BTC
    dates = dates[start:]

    def above(c, d):
        return d in ma[c] and ma[c][d] is not None and closes[c][d] > ma[c][d]

    def liquid(c, d):
        return dv[c].get(d) is not None and dv[c][d] >= a.min_dollar_vol

    def hold_fn(i):
        live = [c for c in coins if dates[i] in coins[c] and dates[-1] in coins[c]]
        return {c: 1 / len(live) for c in live} if live else {}

    first_hold = {}

    def hold_static(i):  # buy once at the start, then just hold the same basket
        if not first_hold:
            first_hold.update(hold_fn(i))
        return {c: w for c, w in first_hold.items() if dates[i] in coins[c]}

    def trend_fn(i):
        d = dates[i]
        live = [c for c in coins if d in coins[c] and liquid(c, d)]
        pick = [c for c in live if above(c, d)]
        return {c: 1 / len(live) for c in pick} if live else {}

    last = {}

    def rot_fn(i):
        d = dates[i]
        if i % 7 and last:
            return {c: w for c, w in last.items() if d in coins[c]}
        last.clear()
        if not above("BTC", d):
            return {}
        cands = [c for c in coins if d in mom[c] and above(c, d) and liquid(c, d)]
        cands.sort(key=lambda c: mom[c][d], reverse=True)
        pick = cands[: a.top]
        last.update({c: 1 / a.top for c in pick})
        return dict(last)

    def btc_hold(i):
        return {"BTC": 1.0}

    def btc_trend(i):
        return {"BTC": 1.0} if above("BTC", dates[i]) else {}

    def majors_trend(i):
        pick = [c for c in ("BTC", "ETH") if above(c, dates[i])]
        return {c: 0.5 for c in pick}

    res = {
        "Hold every coin (bought at start)": run(coins, dates, hold_static, a.cost),
        f"Trend, every coin (above {a.sma}-day)": run(coins, dates, trend_fn, a.cost),
        f"Rotation, top {a.top} by {a.lookback}-day return": run(coins, dates, rot_fn, a.cost),
        "Hold Bitcoin": run(coins, dates, btc_hold, a.cost),
        f"Bitcoin trend (above {a.sma}-day)": run(coins, dates, btc_trend, a.cost),
        "Bitcoin + Ethereum trend, half each": run(coins, dates, majors_trend, a.cost),
    }

    # per-coin: trend vs hold over each coin's own history
    per = []
    for c in coins:
        cd = [d for d in dates if d in coins[c]]
        if len(cd) < 120:
            continue
        h = run(coins, cd, lambda i, c=c: {c: 1.0}, a.cost)
        t = run(coins, cd, lambda i, c=c, cd=cd: {c: 1.0} if above(c, cd[i]) else {}, a.cost)
        per.append((c, cd[0], stats(h), stats(t)))

    # by year for the portfolio strategies
    years = sorted({d[:4] for d in dates})
    L = [f"# Crypto backtest ({dates[0]} to {dates[-1]})", "",
         f"{len(coins)} coins Robinhood offers (stablecoins and gold token left out), daily "
         f"candles (Coinbase, or Binance where Coinbase had none). Signal at the close, trade at the next open, "
         f"{a.cost*100:.1f}% cost per side. Coins need $"
         f"{a.min_dollar_vol/1e6:.0f}M average daily trading to be bought by the "
         "trend and rotation rules. Coins that were delisted before today are not in the "
         "data, so every result here is somewhat flattered (survivorship).", "",
         "## Whole portfolio", "",
         "| Strategy | Total return | Per year | Worst drop | Sharpe |",
         "|---|---|---|---|---|"]
    for k, eq in res.items():
        s = stats(eq)
        L.append(f"| {k} | {s['total']*100:+.0f}% | {s['cagr']*100:+.0f}% | "
                 f"−{s['mdd']*100:.0f}% | {s['sharpe']:.2f} |")
    L += ["", "## By calendar year", "",
          "| Strategy | " + " | ".join(years) + " |", "|---|" + "---|" * len(years)]
    for k, eq in res.items():
        cells = []
        for y in years:
            ix = [i for i, d in enumerate(dates) if d[:4] == y]
            a0, a1 = eq[max(ix[0] - 1, 0)], eq[ix[-1]]
            cells.append(f"{(a1/a0-1)*100:+.0f}%")
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    better = sum(1 for p in per if p[3]["total"] > p[2]["total"])
    smaller_dd = sum(1 for p in per if p[3]["mdd"] < p[2]["mdd"])
    L += ["", "## Each coin: trend rule vs holding", "",
          f"Trend beat holding on {better} of {len(per)} coins and had a smaller worst drop "
          f"on {smaller_dd}.", "",
          "| Coin | Data from | Hold | Hold worst drop | Trend | Trend worst drop |",
          "|---|---|---|---|---|---|"]
    for c, d0, h, t in sorted(per, key=lambda p: p[3]["total"], reverse=True):
        L.append(f"| {c} | {d0} | {h['total']*100:+.0f}% | −{h['mdd']*100:.0f}% | "
                 f"{t['total']*100:+.0f}% | −{t['mdd']*100:.0f}% |")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L[:20]))


if __name__ == "__main__":
    main()
