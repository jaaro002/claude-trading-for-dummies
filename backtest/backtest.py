#!/usr/bin/env python3
"""Backtest the rebound-entry + bracket-exit rules on daily bars.

Signal (at a day's close): close 8–20% below its 50-day average, 14-day RSI
30–45, and close above the prior day's high. Entry at the next day's open.
Exit: +10% take profit, −5% stop, or the close of the 10th trading day.
When a day's range touches both, the stop is assumed to hit first. A gap
through either level fills at the open. A round-trip cost is charged.

Two views:
  * every signal traded independently (the rules' raw edge), against a
    baseline of the same exits entered on every day (no signal);
  * one position at a time across the universe, compounding, as the desk
    actually trades (when several names signal, the lowest RSI is taken).

Usage: python3 -I backtest/backtest.py [--data backtest/data] [--out reports/backtest.md]
"""
from __future__ import annotations

import argparse
import csv
import statistics
from dataclasses import dataclass
from pathlib import Path

P = dict(sma=50, rsi=14, below_min=0.08, below_max=0.20, rsi_min=30.0, rsi_max=45.0,
         tp=0.10, sl=0.05, max_hold=10, cost=0.001)


@dataclass
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float


@dataclass
class Trade:
    symbol: str
    signal_date: str
    entry_date: str
    exit_date: str
    entry: float
    exit: float
    reason: str
    rsi: float

    @property
    def ret(self) -> float:
        return self.exit / self.entry - 1 - P["cost"]


def load(path: Path) -> list[Bar]:
    with path.open() as fh:
        return [Bar(r["date"], float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
                for r in csv.DictReader(fh)]


def rsi_series(closes: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = [max(closes[i] - closes[i - 1], 0) for i in range(1, n + 1)]
    losses = [max(closes[i - 1] - closes[i], 0) for i in range(1, n + 1)]
    ag, al = sum(gains) / n, sum(losses) / n
    for i in range(n, len(closes)):
        if i > n:
            ch = closes[i] - closes[i - 1]
            ag = (ag * (n - 1) + max(ch, 0)) / n
            al = (al * (n - 1) + max(-ch, 0)) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def signals(bars: list[Bar]) -> list[tuple[int, float]]:
    closes = [b.close for b in bars]
    rsi = rsi_series(closes, P["rsi"])
    hits = []
    for i in range(P["sma"], len(bars) - 1):
        sma = sum(closes[i - P["sma"] + 1:i + 1]) / P["sma"]
        below = 1 - closes[i] / sma
        r = rsi[i]
        if (r is not None and P["below_min"] <= below <= P["below_max"]
                and P["rsi_min"] <= r <= P["rsi_max"] and closes[i] > bars[i - 1].high):
            hits.append((i, r))
    return hits


def simulate(bars: list[Bar], entry_idx: int) -> tuple[int, float, str] | None:
    """Enter at bars[entry_idx].open; return (exit_idx, exit_price, reason)."""
    if entry_idx >= len(bars):
        return None
    entry = bars[entry_idx].open
    tp, sl = entry * (1 + P["tp"]), entry * (1 - P["sl"])
    last = min(entry_idx + P["max_hold"] - 1, len(bars) - 1)
    for j in range(entry_idx, last + 1):
        b = bars[j]
        if j > entry_idx and b.open <= sl:
            return j, b.open, "stop (gap)"
        if j > entry_idx and b.open >= tp:
            return j, b.open, "target (gap)"
        if b.low <= sl:
            return j, sl, "stop"
        if b.high >= tp:
            return j, tp, "target"
    if last == len(bars) - 1 and last - entry_idx + 1 < P["max_hold"]:
        return None  # still open at the end of the data
    return last, bars[last].close, "time"


def stats(rets: list[float]) -> dict:
    if not rets:
        return dict(n=0)
    wins = [r for r in rets if r > 0]
    losses = [r for r in rets if r <= 0]
    streak = worst = 0
    for r in rets:
        streak = streak + 1 if r <= 0 else 0
        worst = max(worst, streak)
    return dict(n=len(rets), win=len(wins) / len(rets), avg=statistics.mean(rets),
                avg_win=statistics.mean(wins) if wins else 0.0,
                avg_loss=statistics.mean(losses) if losses else 0.0,
                median=statistics.median(rets), worst_streak=worst)


def fmt(s: dict) -> str:
    if not s.get("n"):
        return "| 0 | – | – | – | – | – |"
    return (f"| {s['n']} | {s['win']:.0%} | {s['avg']:+.2%} | {s['avg_win']:+.2%} | "
            f"{s['avg_loss']:+.2%} | {s['worst_streak']} |")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path(__file__).parent / "data"))
    ap.add_argument("--out", default=str(Path(__file__).parent.parent / "reports" / "backtest.md"))
    for k in ("tp", "sl", "max_hold", "rsi_min", "rsi_max", "below_min", "below_max"):
        ap.add_argument("--" + k.replace("_", "-"), type=type(P[k]), default=P[k])
    args = ap.parse_args()
    for k in ("tp", "sl", "max_hold", "rsi_min", "rsi_max", "below_min", "below_max"):
        P[k] = getattr(args, k)

    universe = {p.stem: load(p) for p in sorted(Path(args.data).glob("*.csv"))}

    trades: list[Trade] = []
    baseline: list[float] = []
    for sym, bars in universe.items():
        for i, r in signals(bars):
            res = simulate(bars, i + 1)
            if res:
                j, px, why = res
                trades.append(Trade(sym, bars[i].date, bars[i + 1].date, bars[j].date,
                                    bars[i + 1].open, px, why, r))
        for i in range(P["sma"], len(bars) - 1):
            res = simulate(bars, i + 1)
            if res:
                baseline.append(res[1] / bars[i + 1].open - 1 - P["cost"])

    trades.sort(key=lambda t: t.entry_date)

    # One position at a time, compounding.
    by_entry: dict[str, list[Trade]] = {}
    for t in trades:
        by_entry.setdefault(t.entry_date, []).append(t)
    book: list[Trade] = []
    free_from = ""
    for d in sorted(by_entry):
        if d <= free_from:
            continue
        pick = min(by_entry[d], key=lambda t: t.rsi)
        book.append(pick)
        free_from = pick.exit_date
    equity, peak, mdd = 1.0, 1.0, 0.0
    for t in book:
        equity *= 1 + t.ret
        peak = max(peak, equity)
        mdd = max(mdd, 1 - equity / peak)

    first = min(b[0].date for b in universe.values())
    last = max(b[-1].date for b in universe.values())
    years = sorted({t.entry_date[:4] for t in trades})
    head = "| Trades | Win rate | Avg per trade | Avg win | Avg loss | Worst losing streak |\n|---|---|---|---|---|---|"
    reasons = {}
    for t in trades:
        reasons[t.reason] = reasons.get(t.reason, 0) + 1

    lines = [
        f"# Backtest: rebound entry with a +{P['tp']:.0%} / −{P['sl']:.0%} bracket, {P['max_hold']}-day hold",
        "",
        f"Daily bars {first} to {last}, {len(universe)} symbols (split- and dividend-adjusted, "
        f"Robinhood). Cost {P['cost']:.1%} per round trip.",
        "",
        "## Every signal, traded independently",
        "", head, fmt(stats([t.ret for t in trades])),
        "",
        "## Baseline: same exits, entered every day (no signal)",
        "", head, fmt(stats(baseline)),
        "",
        "## By year (signals)",
        "", "| Year " + head.split("\n")[0], "|---" + head.split("\n")[1],
    ]
    for y in years:
        lines.append(f"| {y} " + fmt(stats([t.ret for t in trades if t.entry_date.startswith(y)])))
    lines += [
        "",
        "Exit reasons: " + ", ".join(f"{k} {v}" for k, v in sorted(reasons.items())),
        "",
        "## One position at a time (as the desk trades)",
        "", head, fmt(stats([t.ret for t in book])),
        "",
        f"Growth of $1: **${equity:.2f}** ({equity - 1:+.1%}); maximum drawdown {mdd:.1%}.",
        "",
        "## Caveats",
        "",
        "- The universe is today's quality-screen survivors, so it carries look-ahead and "
        "survivorship bias: past fundamentals were not checked point in time. Results are "
        "likely better than live trading would have been.",
        "- Only the price rules are tested; the analyst, upside, earnings and news checks are not.",
        "- Fills assume the open or the exact bracket price; real stop fills can be worse.",
        "",
        "## Last 15 trades (one position at a time)",
        "",
        "| Symbol | Entry | Exit | Entry $ | Exit $ | Return | Reason |",
        "|---|---|---|---|---|---|---|",
    ]
    for t in book[-15:]:
        lines.append(f"| {t.symbol} | {t.entry_date} | {t.exit_date} | {t.entry:.2f} | "
                     f"{t.exit:.2f} | {t.ret:+.1%} | {t.reason} |")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
