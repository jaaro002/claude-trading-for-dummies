#!/usr/bin/env python3
"""Momentum backtest on NASDAQ 100 stocks with fractional shares (monthly bars).

Data: backtest/data/ndx/<SYMBOL>.csv (month,open,close), split-adjusted, no
dividends, from Robinhood. The universe is the index's CURRENT members, so
stocks that fell out of the index are missing (survivorship bias): every
strategy here looks better than it would have in real time. The honest
comparison is a strategy against the equal-weight universe, which carries the
same bias.

Timing: signals use a month's close; trades happen at the next month's open
and are held until the open of the month after. Fractional shares, so every
position gets exactly its target weight. COST is charged on every dollar
traded, per side.

Strategies:
  qqq            buy and hold QQQ
  universe       equal weight every member with data (rebalanced monthly)
  winners        each January buy last calendar year's top 10, hold 12 months
                 (the "best stocks of last year" list)
  mom_N          each month hold the top N by 12-month return, skipping the
                 latest month (12-1 momentum)
  mom_N_trend    same, but only stocks above their 10-month average, and all
                 cash when QQQ is below its own 10-month average
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "ndx"
COST = 0.001


def load(dropouts=False, listed_by=None):
    """dropouts: add former members (backtest/data/ndx_dropouts).
    listed_by: keep only stocks trading by this month (drops later IPOs,
    which are in the list mainly because they succeeded)."""
    px = {}
    dirs = [DATA] + ([ROOT / "data" / "ndx_dropouts"] if dropouts else [])
    for d in dirs:
        for f in sorted(d.glob("*.csv")):
            rows = list(csv.DictReader(f.open()))
            if listed_by and f.stem != "QQQ" and rows[0]["month"] > listed_by:
                continue
            px[f.stem] = {r["month"]: (float(r["open"]), float(r["close"])) for r in rows}
    months = sorted(px["QQQ"])
    return px, months


def sma_close(s, months, i, n):
    vals = [s[m][1] for m in months[i - n + 1:i + 1] if m in s]
    return sum(vals) / n if len(vals) == n else None


def ret(s, months, i, back, skip=0):
    a, b = months[i - back], months[i - skip]
    if a in s and b in s:
        return s[b][1] / s[a][1] - 1
    return None


def run(px, months, pick):
    """pick(i) -> dict symbol->weight decided at close of months[i]."""
    eq, curve, held = 1.0, [], {}
    for i in range(13, len(months) - 2):
        target = pick(i)
        turnover = sum(abs(target.get(k, 0) - held.get(k, 0)) for k in set(target) | set(held))
        eq *= 1 - COST * turnover
        m1, m2 = months[i + 1], months[i + 2]
        g, new = 0.0, {}
        for k, w in target.items():
            s = px[k]
            if m1 in s and m2 in s:
                r = s[m2][0] / s[m1][0] - 1
            elif m1 in s:  # last bar: hold to its close
                r = s[m1][1] / s[m1][0] - 1
            else:
                r = 0.0
            g += w * r
            new[k] = w * (1 + r)
        eq *= 1 + g
        tot = sum(new.values()) + (1 - sum(target.values()))
        held = {k: v / tot for k, v in new.items()} if tot else {}
        curve.append((m2, eq))
    return curve


def stats(curve):
    years = len(curve) / 12
    cagr = curve[-1][1] ** (1 / years) - 1
    peak, mdd = 0, 0
    for _, v in curve:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    by_year, prev = {}, 1.0
    for m, v in curve:
        by_year[m[:4]] = v
    yr, last = {}, 1.0
    for y in sorted(by_year):
        yr[y] = by_year[y] / last - 1
        last = by_year[y]
    return dict(total=curve[-1][1] - 1, cagr=cagr, mdd=mdd, years=yr, start=curve[0][0], end=curve[-1][0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT.parent / "reports" / "momentum_backtest.md"))
    a = ap.parse_args()
    variants = [("A. current members only", load()),
                ("B. plus 36 former members", load(dropouts=True)),
                ("C. B, only stocks listed by 2016-04", load(dropouts=True, listed_by="2016-04"))]
    summary = []
    for label, (px, months) in variants:
        res, names = evaluate(px, months)
        summary.append((label, len(names), res))
    px, months = variants[2][1]
    res, names = evaluate(px, months)
    report(a.out, summary, res, px, months, names)


def evaluate(px, months):
    qqq = px["QQQ"]
    names = [k for k in px if k != "QQQ"]

    def universe(i):
        live = [k for k in names if months[i] in px[k] and months[i + 1] in px[k]]
        return {k: 1 / len(live) for k in live}

    def mom(n, trend):
        def pick(i):
            if trend:
                q = sma_close(qqq, months, i, 10)
                if q is None or qqq[months[i]][1] < q:
                    return {}
            sc = []
            for k in names:
                s = px[k]
                if months[i + 1] not in s:
                    continue
                r = ret(s, months, i, 12, 1)
                if r is None:
                    continue
                if trend:
                    avg = sma_close(s, months, i, 10)
                    if avg is None or s[months[i]][1] < avg:
                        continue
                sc.append((r, k))
            top = [k for _, k in sorted(sc, reverse=True)[:n]]
            return {k: 1 / n for k in top}  # unfilled slots stay in cash
        return pick

    state = {"hold": {}}

    def winners(i):
        if months[i][5:] == "12":  # at December close, pick the year's best
            sc = []
            for k in names:
                s = px[k]
                if months[i + 1] in s and months[i - 12] in s:
                    sc.append((s[months[i]][1] / s[months[i - 12]][1] - 1, k))
            state["hold"] = {k: 0.1 for _, k in sorted(sc, reverse=True)[:10]}
        return state["hold"]

    strategies = {
        "qqq": lambda i: {"QQQ": 1.0},
        "universe": universe,
        "winners": winners,
        "mom_5": mom(5, False),
        "mom_10": mom(10, False),
        "mom_5_trend": mom(5, True),
        "mom_10_trend": mom(10, True),
    }
    return {k: stats(run(px, months, f)) for k, f in strategies.items()}, names


def report(out, summary, res, px, months, names):
    qqq = px["QQQ"]

    # what the trend rule would hold now (decided at the last month's close)
    i = len(months) - 1
    q_avg = sma_close(qqq, months, i, 10)
    market_on = qqq[months[i]][1] >= q_avg
    now = []
    for k in names:
        s = px[k]
        r, avg = ret(s, months, i, 12, 1), sma_close(s, months, i, 10)
        if r is not None and avg is not None and s[months[i]][1] >= avg:
            now.append((r, k, s[months[i]][1], avg))
    now.sort(reverse=True)

    keys = list(res)
    lines = ["# NASDAQ 100 momentum backtest (fractional shares)", "",
             f"Window: {res['qqq']['start']} to {res['qqq']['end']}, monthly, cost {COST:.1%} per side.",
             "Prices are split-adjusted without dividends. No version is free of survivorship",
             "bias (delisted and acquired former members have no data), so read each",
             "strategy against `universe` in the same row, not against QQQ.", "",
             "## Per year (worst drawdown) under three universes", "",
             "| Universe | Stocks | " + " | ".join(keys) + " |", "|---" * (len(keys) + 2) + "|"]
    for label, n, r in summary:
        lines.append(f"| {label} | {n} | " + " | ".join(
            f"{r[k]['cagr']:+.0%} ({r[k]['mdd']:.0%})" for k in keys) + " |")
    lines += ["", "Detail below uses universe C, the least flattered.", "",
              "| Strategy | Total | Per year | Worst drawdown |", "|---|---|---|---|"]
    for k, r in res.items():
        lines.append(f"| {k} | {r['total']:+.0%} | {r['cagr']:+.1%} | {r['mdd']:.0%} |")
    yrs = sorted(res["qqq"]["years"])
    lines += ["", "## By year", "", "| Year | " + " | ".join(res) + " |",
              "|---" * (len(res) + 1) + "|"]
    for y in yrs:
        lines.append(f"| {y} | " + " | ".join(f"{res[k]['years'].get(y, 0):+.0%}" for k in res) + " |")
    lines += ["", f"## Signal at the {months[i]} close", "",
              f"QQQ {qqq[months[i]][1]:.2f} vs its 10-month average {q_avg:.2f}: "
              f"market filter {'ON (invested)' if market_on else 'OFF (cash)'}.", "",
              "Top 10 by 12-1 month return among stocks above their 10-month average:", "",
              "| Symbol | 12-1 month return | Close | 10-month avg |", "|---|---|---|---|"]
    for r, k, c, av in now[:10]:
        lines.append(f"| {k} | {r:+.0%} | {c:.2f} | {av:.2f} |")
    Path(out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
