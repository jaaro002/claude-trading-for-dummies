# Trading desk

A small, rules-first trading desk run by Claude Code on a Robinhood account
through the Robinhood MCP connector. The agent researches, proposes and
logs; a plain-code risk wall blocks orders that break the limits; the owner
approves every order.

| Part | File | What it does |
|---|---|---|
| Rules | `RULES.md` | Strategy, execution and approval rules. Read before every run. |
| Limits | `risk/limits.json` | Machine-readable limits the risk wall enforces. |
| Risk wall | `risk/risk_wall.py` | Claude Code `PreToolUse` hook on Robinhood order tools. Exit 2 blocks the order. Fails closed. |
| Hook config | `.claude/settings.json` | Turns the risk wall on for any session opened in this repo. |
| Backtest | `backtest/backtest.py` | Tests the entry and exit rules on daily bars in `backtest/data/`. |
| Report | `reports/backtest.md` | Latest backtest results. |
| Journal | `journal/trades.csv`, `journal/log.md` | Every fill, and the reasoning behind each decision. |

## What the risk wall enforces

- Only the MCP account; no options, crypto orders or short selling.
- Buys: whole shares, limit orders, $3–20 a share, at most $30 a position,
  one open position at a time (from the journal).
- At most 3 day trades in 5 business days (from the journal).
- OCO exits: stop no more than 8% below cost, take profit at least 3% above.

The journal is the risk wall's memory: log every fill in `journal/trades.csv`.

## Running

```
python3 -m pytest -q tests           # risk wall tests
python3 -I backtest/backtest.py      # writes reports/backtest.md
python3 -I backtest/backtest.py --tp 0.06 --sl 0.06   # try other exits
```

Price data comes from Robinhood daily bars (split- and dividend-adjusted).
Refresh `backtest/data/` through the connector before re-running.

Not financial advice. Past results, and backtests above all, do not predict
future returns.
