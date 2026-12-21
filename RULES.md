# Trading desk rules

Read this file before every check-in, proposal or order. The limits in
`risk/limits.json` are enforced in code by `risk/risk_wall.py`, which runs
before every Robinhood order tool call and blocks any order that breaks them.
If this file and `limits.json` disagree, the stricter one wins.

## Account

- Trade only the Robinhood account nicknamed **MCP** (••6894). The main
  account is read-only.
- US-listed stocks, plus the Bitcoin and Ethereum sleeve below. No options,
  no other coins, no short selling, no margin use beyond settled cash.

## Approval

- **Standing authorization (owner, 2026-12-17):** the owner gave the agent
  autonomy to place orders in the MCP account without asking first, as long as
  every order follows these rules and passes the risk wall. Scheduled
  check-ins may buy, sell and set or adjust exits (never widen a stop) on their
  own, and notify the owner after each trade.
- Still needs the owner's yes in chat: changing any limit or rule, trading
  outside the universe or strategy, options, coins other than BTC and ETH,
  or any other account.
- The owner can revoke this at any time by saying so; then every order needs
  their yes again.

## Kill switch

- If the account value falls to $175 or below (about −20% from the $218
  starting value on 2026-12-17), create the file `risk/HALT` with the date and
  reason, commit and push, and notify the owner. While `risk/HALT` exists the
  risk wall blocks every buy. Sells and protective exits stay allowed.
- Only the owner can lift it (delete `risk/HALT` at their request).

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

## Crypto sleeve: Bitcoin and Ethereum trend (owner approved 2026-12-21)

Backtest: `reports/crypto_backtest.md`. Of everything tested across Robinhood's
coins, only this rule held up; trading other coins did not.

- Coins: BTC and ETH only. At most $12.50 in each, $25 in total (cost basis).
- Signal: `python3 tools/crypto_signal.py` writes `risk/crypto_signal.json`
  from the last complete UTC day's close. Run it at every check-in.
- Buy (dollar amount, market or limit) when a coin's close is above its 50-day
  average and it is not held. Sell all of it when the close is below.
  Nothing in between: no stops, no guessing, no averaging down.
- The risk wall blocks crypto buys unless the signal file is under 36 hours
  old and says the coin is above its average, and blocks any other coin,
  account, size or order type. Sells are always allowed.
- Crypto does not count toward the 5 stock positions or the day-trade limit.
- Journal crypto fills with the pair as the symbol (BTC-USD, ETH-USD).
- Known gaps: check-ins run on weekdays only, so weekend moves wait until
  Monday; the backtest result (+33% a year) is flattered, expect less.

## Journal

- Every signal, proposal, order and fill is appended to
  `journal/trades.csv` (fills) and `journal/log.md` (reasoning).
- A weekly summary reports win rate, average gain and loss, and total P&L.

## Not allowed

- Averaging down, widening a stop, or removing a stop.
- Trading on a tip or headline without the screen and quality checks.
- Any order in the main account.
