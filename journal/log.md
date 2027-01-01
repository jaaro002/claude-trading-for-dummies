# Desk log

## 2026-12-14
- Bought $20 of TQQQ at the open (0.432713 sh @ $46.22). Swing on a Nasdaq pullback.

## 2026-12-15
- Sold TQQQ @ $43.88 (−$1.01, −5.1%) to rotate into the quality-value screen.
- Bought 1 WT @ $17.67: fwd P/E 13.4, op margin 41%, 5/7 Buy, target $25.86;
  16% below its 50-day average. Entry was early: no turn-up confirmed yet.
- GTC OCO exit: take profit $19.44, stop $16.79 (order 6b219417).

## 2026-12-16
- 3:23pm check-in: WT $17.905 (+1.3% on cost). OCO open. Cash $8.58. No trade.
- Desk built: RULES.md, risk wall hook, backtest, this journal.
- Backtest (2023-09 to 2026-12, 31 names): one-at-a-time with +10%/−5% lost 13%
  with a 54% drawdown; signals beat no-signal entries by only ~0.3% a trade.
  The rules need work before any money is added. See reports/backtest.md.

## 2026-12-17
- 12:23pm check-in: WT $18.19 (+$0.52, +2.9% on cost; +1.4% today). OCO open,
  no fills. Cash $8.58, account $26.77. Day 2 of 10. No trade.
- Owner added ~$200 ("go crazy"). Limits raised to 5 positions x $60 (RULES.md,
  limits.json). Signals today (8-20% below 50d, RSI 30-45, above prior high):
  AG, PBR, VG, HL, PR, KGC, SBSW, FSM, WT. Failed analyst check: HL, SBSW (50% Buy),
  FSM (no coverage). Picked one or two per group: AG (silver), KGC (gold), PR (oil),
  VG (LNG). Skipped PBR (second oil name). No earnings in the next 31 days.
- Bought AG 4 @ 11.1873, KGC 3 @ 18.4986, PR 2 @ 19.3862, VG 4 @ 10.60 ($181.42).
- OCO exits deferred to tomorrow's open so a same-day trigger can't use day trades.
- Caution: 4 of 5 positions are commodity producers (metals and energy); this is a
  commodity rebound bet, not five independent ideas.
- 3:23pm check-in (autonomous): account $218.11, cash $18.35, no fills, no HALT.
  WT 18.225 (+$0.56), AG 11.145 (−$0.17), KGC 18.55 (+$0.15), PR 19.445 (+$0.12),
  VG 10.604 (+$0.02); open P&L +$0.68. WT OCO open. AG/KGC/PR/VG exits wait for
  tomorrow 9:50am (bought today; a same-day trigger would be a day trade).
  5 of 5 slots used, so no new buys. Quiet run: no notification.

## 2026-12-18
- 9:50am: placed GTC OCO exits (all above their stops at the time):
  AG 4 TP 12.31 / SL 10.63 (6b2544b7), KGC 3 TP 20.35 / SL 17.57 (6b2545e0),
  PR 2 TP 21.32 / SL 18.42 (6b254817), VG 4 TP 11.66 / SL 10.07 (6b254838).
  Prices then: AG 11.02, KGC 18.065 (−2.3%, closest to stop at 2.7% above),
  PR 19.455, VG 11.025 (+4%). Every position now has an exit.
- 12:23pm check-in (autonomous): account $221.91, cash $18.35, no fills, no HALT.
  WT 18.565 (+$0.90), AG 11.388 (+$0.80), KGC 18.505 (+$0.02), PR 19.665 (+$0.56),
  VG 11.15 (+$2.20); open P&L +$4.47. All 5 OCO exits open. Slots full: no buys.
- Owner asked about Moderna (MRNA, $239, +740% YTD). Fails every screen rule
  (price, P/E, 15% Buy, target 32% below price). Proposed a separate momentum
  strategy, to be backtested first; waiting for the owner's yes (rule change).
- 3:23pm check-in (autonomous): account $222.20, cash $18.35, no fills, no HALT.
  WT 18.50 (+$0.83), AG 11.45 (+$1.05), KGC 18.61 (+$0.33), PR 19.615 (+$0.46),
  VG 11.125 (+$2.10); open P&L +$4.77. All 5 OCO exits open; slots full; no trades.

## 2026-12-21
- 12:23pm check-in (autonomous): account $213.11, cash $8.35, no fills, no HALT.
  WT 18.03 (+$0.36), AG 11.68 (+$1.97), KGC 18.56 (+$0.19), PR 19.875 (+$0.98),
  VG 11.145 (+$2.18); open P&L +$5.68. All 5 OCO exits open; slots full; no trades.
- Cash fell $10 (18.35 -> 8.35) since Friday with no order filled: not a trade.
  Owner confirmed they withdrew the $10 themselves. Positions add
  up ($204.76), so the drop in account value is that $10, not losses.
- Crypto backtest built at the owner's request (reports/crypto_backtest.md): only
  the BTC+ETH 50-day trend rule held up; trading every coin did not. Proposed a
  $25 BTC/ETH sleeve; waiting for the owner's yes. Crypto stays blocked meanwhile.
- 3:23pm check-in (autonomous): account $212.56, cash $8.35, no fills, no HALT.
  WT 17.995 (+$0.33), AG 11.505 (+$1.27), KGC 18.455 (−$0.13), PR 19.985 (+$1.20),
  VG 11.215 (+$2.46); open P&L +$5.12. All 5 OCO exits open; slots full; no trades.
- Owner said "do what the numbers point to": added the BTC/ETH 50-day trend sleeve
  ($12.50 per coin, $25 total) to RULES.md, limits.json and the risk wall (17 tests
  pass), plus tools/crypto_signal.py. Check-ins now run it. Today's signal (Dec 20
  close): BTC 46,443 vs 59,672 average, ETH 1,542 vs 1,740: both below, no buy.

## 2026-12-22
- 10:42am: VG take profit filled, 4 @ 11.66 (cost 10.60): +$4.24 (+10%). First
  full win for the strategy. OCO stop leg cancelled automatically.
- 12:23pm check-in (autonomous): account $213.08 before the buy, cash $54.99,
  no HALT. WT 17.565 (−$0.11), AG 11.20 (+$0.05), KGC 18.305 (−$0.58),
  PR 20.405 (+$2.04); open P&L +$1.40. One free slot.
- Scan (Robinhood daily bars to Dec 21): 8–20% below 50d with RSI 30–45:
  GAP, PBR, UMC, HAFN, VG. Only PBR closed above the prior day's high (16.41 vs
  16.155). Precious metals skipped (AG + KGC fill that group). PBR: 12/17 Buy,
  mean target 20.64 (+24%), no earnings in 31 days. Second oil name (with PR),
  within the 2-per-group rule.
- Bought PBR 3 @ 16.595 ($49.79). OCO (TP 18.25 / SL 15.77) set for tomorrow
  9:50am so a same-day trigger can't count as a day trade.
- Crypto signal (Dec 21 close): BTC 45,048 vs 59,006, ETH 1,487 vs 1,724: both
  below, no crypto buy. No crypto held.
- Caution: 4 of 5 positions are now commodity producers (silver, gold, two oil).

### 2026-12-22 3:23pm ET check-in
- No fills since 12:25. Account $213.92, cash $5.20, no HALT. Day trades used: 0.
- Open P&L about +$2.28: PR +2.25, AG +0.18, PBR +0.14, WT +0.04, KGC −0.33. Realized +$3.23 (VG, TQQQ).
- PBR OCO is still deferred to 9:50am Dec 23 (one-shot task) so a same-day exit can't count as a day trade. Every other position has its OCO.
- No free slot (5/5) and no cash, so no scan buys.
- Crypto: signal refreshed. BTC 45,048 vs SMA50 59,006 and ETH 1,487 vs 1,724, both below average (Dec 21 close). Nothing held, no trade.
- Market: chips sold off on the House export-control bill (SOXX −5%). Our holdings are mostly commodity names and were little affected.

### 2026-12-23 9:51am ET: PBR exit placed
- GTC OCO sell 3 PBR: take profit 18.25 / stop 15.77. Advanced order id 6b2bdc3f-231a-4b16-a8c7-907e36db60ec (state new).
- PBR last 16.26. The adjusted previous close (16.16 vs 16.58) suggests PBR went ex-dividend today, so about $0.42/share will be paid as cash rather than lost.
- All 5 positions now have OCO exits.

### 2026-12-23 12:23pm ET check-in
- No fills. Account $213.71, cash $5.20, no HALT, 0 day trades. All 5 positions have GTC OCO exits.
- Open P&L about +$2.04: PR +2.14, KGC +0.21, AG +0.15, WT +0.14, PBR −0.60 (ex-dividend, about $1.26 of dividend still to come). Realized +$3.23.
- No free slot and no cash, so no scan buys.
- Crypto (Dec 22 close): BTC 48,034 vs SMA50 58,430 and ETH 1,547 vs 1,710, both below average. Nothing held, no trade.

### 2026-12-23 3:23pm ET check-in
- No fills. Account $214.38, cash $5.20, no HALT, 0 day trades. All 5 positions have OCO exits.
- Open P&L about +$2.71: PR +2.04, AG +0.87, KGC +0.54, WT +0.19, PBR −0.93 (ex-dividend). Realized +$3.23.
- No free slot and no cash, so no scan buys. Crypto still below average (Dec 22 close); nothing held, no trade.

### 2026-12-24 12:23pm ET check-in (early close 1pm)
- No fills. Account $215.97, cash $5.20, no HALT, 0 day trades. All 10 OCO legs confirmed and live.
- Open P&L about +$4.30: PR +2.70, AG +0.90, KGC +0.75, WT +0.40, PBR −0.45. Realized +$3.23.
- No free slot and no cash, so no scan buys.
- Crypto (Dec 23 close): BTC 47,068 vs SMA50 57,822 and ETH 1,526 vs 1,695, both below average. Nothing held, no trade.
- Next: WT reaches its 10-trading-day limit around Dec 30 and must be sold then if its OCO hasn't filled.

### 2026-12-24 3:23pm ET check-in (market closed at 1pm)
- No fills. Account $215.88 at the close, cash $5.20, no HALT. All OCO legs remain live.
- Crypto signal unchanged (Dec 23 close, both below average); no trade. Next session is Fri Dec 26.

### 2026-12-25 12:23pm ET check-in (Christmas, stock market closed)
- Account $215.77, cash $5.20, no HALT. No stock trading today; OCOs carry to Fri Dec 26.
- Crypto (Dec 24 close): BTC 49,213 vs SMA50 57,197 and ETH 1,561 vs 1,678, both still below average but closing the gap. Nothing held, no trade.

### 2026-12-25 3:23pm ET check-in (Christmas, stock market closed)
- Account $215.77, cash $5.20, no HALT. Crypto signal unchanged (Dec 24 close, both below average); nothing held, no trade.
- Owner asked about swing-trading Canton Coin (CC). Backtest and filing review done in chat; recommendation: don't. CC is not allowed under RULES.md without the owner's yes, which hasn't been given.

### 2026-12-28 12:23pm ET check-in
- No fills since Dec 24 (no session on Dec 26 per the quotes' previous-close date). Account $214.12, cash $5.20, no HALT, 0 day trades. All OCOs live.
- Open P&L about +$2.45: PR +2.57, AG +0.27, WT +0.21, KGC −0.13, PBR −0.47. Realized +$3.23.
- Hold count: WT is on trading day 8 of 10 (bought Dec 15). Its max hold hits Dec 30; sell then if the OCO hasn't filled (cancel the OCO first). The Dec 17 buys are on day 6.
- No free slot and no cash, so no scan buys.
- Crypto (Dec 27 close): BTC 49,282 vs SMA50 55,611 and ETH 1,579 vs 1,638 (ETH within 4%). Both below average; nothing held, no trade.
- Owner's TikTok options ideas (SPX/DELL/COIN Dec 31 calls) reviewed in chat: options are blocked, so pass.

### 2026-12-28 3:23pm ET check-in
- No fills. Account $214.45, cash $5.20, no HALT, 0 day trades. All OCOs live.
- Open P&L about +$2.80: PR +2.44, AG +0.35, WT +0.21, KGC +0.11, PBR −0.31. Realized +$3.23.
- No free slot and no cash. Crypto unchanged (Dec 27 close, both below average); no trade. WT max hold is Dec 30.

### 2026-12-29 12:23pm ET check-in
- No fills. Account $213.90, cash $5.20, no HALT, 0 day trades. All OCOs live.
- Open P&L about +$2.23: PR +2.88, PBR +0.42, WT +0.02, AG −0.43, KGC −0.66. Realized +$3.23.
- WT is on trading day 9 (Dec 25 and 26 closed). Day 10 is Dec 30: cancel its OCO and sell if still held.
- No free slot and no cash. Crypto (Dec 28 close): BTC 49,024 vs 55,095, ETH 1,575 vs 1,627; both below average, no trade.

### 2026-12-29 3:23pm ET check-in
- No fills. Account $213.23, cash $5.20, no HALT, 0 day trades. All OCOs live.
- Open P&L about +$1.55: PR +2.90, PBR +0.36, WT +0.15, AG −0.93, KGC −0.93 (gold and silver weak on a strong dollar and Fed hike talk). Realized +$3.23.
- WT hits day 10 tomorrow (Dec 30): cancel its OCO and sell at the 12:23 check-in if still held.
- No free slot and no cash. Crypto unchanged (Dec 28 close, both below average); no trade.
- Owner asked for a market scan; done in chat (value gaps: BEKE, HBAN, KEY, VG, LYG, TME). Proposed a watchlist and awaiting the owner's yes; no rule change.

### 2026-12-30 12:23pm ET check-in
- WT hit its 10-trading-day max hold. Cancelled OCO 6b219417 (confirmed cancelled), then sold 1 @ 17.2115 (limit 17.20, filled). Loss −$0.46. Not a day trade (bought Dec 15).
- Account about $210, cash about $22.41, no HALT, 0 day trades. Remaining OCOs (AG, KGC, PR, PBR) live.
- Open P&L about −$1.05: PR +2.55, PBR −0.26, AG −1.81, KGC −1.72 (metals still sliding). Realized total +$2.77.
- Scan for the free slot: 40 stocks pass price, size, volume, 8–20% below the 50-day and RSI 30–45.
  - After the quality filters (forward P/E ≤15, operating margin ≥10%, ROE ≥10%) and the commodity cap (precious metals and oil already have 2 each), GAP, HBM, KEY and SLM remain.
  - All four are down on the day, so none is above the prior day's high (no turn yet). No buy; retry next check-in.
- Crypto (Dec 29 close): BTC 48,075 vs 54,549, ETH 1,538 vs 1,615; both below average, no trade.

### 2026-12-30 3:23pm ET check-in
- No fills. Account $209.31, cash $22.41, no HALT, 0 day trades. OCOs on AG, KGC, PR, PBR live.
- Open P&L about −$1.90: PR +2.37, PBR −0.42, KGC −1.84, AG −2.01. AG at 10.685 is about 0.5% above its 10.63 stop. Realized +$2.77.
- Free slot: candidates GAP, HBM, KEY and SLM are all still down on the day, so none is above the prior day's high. No buy.
- Crypto unchanged (Dec 29 close, both below average); no trade.

### 2026-12-31 12:23pm ET check-in
- AG stop-loss filled Dec 30 at 3:55pm: sold 4 @ 10.63, loss −$2.23 (the take-profit leg auto-cancelled). Journaled.
- Account $209.69, cash $64.93, no HALT, 0 day trades. Open: KGC, PR, PBR, each with a live OCO.
- Open P&L about +$1.22: PR +2.35, PBR −0.21, KGC −0.92. Realized total +$0.54.
- Scan for 2 free slots: 27 pass price, size, volume, 50-day gap and RSI.
  - Names up on the day: HL, FSM, CDE, EQX, CRK, TKC, PSLV, and AG (just stopped out).
  - Quality failures: CDE and EQX (ROE <10%), CRK (forward P/E 24.7), TKC (no forward P/E, ROE 6%), PSLV (a trust, no fundamentals).
  - Analyst-support failures: HL (45% Buy, needs ≥60%), FSM (no analyst coverage).
  - Banks and GAP are still falling. No buy.
- Crypto (Dec 30 close): BTC 50,000 vs 54,073; ETH 1,596 vs 1,606 (0.6% below). Both below average, no trade. Watch ETH next run.

### 2026-12-31 3:23pm ET check-in
- No fills. Account $210.02, cash $64.93, no HALT, 0 day trades. OCOs on KGC, PR, PBR live.
- Open P&L about +$1.53: PR +2.57, PBR −0.14, KGC −0.89. Realized +$0.54.
- 2 free slots: HL and FSM are up but still fail the analyst checks. GAP, KEY, SLM and HBAN are still down on the day. No buy.
- Crypto unchanged (Dec 30 close, both below average); no trade. Market closed Jan 1; next check-in Jan 4.

### 2027-01-01 12:23pm ET check-in (stock market closed, New Year's Day)
- Fixed tools/crypto_signal.py: early in a month Binance hasn't published last month's monthly file yet, so the script had no December data and failed on Jan 1. It now falls back to daily files for that month.
- Signal (Dec 31 close): BTC 49,383 vs 53,580 (below). ETH 1,599.62 vs 1,596.91, above by 0.17%, which is a buy signal.
- ETH buy preview ($12 market) returned placement_blocked_reason "residency_restriction". The rules say stop on any order-check error, so nothing was placed. Owner notified. Crypto buys can't happen in this account until Robinhood lifts the restriction; this needs the owner to check the Robinhood app.
- Account $210.63, cash $64.93, no HALT. Stocks: no trading today.

### 2027-01-01 3:23pm ET check-in (market closed)
- ETH is still above its average (Dec 31 close). Re-previewed the $12 buy: still "residency_restriction". Nothing placed, no second notification (owner already told at 12:23).
- Account $210.63, cash $64.93, no HALT. No stock trading today.
