# NASDAQ 100 momentum backtest (fractional shares)

Window: 2016-04 to 2026-12, monthly, cost 0.1% per side.
Prices are split-adjusted without dividends. No version is free of survivorship
bias (delisted and acquired former members have no data), so read each
strategy against `universe` in the same row, not against QQQ.

## Per year (worst drawdown) under three universes

| Universe | Stocks | qqq | universe | winners | mom_5 | mom_10 | mom_5_trend | mom_10_trend |
|---|---|---|---|---|---|---|---|---|
| A. current members only | 102 | +19% (-33%) | +25% (-28%) | +36% (-43%) | +65% (-36%) | +44% (-39%) | +44% (-29%) | +32% (-33%) |
| B. plus 36 former members | 138 | +19% (-33%) | +22% (-29%) | +41% (-49%) | +74% (-38%) | +53% (-40%) | +51% (-29%) | +35% (-32%) |
| C. B, only stocks listed by 2016-04 | 113 | +19% (-33%) | +20% (-26%) | +36% (-39%) | +67% (-34%) | +44% (-39%) | +43% (-36%) | +29% (-36%) |

Detail below uses universe C, the least flattered.

| Strategy | Total | Per year | Worst drawdown |
|---|---|---|---|
| qqq | +539% | +18.8% | -33% |
| universe | +608% | +20.0% | -26% |
| winners | +2702% | +36.3% | -39% |
| mom_5 | +23998% | +66.6% | -34% |
| mom_10 | +4814% | +43.7% | -39% |
| mom_5_trend | +4633% | +43.2% | -36% |
| mom_10_trend | +1450% | +29.0% | -36% |

## By year

| Year | qqq | universe | winners | mom_5 | mom_10 | mom_5_trend | mom_10_trend |
|---|---|---|---|---|---|---|---|
| 2016 | +13% | +21% | +0% | +51% | +42% | +16% | +12% |
| 2017 | +31% | +34% | +53% | +82% | +59% | +82% | +56% |
| 2018 | +12% | +14% | +32% | +25% | +24% | +20% | +24% |
| 2019 | +18% | +25% | +58% | +75% | +56% | +22% | +18% |
| 2020 | +47% | +39% | +115% | +204% | +133% | +120% | +87% |
| 2021 | +32% | +30% | +52% | +35% | +29% | +29% | +22% |
| 2022 | -26% | -12% | -28% | +2% | -16% | -13% | -15% |
| 2023 | +32% | +17% | +4% | +21% | +19% | +35% | +22% |
| 2024 | +32% | +26% | +96% | +149% | +92% | +149% | +92% |
| 2025 | +20% | +10% | +4% | +42% | +21% | +22% | +9% |
| 2026 | +8% | +18% | +75% | +125% | +61% | +53% | +22% |

## Signal at the 2026-12 close

QQQ 662.52 vs its 10-month average 687.53: market filter OFF (cash).

Top 10 by 12-1 month return among stocks above their 10-month average:

| Symbol | 12-1 month return | Close | 10-month avg |
|---|---|---|---|
| PANW | +119% | 514.17 | 335.76 |
| AMD | +100% | 466.37 | 461.25 |
| FTNT | +82% | 213.67 | 146.34 |
| TXN | +64% | 283.62 | 276.46 |
| SIRI | +63% | 33.10 | 28.74 |
| ILMN | +62% | 232.51 | 196.27 |
| NTAP | +58% | 202.35 | 168.68 |
| BIIB | +48% | 302.69 | 224.73 |
| GILD | +43% | 163.84 | 146.62 |
| AMGN | +43% | 470.33 | 403.64 |

## Robustness: removing the biggest winners (universe C)

| Removed | universe | winners | mom_5 | mom_10 | mom_5_trend |
|---|---|---|---|---|---|
| none | +20% | +36% | +67% | +44% | +43% |
| MSTR | +20% | +36% | +60% | +40% | +38% |
| MSTR, SMCI, NVDA | +19% | +31% | +47% | +31% | +27% |
| MSTR, SMCI, NVDA, APP, PLTR, AMD, TSLA | +18% | +29% | +42% | +31% | +25% |

Per-year returns. The edge over the equal-weight universe survives removing the
seven largest winners, so it is not one lucky stock.

## Reading it

- Momentum (top 5 by 12-month return, skipping the last month) beat the
  equal-weight universe in every universe tested, by roughly 20 to 45 points
  a year. Expect far less live: the index list is still partly chosen with
  hindsight, the window (2016 to 2026) was a long tech bull market, and it
  contains no momentum crash like 2009, when past winners fell hardest.
- Concentration cuts both ways: top 5 earned more than top 10 but swings more
  month to month.
- The 10-month trend filter did not help here: similar drawdowns, lower
  returns. It is meant for crash years this window lacks.
- Buying last year's top 10 each January (the year-end list) also beat the
  universe but with the deepest drawdowns; monthly re-ranking did better.
- For comparison, the current rebound strategy (reports/backtest.md) made
  +0.64% per signal against +0.37% for random entries with the same exits, and
  one position at a time lost 13% since 2023.
