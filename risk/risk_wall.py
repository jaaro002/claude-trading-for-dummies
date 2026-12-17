#!/usr/bin/env python3
"""Risk wall: a Claude Code PreToolUse hook for Robinhood order tools.

Reads the hook event (JSON) on stdin. If the tool call breaks a limit in
risk/limits.json, prints the reasons to stderr and exits 2, which blocks
the call and shows the reasons to the agent. Otherwise exits 0.

Open positions and the day-trade count come from journal/trades.csv, so
the journal must be kept up to date with every fill.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LIMITS_PATH = ROOT / "risk" / "limits.json"
JOURNAL_PATH = ROOT / "journal" / "trades.csv"
HALT_PATH = ROOT / "risk" / "HALT"

EQUITY_ORDER = "mcp__Robinhood__place_equity_order"
OCO_ORDER = "mcp__Robinhood__place_advanced_order"


def dec(value) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def load_journal(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def holdings(rows: list[dict]) -> dict[str, Decimal]:
    """Shares held per symbol, from journal buys minus sells."""
    held: dict[str, Decimal] = defaultdict(Decimal)
    for r in rows:
        qty = dec(r.get("quantity")) or Decimal(0)
        sym = r["symbol"].upper()
        held[sym] += qty if r["side"].lower() == "buy" else -qty
    return {s: q for s, q in held.items() if q > Decimal("0.000001")}


def avg_cost(rows: list[dict], symbol: str) -> Decimal | None:
    """Average cost of the shares currently held (buys since last flat)."""
    qty = Decimal(0)
    cost = Decimal(0)
    for r in rows:
        if r["symbol"].upper() != symbol:
            continue
        q = dec(r.get("quantity")) or Decimal(0)
        p = dec(r.get("price")) or Decimal(0)
        if r["side"].lower() == "buy":
            qty += q
            cost += q * p
        else:
            if qty > 0:
                cost -= cost * min(q / qty, Decimal(1))
            qty -= q
            if qty <= Decimal("0.000001"):
                qty, cost = Decimal(0), Decimal(0)
    return (cost / qty) if qty > 0 else None


def business_days_back(today: date, n: int) -> set[date]:
    """The last n weekdays up to and including today (holidays ignored)."""
    days: set[date] = set()
    d = today
    while len(days) < n:
        if d.weekday() < 5:
            days.add(d)
        d -= timedelta(days=1)
    return days


def day_trades(rows: list[dict], window: set[date]) -> int:
    """Count (date, symbol) pairs with both a buy and a sell on that date."""
    sides: dict[tuple[date, str], set[str]] = defaultdict(set)
    for r in rows:
        try:
            d = date.fromisoformat(r["date"])
        except (KeyError, ValueError):
            continue
        if d in window:
            sides[(d, r["symbol"].upper())].add(r["side"].lower())
    return sum(1 for s in sides.values() if {"buy", "sell"} <= s)


def traded_today(rows: list[dict], today: date, symbol: str, side: str) -> bool:
    return any(
        r.get("date") == today.isoformat()
        and r["symbol"].upper() == symbol
        and r["side"].lower() == side
        for r in rows
    )


def check(tool: str, args: dict, limits: dict, rows: list[dict], now: datetime,
          halted: bool = False) -> list[str]:
    problems: list[str] = []

    if tool in limits["blocked_tools"]:
        return [f"{tool} is not allowed: this desk trades US stocks only."]
    if tool not in (EQUITY_ORDER, OCO_ORDER):
        return []

    account = str(args.get("account_number") or "")
    if account != limits["allowed_account"]:
        problems.append(
            f"account_number must be given explicitly and be the MCP account "
            f"(…{limits['allowed_account'][-4:]}); got '{account or 'none'}'."
        )

    symbol = str(args.get("symbol") or "").upper()
    side = str(args.get("side") or "").lower()
    if side not in ("buy", "sell"):
        problems.append(f"side must be buy or sell; got '{side}'. No short selling.")
        return problems

    today = now.date()
    window = business_days_back(today, 5)
    held = holdings(rows)

    # A same-day round trip in either direction is a day trade.
    opposite = "sell" if side == "buy" else "buy"
    if tool == EQUITY_ORDER and traded_today(rows, today, symbol, opposite):
        used = day_trades(rows, window)
        if used + 1 > limits["max_day_trades_5d"]:
            problems.append(
                f"This would be day trade #{used + 1} in 5 business days; "
                f"the limit is {limits['max_day_trades_5d']}."
            )

    if halted and side == "buy":
        problems.append("Kill switch is on (risk/HALT exists): no new buys until the owner lifts it.")

    if tool == EQUITY_ORDER and side == "buy":
        if args.get("dollar_amount"):
            problems.append("Buys must be whole shares (quantity), not dollar_amount.")
        qty = dec(args.get("quantity"))
        if qty is None or qty <= 0 or qty != qty.to_integral_value():
            problems.append("Buy quantity must be a positive whole number of shares.")
        if str(args.get("type") or "").lower() != "limit":
            problems.append("Buys must be limit orders (price protection).")
        price = dec(args.get("limit_price"))
        if price is None:
            problems.append("Buy needs a limit_price.")
        else:
            if not (Decimal(str(limits["min_share_price"])) <= price <= Decimal(str(limits["max_share_price"]))):
                problems.append(
                    f"Price ${price} is outside the ${limits['min_share_price']}–"
                    f"${limits['max_share_price']} range."
                )
            if qty is not None and qty * price > Decimal(str(limits["max_position_usd"])):
                problems.append(
                    f"Order size ${qty * price:.2f} is over the ${limits['max_position_usd']} "
                    f"per-position limit."
                )
        others = [s for s in held if s != symbol]
        if len(others) >= limits["max_open_positions"]:
            problems.append(
                f"Already holding {', '.join(sorted(others))}; the limit is "
                f"{limits['max_open_positions']} open position(s)."
            )

    if tool == OCO_ORDER:
        if side != "sell":
            problems.append("OCO exits must be sell side (protecting a long).")
        tp = dec(args.get("take_profit_limit_price"))
        sl = dec(args.get("stop_loss_stop_price"))
        cost = avg_cost(rows, symbol)
        if cost is None:
            problems.append(f"No {symbol} position in the journal to protect.")
        elif tp is None or sl is None:
            problems.append("OCO needs both take_profit_limit_price and stop_loss_stop_price.")
        else:
            floor = cost * (1 - Decimal(str(limits["max_stop_loss_pct"])))
            if sl < floor:
                problems.append(
                    f"Stop ${sl} is more than {limits['max_stop_loss_pct']:.0%} below "
                    f"cost ${cost:.2f} (floor ${floor:.2f})."
                )
            min_tp = cost * (1 + Decimal(str(limits["min_take_profit_pct"])))
            if tp < min_tp:
                problems.append(
                    f"Take profit ${tp} is less than {limits['min_take_profit_pct']:.0%} "
                    f"above cost ${cost:.2f}."
                )

    return problems


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("risk wall: could not read the hook event; blocking to be safe.", file=sys.stderr)
        return 2
    tool = event.get("tool_name", "")
    args = event.get("tool_input") or {}
    try:
        limits = json.loads(LIMITS_PATH.read_text())
        rows = load_journal(JOURNAL_PATH)
        now = datetime.now(ZoneInfo(limits.get("timezone", "America/New_York")))
        problems = check(tool, args, limits, rows, now, halted=HALT_PATH.exists())
    except Exception as exc:  # fail closed
        print(f"risk wall error ({exc!r}); blocking to be safe.", file=sys.stderr)
        return 2
    if problems:
        print("RISK WALL BLOCKED THIS ORDER:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
