# Backtest: rebound entry with a +10% / −5% bracket, 10-day hold

Daily bars 2023-09-01 to 2026-12-15, 31 symbols (split- and dividend-adjusted, Robinhood). Cost 0.1% per round trip.

## Every signal, traded independently

| Trades | Win rate | Avg per trade | Avg win | Avg loss | Worst losing streak |
|---|---|---|---|---|---|
| 480 | 44% | +0.64% | +8.24% | -5.31% | 25 |

## Baseline: same exits, entered every day (no signal)

| Trades | Win rate | Avg per trade | Avg win | Avg loss | Worst losing streak |
|---|---|---|---|---|---|
| 22924 | 42% | +0.37% | +7.84% | -5.05% | 49 |

## By year (signals)

| Year | Trades | Win rate | Avg per trade | Avg win | Avg loss | Worst losing streak |
|---|---|---|---|---|---|---|
| 2023 | 7 | 43% | +0.31% | +6.65% | -4.45% | 3 |
| 2024 | 128 | 49% | +1.71% | +8.43% | -4.80% | 13 |
| 2025 | 119 | 48% | +0.44% | +7.23% | -5.80% | 11 |
| 2026 | 226 | 39% | +0.16% | +8.80% | -5.36% | 24 |

Exit reasons: stop 172, stop (gap) 61, target 92, target (gap) 44, time 111

## One position at a time (as the desk trades)

| Trades | Win rate | Avg per trade | Avg win | Avg loss | Worst losing streak |
|---|---|---|---|---|---|
| 87 | 40% | +0.09% | +8.24% | -5.39% | 9 |

Growth of $1: **$0.87** (-13.4%); maximum drawdown 53.7%.

## Caveats

- The universe is today's quality-screen survivors, so it carries look-ahead and survivorship bias: past fundamentals were not checked point in time. Results are likely better than live trading would have been.
- Only the price rules are tested; the analyst, upside, earnings and news checks are not.
- Fills assume the open or the exact bracket price; real stop fills can be worse.

## Last 15 trades (one position at a time)

| Symbol | Entry | Exit | Entry $ | Exit $ | Return | Reason |
|---|---|---|---|---|---|---|
| PBR | 2026-06-23 | 2026-07-01 | 16.02 | 15.16 | -5.5% | stop (gap) |
| GAP | 2026-07-02 | 2026-07-15 | 18.64 | 20.50 | +9.9% | target |
| KGC | 2026-07-22 | 2026-07-29 | 23.90 | 22.70 | -5.1% | stop |
| UMC | 2026-07-31 | 2026-08-03 | 19.78 | 17.69 | -10.7% | stop (gap) |
| AG | 2026-08-04 | 2026-08-07 | 16.33 | 18.57 | +13.6% | target (gap) |
| NCLH | 2026-08-24 | 2026-08-27 | 17.48 | 16.60 | -5.1% | stop |
| TME | 2026-09-14 | 2026-09-25 | 8.04 | 8.39 | +4.3% | time |
| NCLH | 2026-09-28 | 2026-10-09 | 14.45 | 15.57 | +7.7% | time |
| KGC | 2026-10-12 | 2026-10-14 | 23.36 | 22.19 | -5.1% | stop |
| SGHC | 2026-10-16 | 2026-10-23 | 11.21 | 10.65 | -5.1% | stop |
| UMC | 2026-10-27 | 2026-10-29 | 19.20 | 17.71 | -7.9% | stop (gap) |
| SGHC | 2026-10-30 | 2026-11-12 | 10.63 | 11.27 | +5.9% | time |
| TAL | 2026-11-16 | 2026-11-20 | 10.27 | 9.76 | -5.1% | stop |
| AVAH | 2026-11-23 | 2026-12-04 | 11.37 | 12.51 | +9.9% | target |
| PBR | 2026-12-10 | 2026-12-14 | 16.24 | 15.43 | -5.1% | stop |
