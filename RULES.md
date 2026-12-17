# Trading desk rules

Read this file before every check-in, proposal or order. The limits in
`risk/limits.json` are enforced in code by `risk/risk_wall.py`, which runs
before every Robinhood order tool call and blocks any order that breaks them.
If this file and `limits.json` disagree, the stricter one wins.

## Account

- Trade only the Robinhood account nicknamed **MCP** (••6894). The main
  account is read-only.
- US-listed stocks only. No options, no crypto orders, no short selling,
  no margin use beyond settled cash.

## Approval

- No order is placed without the owner's explicit "yes" in chat for that
  specific order, or the owner's approval in the Robinhood app.
- A scheduled check-in may analyse and propose. It never places an order
  on its own.

## Strategy: quality value with a rebound trigger

Screen (stage 1): price $3–20, market cap > $2B, 30-day average volume > 2M,
forward P/E 1–15.

Quality (stage 2): operating margin ≥ 10%, ROE ≥ 10%, ≥ 60% analyst Buy,
≥ 20% upside to the mean target, no earnings date inside the hold window,
and a news check for traps (one-off gains, peak-cycle margins, legal or
regulatory risk, a business in decline).

Entry trigger: 8–20% below the 50-day average, 14-day RSI 30–45, and the
price above the prior day's high (the turn has started).

## Execution

- Up to 5 positions at once, at most $60 each, spread across sectors
  (no more than 2 in one commodity group). Whole shares only, bought with a limit order at or
  near the ask, in regular hours.
- Immediately after the fill, a GTC OCO exit: take profit about +10%, stop
  loss about −5%. No position is held without a stop.
- Maximum hold 10 trading days; then propose selling at market.
- At most 3 day trades in any 5 business days (the pattern-day-trader rule
  for accounts under $25k). The risk wall keeps the count from the journal.

## Journal

- Every signal, proposal, order and fill is appended to
  `journal/trades.csv` (fills) and `journal/log.md` (reasoning).
- A weekly summary reports win rate, average gain and loss, and total P&L.

## Not allowed

- Averaging down, widening a stop, or removing a stop.
- Trading on a tip or headline without the screen and quality checks.
- Any order in the main account.
