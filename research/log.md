# Research log

Every test, pass or fail. Costs are included in every result.

| Date | Idea | Variants | Data | Result | Decision |
|---|---|---|---|---|---|
| 30 Dec 2026 | Opening range breakout with same-day options (first build) | 1 | Jan 2025 to Oct 2026 | Lost 92% of a GBP 3,000 pot; profit factor 0.59 | Failed gate. Runs five paper sessions as a connection test only |
| 30 Dec 2026 | Opening range breakout on the underlying: range 15/30 min, target 1.5/2/3R, hold to 15:15/60/90 min | 54 | Dec 2021 to Dec 2025, three ETFs | Close to zero; none with t above 2 in both periods | No edge |
| 30 Dec 2026 | Last half hour momentum | 6 | Same | Loses 3 to 5 bps a trade, t of -2 to -4 | Fails. Reversal does not cover costs |
| 30 Dec 2026 | Noise band momentum | 3 | Same | QQQ +3.7 bps develop (t 1.8), +1.8 validate (t 0.4); SPY mixed; IWM negative | Not distinguishable from chance |
| 30 Dec 2026 | Breakout as one long option: 0/5/10 days to expiry, at or in the money, three holds | 18 | Same, modelled prices | Loses USD 9 to 27 a contract in every version | Buying options on this signal fails |
| 30 Dec 2026 | Overnight drift: buy the close, sell the next open | 6 | Same | SPY -1.4 bps develop, 0.0 validate; QQQ -0.8 / +2.7; IWM +0.2 / -2.0. Worse with CFD financing. No t above 0.5. Prices not adjusted for dividends (about 0.5 bps a night on SPY) | No edge after costs |
| 30 Dec 2026 | Option selling as built: SPY put spread, QQQ iron condor, IWM breakout-side spread | 3 | Replay on real option prices, Feb 2024 to Dec 2025, 476 days | Lose USD 7 to 14 a contract (t of -5.6 to -6.9). Win rate 51% to 60%, but wins are small and costs of USD 8 to 16 a trade take the rest. Before costs: about zero | Failed. Kept for five sessions as an order-code test only |
| 30 Dec 2026 | Breakout with SPY market filter (QQQ and IWM, 15 and 30 minute ranges) | 4 | Dec 2021 to Dec 2025 | Develop -0.5 to -1.9 bps, validate -4.7 to +1.6 bps; no t above 0.5 | No edge. The desk's 60-session improvement did not hold on four years |
| 30 Dec 2026 | Option selling, second batch declared before running: hold to 15:15 with no target or stop; strikes 0.25% from the market; both together (per bot) | 9 | Replay on real option prices, Feb 2024 to Dec 2025 | Every design loses USD 6 to 15 a contract (t of -2.3 to -7.4). Bigger credits and fewer exits did not help; holding doubled the worst loss | Failed. Same-day option selling at these sizes does not cover its costs |
| 30 Dec 2026 | Low-cost instrument case (1 bp round trip, as on index futures or commission-free ETF shares): noise band momentum and base breakout, three ETFs | 6 | Dec 2021 to Dec 2025 | Noise band on QQQ: +5.5 bps a day develop (t 2.69, 735 days), +3.5 bps validate (t 0.79, 250 days). SPY: develop t 2.32 but validate flat. IWM negative. Breakout: positive but no t above 1.2 | QQQ noise band passes the first two tests. Lock-box to be opened once; pass means a positive average after costs over 100 or more days |
| 30 Dec 2026 | LOCK-BOX opened once: noise band momentum on QQQ at 1 bp cost | 0 | 29 Dec 2025 to 29 Dec 2026, 252 unseen days | +4.3 bps a day after costs (t 1.29), +10.8% over the year, no leverage | PASSED. Trading on paper as noise-qqq. Independent audit of the test code still to do before any real money |
| 30 Dec 2026 | Third batch, declared before running, all at 1 bp cost: gap follow (3), late-day momentum (3), QQQ against IWM relative momentum (1), noise band unchanged on Dow, gold, long Treasuries and financials (4) | 11 | Dec 2021 to Dec 2025 | Late-day momentum on QQQ: +7.7 bps develop (t 2.43, 311 trades), +1.6 validate. Everything else between -4.4 and +2.0 bps develop with no t above 1.1. Noise band did not carry to the Dow, Treasuries or financials; gold slightly positive | No pass. QQQ late-day momentum is a near miss under rule 12 (needs t above 2.5). The noise band edge looks specific to the Nasdaq |
| 30 Dec 2026 | Stocks in play, from the day trade desk: 5-minute opening range breakout on the S&P 500 stocks with the highest relative volume. Shortlisted setting declared first: top 20, stop 0.10 ATR, conservative entry bar, cost 0.06% | 1 | Jan 2024 to Dec 2025, 484 sessions, 7,546 trades (the desk's own test had 45 sessions) | Cautious entry rule: -0.69R a day (t -22). Generous entry rule: +0.10R a trade, positive in both halves. The whole answer turns on whether the stop was hit inside the 5-minute entry bar, which 5-minute data cannot show | Unresolved, not a pass. Being settled on 1-minute bars |
| 30 Dec 2026 | Recovery desk scoping: buy an S&P 500 stock after a 20% fall over three months, hold a year, against SPY over the same dates. One setting, declared first | 1 | Daily prices, Apr 2016 to Dec 2025, 2,524 signals in 494 stocks | Median return 24.7% against 19.9% for SPY over the same dates. Median excess +2.1% (develop +4.8%, validate +0.2%); 52% beat SPY. The mean excess of +13.5% comes from a few very large winners and from using today's index list | No reliable edge over simply holding the index. The high returns are mostly the market recovering after sell-offs. Not taken forward as a department |
| 30 Dec 2026 | Fourth batch, aimed at SPY, declared first: noise band split by volatility regime. Momentum on volatile days only; fade on calm days only; a switch between the two. SPY and QQQ, 1 bp cost | 6 | Dec 2021 to Dec 2025 | SPY: momentum on volatile days +2.0 bps (t 0.6); fade on calm days -7.0 bps (t -3.5); switch -3.7 bps. QQQ similar: fade on calm days -9.7 bps (t -3.7) | All fail. The idea was backwards: fading calm days loses heavily, which means momentum did best on calm days in the develop period. Noted, not chased, because choosing it now would be fitting to what we have just seen |
| 30 Dec 2026 | Fifth batch, aimed at IWM, declared first. Momentum lost on IWM in every test, so test its mirror image: fade band breaks back to VWAP every day; plus the three regime versions from the fourth batch. 1 bp cost | 4 | Dec 2021 to Dec 2025 | Fade every day: +1.8 bps develop (t 0.8), -1.5 validate. The three regime versions: -1.4 to -3.4 bps develop, all negative in validate | All fail. IWM shows no intraday edge in either direction |
| 30 Dec 2026 | Sixth batch, outside the QQQ index, declared first: the passing noise band rules unchanged on six mega-cap shares (NVDA, TSLA, AAPL, MSFT, AMZN, META, 2 bp cost) and six other markets (semiconductors, energy, oil, silver, emerging markets, high-yield bonds, 1 bp cost) | 12 | Dec 2021 to Dec 2025 | TSLA: +13.9 bps a day develop (t 2.69, 739 days), +5.7 validate. Semiconductors (SMH): +6.3 develop (t 2.07), +4.1 validate. The other ten between -5.0 and +4.6 bps develop, none significant | TSLA clears rule 12's first two tests; lock-box to be opened once (needs a positive year and a combined t above 3). SMH is a near miss |
| 30 Dec 2026 | LOCK-BOX opened once: noise band momentum on TSLA at 2 bp cost | 0 | 29 Dec 2025 to 29 Dec 2026, 252 unseen days | +3.5 bps a day after costs, +8.7% over the year. Combined t across all 1,243 days: 2.63 | FAILED rule 12, which needs a combined t above 3. Positive in all three periods, so it trades on paper as a trial (noise-tsla) |
| 30 Dec 2026 | Calls and puts on Nimble's signal, declared first: express each noise band trade on QQQ as (a) a same-day USD 5 debit spread, (b) a single same-day at-the-money option, (c) the same spread expiring next day. Calls for long, puts for short | 3 | Replay on real option prices, Feb 2024 to Dec 2025, 376 signal trades over 266 days | Per contract a day: same-day spread -USD 8.81 (t -1.1); single option +USD 4.11 (t 0.2, develop +13, validate -23); next-day spread -USD 9.11 (t -1.9) | All fail. The share edge of about 5 bps a day is worth roughly USD 17 a contract, which time decay and spreads more than use up |
| 30 Dec 2026 | Stocks in play, settled on 1-minute bars (resolves the 30 December row, no new attempt) | 0 | Same 7,546 trades, 483 days | Cautious entry: -0.42R a day (t -10.5). Generous entry: -0.09R a day (t -1.8). Negative in both halves either way | FAILED. The earlier +0.10R came from 5-minute bars hiding stops that were hit |
| 31 Dec 2026 | LUCK CHECK (rule 17, run from a separate session, no new attempt) | 0 | Dec 2021 to Dec 2026 | Nimble 4 of 6, Volt 4 of 6, Dusk 4 of 6. All fail selection (t needed 3.38; Nimble 2.94, Volt 2.63, Dusk 1.93) and the unseen year | Luck not ruled out for any of the three. Not cleared for real money |
| 31 Dec 2026 | LOCK-BOX read for the first time: late-day momentum on QQQ (Dusk), as part of that luck check | 0 | 29 Dec 2025 to 30 Dec 2026, 110 trading days | -2.8 bps a day (t -0.8). Combined t 1.93 over 503 days | FAILED. Dusk went on trial without a lock-box opening, so the luck check was the opening, and it cannot be repeated. Mark's decision, 31 December 2026: one more paper trial, then retire if it fails (down more than 10% at 20 sessions, or a net loss at 60). A good trial does not undo this fail |
| 31 Dec 2026 | Seventh batch: prior-day range breakout on QQQ, 30-minute close, fixed stop, 2.5R target | 1 | Dec 2021 to Dec 2025, 1 bp cost | -0.3 bps develop (t -0.2, 562 trades), -1.9 validate (t -0.5, 190) | Fail |
| 31 Dec 2026 | Seventh batch: the same rule with Nimble's noise band as the level | 1 | Same | +6.7 bps develop (t 2.60, 435 trades), -4.3 validate (t -1.2, 134) | Fail. It cleared develop and lost money in validate, which is what rule 12 is there to catch |
| 31 Dec 2026 | Seventh batch: Turnaround Tuesday, SPY and QQQ | 2 | Same | SPY -2.7 bps (t -0.2, 13 trades), QQQ +19.0 (t 1.3, 18 trades). Two validate trades each | Fail. Far too rare to judge: about five trades a year |
| 31 Dec 2026 | Seventh batch: stacked short RSI dip-buy, SPY and QQQ | 2 | Same | SPY -3.5 bps a day develop (t -2.9, 1,962 trades), -3.6 validate (644). QQQ -5.5 (t -3.6, 1,920), -3.9 validate (617) | Fail. It wins on 54% to 59% of days and still loses money: a third fade family to fail |
| 31 Dec 2026 | Seventh batch: flush below the 5-day low, SPY, QQQ, IWM | 3 | Same | Develop +0.8, -0.9, -8.1 bps (47, 45, 74 trades; no t above 0.2). Validate -15.7, -6.9, +5.9 (25, 23, 23) | Fail |
| 31 Dec 2026 | Seventh batch: opening range breakout as published, SPY and QQQ | 2 | Same | SPY +13.4 bps develop (t 2.07, 83 trades), +14.8 validate (t 1.1, 36). QQQ -0.7 (55), +33.3 validate (24) | Fail. SPY is positive in both periods but short of t 2.5 and of 100 trades, and QQQ shows nothing in develop. Vendor claim not confirmed. Lock-box stays shut |
| 31 Dec 2026 | Seventh batch: VWAP two-deviation breakout, QQQ | 1 | Same | +0.7 bps a day develop (t 0.2, 1,088 trades), +0.2 validate (335) | Fail. No edge once costs are paid |
| 31 Dec 2026 | Seventh batch: ATR channel breakout, QQQ | 1 | Same | +12.6 bps develop (t 2.03, 154 trades), -8.8 validate (t -0.4, 53) | Fail |
| 31 Dec 2026 | Seventh batch: MACD with a 200-bar trend, QQQ | 1 | Same | +2.3 bps a day develop (t 1.1, 1,695 trades), -3.8 validate (559) | Fail |
| 31 Dec 2026 | Eighth batch: earnings-day momentum, S&P 500 shares, gap of 2% or more, 09:35 to 15:55, 6 bp cost | 1 | Jan 2022 to Dec 2025, 8,194 results filings from 496 companies; filing times checked against filing headers | +16.2 bps a day develop (t 1.67, 520 days, 3,280 trades), -24.8 validate (t -1.3, 186 days, 1,296 trades). Longs and shorts both lost in validate | Fail. The first run was refused by the SEC (HTTP 403) before any data was read; this is the only run. The options version is dropped, since it needed a pass on shares first |

## Declared before running, 31 December 2026 (seventh and eighth batches)

Written and pushed before any of these ran. Common rules: 5-minute bars, full 78-bar days only, a signal is read at
a bar's close and filled at the next bar's open, the stop is assumed first if stop and target fall in one bar, a gap
through a stop fills at the worse open, flat at 15:50 unless stated, develop and validate only, 1 bp round trip.

| Queue | Idea | Variants | Exact rule |
|---|---|---|---|
| 3 | Prior-day range breakout, QQQ | 2 | First 30-minute close (10:00 to 15:00) beyond (a) the prior day's high or low, (b) Nimble's noise band. The bar must close on the breakout side of its own midpoint, which is the stop. Target 2.5R. One trade a day |
| 4 | Turnaround Tuesday, SPY and QQQ | 2 | Monday closes in the bottom 20% of its range. Tuesday: first 15-minute close at or above Monday's low, up to 15:00. Stop 0.5% below Tuesday's low so far. Target Monday's midpoint; no trade if already above it |
| 5 | Stacked short RSI dip-buy, SPY and QQQ | 2 | RSI(2) below 10, RSI(3) below 20, RSI(5) below 30, signals 10:00 to 15:30. Out on a close above the 5-bar average, or a 1.5% stop |
| 6 | Flush below the 5-day low, SPY, QQQ, IWM | 3 | First bar that trades below the prior five days' low, on at least 3 times its 14-day average volume for that time, closing in the top half of its range. Stop at that bar's low. Long only |
| 7 | Opening range breakout as published, SPY and QQQ | 2 | 09:30 to 09:45 range. First later 15-minute close outside it, on at least 1.5 times the opening bar's volume. Stop at the midpoint, target 2.4R, out at 15:55 |
| 8 | VWAP two-deviation breakout, QQQ | 1 | Close after 10:00 beyond VWAP plus or minus two volume-weighted deviations. Out on a close back through VWAP. Re-entry allowed |
| 9 | ATR channel breakout, QQQ | 1 | First 30-minute close (10:00 to 15:00) beyond the prior close plus or minus one 14-day ATR. No stop |
| 10 | MACD with a 200-bar trend filter, QQQ | 1 | MACD(12,26,9) crosses its signal with price on the same side of the 200-bar EMA, signals 10:00 to 15:30. Out on the opposite cross |
| 2 | Earnings-day momentum, S&P 500 shares | 1 | Reaction day from SEC 8-K item 2.02 filing times (filed before 09:30: same day; after 16:00: next session; between: skipped). Opening gap of 2% or more: go with it at 09:35, out at 15:55. 6 bp round trip. Judged on the average trade per day, so one busy day counts once |
| 31 Dec 2026 | TRIAL STARTED (rule 14, Mark's request, no new attempt): noise band on SMH, rules unchanged from the sixth batch | 0 | Paper from 31 December 2026 | Develop +6.3 bps (t 2.07), validate +4.1 bps. Lock-box unread | On trial as Chip. Not a pass. Early read at 20 sessions |
| 31 Dec 2026 | Ninth batch (declared first, rules in `batch9.py`): VWAP band fade, plain and on range days only, SPY and QQQ | 4 | Dec 2021 to Dec 2025, 1 bp cost, cautious fills | SPY -5.4 bps a day develop (t -5.2, 695 days), -3.8 validate; range days -4.8 (t -4.4), -4.4. QQQ -2.4 develop, +2.0 validate; range days -1.6, -0.3 | Fail. A fourth fade family to fail. The range-day condition did not help |
| 31 Dec 2026 | Ninth batch: EMA pullback continuation, plain, trend days only, mid-morning only, SPY and QQQ | 6 | Same | Plain: SPY +0.7 develop (t 0.4), +1.0 validate; QQQ +0.4, -3.9. Trend days: SPY +1.1 (t 0.5), +8.0 validate; QQQ +4.0 (t 1.45), -0.5. Mid-morning: SPY -2.1, +0.3; QQQ -1.6, -1.7 | Fail. Nothing above t 1.5 in develop |
| 31 Dec 2026 | Ninth batch: prior-day high/low sweep fade, to mid-range (SPY, QQQ, IWM) and to VWAP (SPY, QQQ) | 5 | Same | To mid-range: SPY -2.3 (t -1.4), -1.7; QQQ -0.9, +0.4; IWM -0.5, -0.2. To VWAP: SPY -0.7, -5.1; QQQ -2.1, +4.0 | Fail. No edge after costs |
| 31 Dec 2026 | Ninth batch: VWAP pullback on trend days, SPY and QQQ | 2 | Same | SPY -2.4 bps develop (t -2.0, 459 days), +3.4 validate; QQQ 0.0, -4.4 | Fail |
| 31 Dec 2026 | Ninth batch: 15-minute opening range with VWAP alignment and volume, stop at the range midpoint, half off at 1.5R and half at 2.5R, SPY and QQQ | 2 | Same | SPY +5.9 bps a day traded, develop (t 2.91, 530 trades), +2.9 validate (t 0.70, 199). QQQ +7.2 develop (t 2.76, 619 trades), +4.9 validate (t 1.03, 206). Generous fills change nothing. A second, separately written version agrees trade for trade (`tests/test_orb_vwap_independent.py`) | BOTH CLEAR develop and validate under rule 12. Lock-box to be opened once for each |
| 31 Dec 2026 | LOCK-BOX opened once each: 15-minute opening range with VWAP and volume, QQQ and SPY | 0 | 29 Dec 2025 to 30 Dec 2026 | QQQ +5.4 bps a day traded (t 1.37, 202 trades, +10.8%), combined t 3.20 over 1,027 trades. SPY +5.4 bps (t 1.89, 189 trades, +10.2%), combined t 3.23 over 918 trades | BOTH PASS rule 12 (positive lock-box and combined t above 3). Second and third passes, but one finding: the same rule on two funds that move together. Luck check to follow; paper bot to be built and replay-tested before it trades |
| 31 Dec 2026 | LUCK CHECK (rule 17, no new attempt) on the two opening range passes, against 182 attempts | 0 | Dec 2021 to Dec 2026 | SPY 5 of 6: fails only selection (t 3.23 against 3.44 needed); unseen year t 1.89 (3% by chance); no coin-toss market beat it in 300; positive in all five years; still +3.2 bps at a 3 bp cost. QQQ 4 of 6: fails selection (t 3.20) and the unseen year alone (t 1.37, 9% by chance); passes the rest; +4.4 bps at a 3 bp cost | SPY: LUCK UNLIKELY, the first bot to earn it. QQQ: luck not ruled out. Both still need 60 paper sessions |
| 31 Dec 2026 | PAPER BOTS STARTED (no new attempt): opening range with VWAP and volume as Bell (SPY) and Dash (QQQ), `range_bot.py` version 1.0, built the same day at Mark's request | 0 | Paper from 31 December 2026 | Replay test: 62 trades over 67 made-up days match `batch9.orb_vwap` on every day, including 8 positions carried across the 15:10 hand-over | Status paper. Known gap: exits are market orders sent when a 15-second price check crosses a level, and live volume comes from one exchange's feed, not the full market the test used. The audit will measure both |
| 31 Dec 2026 | Tenth batch, declared before running (rules in `batch10.py`), an IWM desk at Mark's request. Every momentum rule so far lost on IWM, but the rule that passed on SPY and QQQ has not been run on it. (1) Opening range with VWAP and volume, unchanged, on IWM. (2) The same, counted only once SPY has given the same signal that day. (3) SPY leads: trade IWM on SPY's signal, IWM's range midpoint as the stop. Reason for 2 and 3: small companies react to the same news more slowly than large ones. Nothing fitted; cautious fills. Run after the close on 31 December | 3 | Dec 2021 to Dec 2025, 1 bp cost | (1) Unchanged: +4.4 bps develop (t 1.61, 569 trades), +6.5 validate (t 1.27, 193). (2) Confirmed by SPY: +6.5 develop (t 1.63, 322 trades), +11.1 validate (t 1.53, 120). (3) SPY leads: +1.9 develop (t 0.65, 442 trades), +6.9 validate (t 1.27, 166) | All three fail rule 12 (develop t below 2.5). All three are positive in both periods, the first IWM rules to manage that, so (1) and (2) are near misses under rule 14. No lock-box opened. An IWM trial elf needs Mark's choice, because three trials already run (Dusk, Volt, Chip) |
| 31 Dec 2026 | Eleventh batch: noise band with a VWAP exit only, QQQ | 1 | Dec 2021 to Dec 2025, 1 bp cost | +6.6 bps a day develop (t 3.06, 734 days), +1.6 validate (t 0.34, 250) | CLEARS develop and validate. Sent to the older-years check and then the lock-box, below |
| 31 Dec 2026 | Eleventh batch: month-end rebalancing, SPY against TLT | 1 | Dec 2021 to Dec 2025, 1 bp cost | +11.5 bps develop (t 2.00, 91 days), +8.8 validate (t 1.08, 25) | Fail: t short of 2.5 and under 100 develop trades. Near miss. Lock-box stays shut |
| 31 Dec 2026 | Eleventh batch: noise band basket, ten busy shares | 1 | Same, 2 bp cost | +2.1 bps a day develop (t 1.10, 733 days), +1.0 validate (t 0.24, 248) | Fail. The edge does not spread across busy shares |
| 31 Dec 2026 | Eleventh batch: closing-pressure reversal, SPY, QQQ, IWM | 3 | Dec 2021 to Dec 2025, 1 bp cost | Develop -0.5, -3.5, -12.4 bps (75, 106, 80 trades). Validate +47.9, +39.8, +77.2 (17, 23, 14) | Fail. Nothing in three years of develop; the validate gains rest on 14 to 23 trades |
| 31 Dec 2026 | Eleventh batch: turn of the month, SPY, QQQ, IWM | 3 | Dec 2021 to Dec 2025, 1 bp cost | Develop +6.5 (t 0.8), +11.1 (t 1.0), -1.2 bps (141 to 142 days). Validate +15.2, +19.9, +31.1 (47 to 48). All other days: -4.0 to -0.6 develop, -3.5 to -0.8 validate | Fail. Better than other days, but well inside chance in develop |
| 31 Dec 2026 | Eleventh batch: large candle, 60 and 30 minutes, SPY, QQQ, IWM, GLD | 8 | Dec 2021 to Dec 2025, 1 bp cost | 60 minutes: develop +10.3, +27.5, +14.1, -0.9 bps (38 to 87 trades), validate -7.1, -14.6, -2.9, +7.5. 30 minutes: develop +13.5 (t 1.9), +13.8 (t 1.8), +3.7, +2.7 (93 to 172 trades), validate +0.6, -10.9, +3.3, +0.4 | Fail, all eight. No t above 1.9 in develop, and the best ones reversed in validate |
| 31 Dec 2026 | Eleventh batch: first-hour range break, QQQ and SPY | 2 | Dec 2021 to Dec 2025, 1 bp cost | Develop +0.4, -0.4 bps (680, 703 trades). Validate +4.3, -0.6 (231, 239) | Fail. No edge |
| 31 Dec 2026 | Eleventh batch: long-only volatility breakout with a VWAP exit, QQQ and SPY | 2 | Dec 2021 to Dec 2025, 1 bp cost | Develop +5.2 (t 1.2, 277 trades), +2.3 (t 0.7, 257). Validate +3.5 (91), +3.1 (97) | Fail. Positive in both periods, inside chance |
| 31 Dec 2026 | Eleventh batch: Bell's entry with a 0.5R target, QQQ and SPY | 2 | Dec 2021 to Dec 2025, 1 bp cost | Develop +4.4 (t 2.0, 618 trades), +1.2 (t 0.7, 529). Validate +1.2 (206), +1.0 (199) | Fail. Small targets give away most of what the entry earns |
| 31 Dec 2026 | Eleventh batch: pre-market range break, far-side and midpoint stops, SPY, QQQ, IWM | 6 | Dec 2021 to Dec 2025, 1 bp cost | Far side: develop +1.6, +5.7 (t 1.6), -3.4 bps, validate +3.3, -0.3, -2.6. Midpoint: develop +1.6, +4.4, -1.9, validate +3.5, +0.1, -5.4. About 700 develop and 230 validate trades each | Fail, all six |
| 31 Dec 2026 | Eleventh batch: pre-market range fade, SPY, QQQ, IWM | 3 | Dec 2021 to Dec 2025, 1 bp cost | Develop 0.0, -1.2, -2.8 bps (528 to 568 trades). Validate -1.0, -1.1, -0.2 (176 to 184) | Fail. Another fade family with nothing in it |
| 31 Dec 2026 | Eleventh batch: overnight lean, QQQ and SPY | 2 | Dec 2021 to Dec 2025, 1 bp cost | Develop -1.0, +0.3 bps (385, 303 trades). Validate +3.2, +3.9 (107, 79) | Fail |
| 31 Dec 2026 | Eleventh batch: intraday pairs, SPY against QQQ, XLF against SPY | 2 | Dec 2021 to Dec 2025, 1 bp cost | Develop -0.3, +0.3 bps (171, 152 trades). Validate -1.9, +3.3 (51, 56) | Fail |
| 31 Dec 2026 | Options desk: a 12:00 New York sale for Penny and Feather, alone and with the 10:00 sale | 4 | Real option prices, Feb 2024 to Dec 2025 | US dollars a contract a day, base slippage. Penny: 12:00 -6.68 develop (t -3.8, 162 days), -3.42 validate; both -12.10, -8.91. Feather: 12:00 -12.77 (t -6.9, 301 days), -17.01; both -22.84, -29.92. Baseline 10:00: Penny -8.32, Feather -12.08 | Fail. A second sale doubles the losses, not the learning |
| 31 Dec 2026 | Options desk: a second breakout for Rusty (IWM) and Zip (SPY, QQQ, IWM) | 4 | Same | US dollars a contract, base slippage. Rusty -11.17 develop (41 trades), -1.31 validate. Zip: SPY -0.91 (170), -5.95; QQQ -3.44 (142), +14.91; IWM +2.32 (t 0.4, 100), +12.45 | Fail, all four. No develop t above 0.4 |
| 31 Dec 2026 | Older years, fresh data: noise band with a VWAP exit (QQQ) and month-end rebalancing (SPY against TLT) | 2 | Jan 2016 to 23 Dec 2021, 1 bp cost | VWAP exit +3.1 bps a day (t 2.37, 1,475 days; +2.3 at 2 bp). Month-end +4.6 (t 1.31, 202 days) | VWAP exit holds up, so its lock-box may be opened. Month-end does not reach the t of 1.65 set beforehand, though it is positive in all three periods |
| 31 Dec 2026 | Older years, diagnostic on running elves (no attempt, no rule change) | 0 | Same | Nimble +2.8 bps a day (t 2.05, 1,475 days). Bell +0.3 (t 0.22, 1,112 days). Dash +1.2 (t 0.80, 1,194 days). At 2 bp: +1.9, -0.7, +0.2 | Nimble holds up at about half its later size. BELL AND DASH DO NOT: in these six years their rule made nothing that can be told from chance. Their passes rest on data since December 2021 |
| 31 Dec 2026 | Independent check of the VWAP-exit and month-end rules by a separate agent | 0 | Made-up data, six seeds | Its own versions match trade for trade (4,658 and 630 trades); no look-ahead. It found that a few early-close days with after-hours prints can count as full days in `engine.load_bars`, about three for QQQ | Clean. The early-close fault is in the engineering queue; it affects every share test slightly |
| 31 Dec 2026 | LOCK-BOX opened once: noise band with a VWAP exit, QQQ | 0 | 29 Dec 2025 to 31 Dec 2026, 254 days | +2.9 bps a day (t 0.91), +7.4%. Combined t 2.82 over 1,238 days. Nimble made +4.3 over the same year | FAILED rule 12, which needs a combined t above 3. Retired. No trial: it is Nimble's entry on Nimble's fund and did worse, so a trial would teach nothing new |

## Declared before running, 31 December 2026, evening (eleventh batch and second entries)

Written and pushed before any of these ran. Exact rules are in `batch11.py` and `replay_second.py`. Shares: 36
variants, develop and validate only, 1 bp round trip (2 bp for the basket), signal at a bar's close, fill at the next
open, stop first, flat at 15:50. Options: 8 new variants on real option prices, February 2024 to December 2025.
Rule 12 applies to all: t above 2.5 in develop, at least 100 trades, positive validate. Reasons are in the queue as
it stood on 31 December. Times are New York.

- Month-end rebalancing, SPY against TLT (1). Last four sessions; more than 2 points apart for the month.
- Noise band basket: AMD, NFLX, INTC, BA, DIS, BAC, F, BABA, MU, COIN (1). Judged on the daily average.
- Closing-pressure reversal, SPY, QQQ, IWM (3). "The day" is the move from the prior close to 15:30.
- Turn of the month, SPY, QQQ, IWM (3). All other days are shown for comparison, not as an attempt.
- Noise band with only a VWAP exit, QQQ (1). Checked half-hourly; fills at the next open, out at 15:50.
- Large candle, 60 and 30 minutes, SPY, QQQ, IWM, GLD (8). First one a day, signals to 15:00.
- First-hour range break, QQQ and SPY (2). Signals to 15:00.
- Long-only volatility breakout with a VWAP exit, QQQ and SPY (2). One trade a day.
- Bell's entry with a 0.5R target and the stop at the far side, QQQ and SPY (2).
- Pre-market range, SPY, QQQ, IWM (9): break with the far-side stop, break with the midpoint stop, fade.
- Overnight lean, QQQ and SPY (2). 0.3% from 04:00 to 09:30, followed from 09:35 to 11:00.
- Intraday pairs, SPY against QQQ and XLF against SPY (2). Gap measured from the open, signals 10:00 to 15:00.
- Options, a 12:00 sale for Penny and Feather (4): 12:00 only, and both. 10:00 only is the known baseline, not new.
- Options, a second breakout for Rusty (IWM) and Zip (SPY, QQQ, IWM) (4). The first break has failed when price
  returns to the middle of the range; take the next close beyond it before 12:00. Only the extra trade is measured.
  Zip is one at-the-money option.

Rejected without a test, no attempt used: Fed decision days. Eight a year gives about 32 in our data, and rule 6
needs 100 trades, so it could not pass whatever it showed.

## Declared before running, 31 December 2026, late evening (older years)

The eleventh batch left one rule that clears develop and validate (noise band with a VWAP exit, QQQ) and one near miss
from a new source (month-end rebalancing). Nimble shares the first rule's entry, and its result for the lock-box year
is already known, so that year is no longer a clean exam for it. The clean exam is data nobody here has read: 5-minute
bars from January 2016 to 26 December 2021 (`older_years.py`). Rules unchanged, 1 bp round trip, 2 bp shown beside it.

- Two attempts: noise band with a VWAP exit (QQQ), month-end rebalancing (SPY against TLT).
- Three diagnostics on running elves, no attempt and no rule change whatever they show: Nimble, Bell and Dash.
- "Holds up" means a positive average after costs and t above 1.65, fixed now.
- The lock-box is opened for the VWAP-exit rule only if it holds up here and an independent check finds no look-ahead.
  Month-end rebalancing missed the bar in develop, so its lock-box stays shut whatever this shows.

## Declared before running, 1 January 2027 (elf watch, diagnostic, no attempts)

Mark asked why the elves look worse and how to stop it. `elf_watch.py` runs each share elf's rule unchanged from January
2016. No rule is changed or chosen from it. Four possible causes, fixed now:

1. Costs: the older edge was there before costs and too small to pay them.
2. Volatility: the rules need big days, and the older years were calmer.
3. Same-day options: hedging pushes prices the way they are going. Until 14 November 2022 SPY and QQQ had no Tuesday or
   Thursday expiry, so if this is the cause the rules should earn more on Monday, Wednesday and Friday before then.
4. Luck: the later years flatter the rule. Left standing if the first three do not explain the gap.

"Fading" is judged separately, on the last 250 days against everything before. Chip, Acorn and Echo stop at 28 December
2025, so their lock-box stays shut.

Result, 1 January 2027 (`results/elf_watch.md`, average bps a day after costs):

- **Is anyone fading?** Only Dusk: -2.6 over its last 250 trades against +3.6 before (gap t -1.71). Bell +4.4 against +2.2,
  Dash +4.3 against +3.5 and Nimble +4.5 against +3.8 are steady. Volt passes the test, but has made 1.1 to 3.8 a
  day in each year since 2024, after 34.6 in 2022.
- **1. Costs: no.** Bell made +1.3 before costs in 2016 to 2021 (t 1.1) against +6.2 since. Dash +2.2 against +7.3.
- **2. Volatility: part of it.** Since 2022 Bell, Dash and Nimble earn most when the market is volatile. But Bell and Dash
  made little on volatile days before 2022 too (-1.2 and +2.1), so calmer years do not explain the gap.
- **3. Same-day options: fits, not proven.** Before daily expiries all four SPY and QQQ elves earned more on expiry days
  (Bell +3.4 against +0.6, Dash +4.2 against +0.3), but no gap has a t above 0.9.
- **4. Luck: not ruled out.** Bell and Dash were chosen for doing well from 2022, so some of the later figure is selection.
- **No filter follows.** Calm days still made money on average for Nimble, Bell and Dash, so skipping them would cut profit.

## Dusk retired and a successor declared before running, 1 January 2027

**Retired:** Dusk (late-day momentum, QQQ), Mark's decision. Lost its unseen year and rated "Faded" by the elf watch.

**Why the old rule may have faded:** leveraged funds must buy after a rise and sell after a fall, near the close. One
study finds the effect in single shares; an earlier version of it says the fund effect has shrunk over time. A QQQ
rule leans on the most crowded, most liquid place to trade it.

**Successor idea:** follow the same forced flow where the funds are largest for the share's size. An SEC paper puts
single-share fund assets at USD 8.98bn on Tesla and USD 8.17bn on NVIDIA at December 2025. Rules in `dusk2.py`. Entry
15:00 and exit 15:50 are Dusk's own times, unchanged, so nothing is fitted. The 1% trigger becomes "more than the
share's own average daily move over the prior 14 days", because 1% is nothing for these names. Two attempts:

1. TSLA and NVDA, equal weight across whichever triggers, 2 bp cost.
2. SMH (semiconductors, home of the large three-times funds), 1 bp cost.

Diagnostics, no attempt: both rules on 2016 to 2021, before single-share funds existed; and the same rule on BA, DIS,
BAC and F, which have no large leveraged funds. If the control does as well as rule 1, the reason is wrong and a pass
does not count. Rule 12 applies. Lock-box stays shut until both back-test periods clear and an independent check is done.

Result, 1 January 2027 (`results/dusk2.md`, average bps per day traded, after costs):

- **1. TSLA and NVDA: FAIL.** Develop +0.9 (t 0.26, 447 days), validate -4.9 (154 days). It lost in 2024 and 2025, when the
  funds were largest, which is the opposite of what the reason predicts.
- **2. SMH: FAIL.** Develop +2.6 (t 0.93, 308 days), validate +0.9 (98 days).
- **Control:** develop -4.3 (t -2.38), validate +1.4. The control did worse in develop, as the reason predicts, but better in
  validate. The older years: +3.0, +0.4 and -3.4.
- No lock-box opened. No settings will be changed to rescue either. Following the day's move into the close is finished
  as a rule on its own: it has now failed on QQQ, SPY, IWM, TSLA with NVDA, and SMH.

Total 15 variants. Rule 12 applies to all: t above 2.5 in develop, at least 100 trades, positive validate.

## Twelfth batch, 1 January 2027: outside earlier thinking (declared before running; all ten failed)

Mark asked for ideas from outside everything tried so far and a full research day. Rules in `batch12.py`, checked on
made-up prices by `tests/test_batch12.py` (no rule reads a price from after its decision time). Data: 5-minute bars
from January 2016, lock-box removed; develop is the first 75% of days, validate the rest. Rule 12 applies to all ten:
t above 2.5 in develop, at least 100 trades, positive validate. Reasons and sources are in the queue entry P1 to P5.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| P1a | Gold by day: short GLD 09:35 to 15:50, every day | 1 bp | Develop -1.0 bps a day (t -0.73, 1,864 days), validate -3.6 (t -1.57, 621) | Fail. Gold did not fall by day in these years |
| P1b | Short GLD only on days that open above the prior close | 1 bp | Develop -1.8 (t -1.05, 1,005 days), validate -8.3 (t -2.74, 371) | Fail, and worse: after a higher open gold kept rising by day, most of all in 2022 to 2025 |
| P1c | Short GDX 09:35 to 15:50, every day | 2 bp | Develop -1.9 (t -0.44, 1,864 days), validate -7.8 (t -1.38, 620) | Fail |
| P2a | Sector leaders and laggards: at 10:00 long the top two of 11 sector funds, short the bottom two, to 15:50 | 1.5 bp | Develop -1.8 (t -2.10, 1,864 days), validate -1.5 (t -1.22, 620). Before costs -0.3 | Fail. Nothing there before costs in either direction |
| P2b | The same, held 15:30 to 15:50 only | 1.5 bp | Develop -2.0 (t -12.27), validate -1.2 (t -4.43). Before costs -0.3 | Fail. The leaders give back a third of a basis point into the close, far less than the cost of trading it |
| P3a | Friday pinning on ten busy shares: at 14:30, 0.3% to 1.0% from the nearest strike, trade towards it | 2 bp | Develop +0.2 (t 0.15, 353 Fridays), validate -1.6 (t -0.60, 121) | Fail. Placebo days: Monday +0.2, Tuesday -5.3 (t -3.2), Wednesday -4.5 (t -2.7), Thursday -0.8 in develop. Fridays lose less than midweek, so there is a trace of pinning, but no profit |
| P3b | The same on third Fridays only | 2 bp | Develop -3.1 (t -1.00, 85 days), validate -6.8 (27 days) | Fail |
| P5a | Bitcoin down 3% or more from Friday 16:00 to Monday 09:00 New York: short QQQ for the day | 1 bp | Develop +21.0 (t 0.75, 17 Mondays), validate -53.4 (t -1.19, 10). Bitcoin bars start January 2021: 261 Mondays, 28 with a fall of 3% or more | Fail: too few trades to judge, and the sign turned in validate |
| P5b | The same, short IWM | 1 bp | Develop -16.4 (t -0.41, 17), validate -57.7 (t -1.62, 10) | Fail |
| P5c | The same, short COIN and MSTR equally | 6 bp | Develop +6.9 (t 0.05, 14), validate -189.5 (t -0.86, 9) | Fail |

Placebo, reported and not counted: the pinning rule on Mondays to Thursdays. P4 (news or no news) needs a news
download and is declared separately when that is built.

## P4, news or no news, 1 January 2027 (declared before running)

Rule and reasons in `news_moves.py`; checked by `tests/test_news_moves.py`. About 120 large US shares, 15-minute bars
from January 2016, lock-box never downloaded. A share that has moved 2% or more by 10:00 is traded from the 10:00 open
to the 15:45 open. Headlines count only if first published after the prior close and by 09:30. Results-worded
headlines put the share out of the test (earnings were the eighth batch). 6 bp a round trip; each day's trades share
the pot. Known bias: today's list of large companies.

| # | Variant | Result | Decision |
|---|---|---|---|
| P4a | Fade the move when no headline names the share | Not tested as declared. The headline feed on our plan keeps nothing before 29 April 2026 (checked with `news_probe.py`), so every move was labelled "no news". What ran was a fade of every 2% move by 10:00: develop -15.7 bps a day (t -2.97, 1,876 days), validate -0.3 (t -0.05, 628) | Void. The unlabelled fade loses, which is the ordinary drift after a big move and says nothing about headlines |
| P4b | Follow the move when a headline names it (three shares or fewer in the headline) | Not run: no headlines before 29 April 2026, all of it inside the lock-box year | Void. Blocked on data, not failed |
| P4c | Both together | Not run, as P4b | Void |

## Declared before running, 1 January 2027 (thirteenth batch)

Written and pushed before any of these ran. Exact rules are in `batch13.py`. Five attempts. Rule 12 applies to all: t above 2.5
in develop, at least 100 trading days, positive validate. Times are New York. The lock-box (29 December 2025 on) is not read.

1. **Treasury auction days, TLT (1).** Short 09:35 to 12:55, long 13:05 to 15:50 on days with a 10, 20 or 30-year auction closing
   at 13:00, dates from the US Treasury. 1 bp on each of the two trades. Dealers must take each issue and hedge it first.
2. **Month-end duration buying, TLT (1).** Long 09:35 to 15:50 on the last three sessions of each month, 1 bp. Index funds must buy
   longer bonds as the index changes, whatever the price.
3. **Oil inventory report fade, USO (1).** Wednesdays in weeks with no federal holiday from Monday to Wednesday. If the 10:30 to
   10:35 bar moves 0.3% or more, take the other side to 11:00, 2 bp. Hedgers trade at once and overshoot.
4. **EMA and VWAP cross, 3-minute bars, QQQ and SPY (2).** The 9 EMA crossing session VWAP from 09:45 to 15:30, reversed on the
   opposite cross, out at 15:50, 1 bp. A reel idea Mark asked for. No clear payer, so a fail is expected.

Split for 1 to 3: develop 2016 to 2022, validate 2023 to 28 December 2025, because they trade few days a year. Split for 4:
the usual December 2021 to December 2024, then to 28 December 2025. Scheduled early closes are left out by calendar.

Controls, not attempts: 1 and 2 on every other day, and 3 on days with no report. If a control does as well as its rule, the
reason is wrong and a pass does not count. TLT's share of this data was already read once, as one leg of the month-end
rebalancing test, so item 2 is not a fully fresh look.

**Rejected without a test, no attempt used: overnight favourites fade by day.** The published gap is about 15 bps a day between
the top and bottom tenth of shares. Two legs at 6 bps leave 3 bps before any decay. A study of 97 published effects finds
them 58% smaller after publication, which would leave about 6 bps against 12 bps of cost.

**First run and a fault, 1 January 2027.** On the first run item 1 made +9.8 bps a day in develop (t 2.54, 201 days) and +6.7 in
validate (t 1.23, 108 days). An independent check then found a fault in the day list, so that result is withdrawn and the
lock-box stays shut. Three corrections, fixed here before seeing what any of them does to the result:

- Use the length each issue was OFFERED at. The first list used the "original" length, which the Treasury can change after
  the result: 5 November 2019 was a 3-year auction relabelled as a 10-year. That is look-ahead.
- Leave out the Treasury's small test auctions (under USD 1bn). 2 December 2021 looks like one.
- Count auction days with a market halt. The first run dropped one, probably 12 March 2020, and a live trade could not have.

No rule, time, cost or fund is changed. This is a correction, not a new attempt. Item 1 needs t above 2.5 in develop again on
the corrected days. If it falls short it has failed, and it is not adjusted further. The result is also shown at 1.5 and 2 bp
a trade, because one cent on TLT is now about 1.15 bp.

**Result, 1 January 2027: all five failed** (`results/batch13.md`, average bps per day traded, after costs).

| Date | Idea | Variants | Data | Result | Decision |
|---|---|---|---|---|---|
| 1 Jan 2027 | Thirteenth batch: Treasury auction days, TLT | 1 | Jan 2016 to Dec 2025, corrected day list, 2 trades a day at 1 bp each | Develop +8.0 (t 1.99, 200 days), validate +6.7 (t 1.23, 108 days). At 1.5 bp a trade, nearer today's spread: +7.0 and +5.7. Other days lost 4.7 and 2.3 | Fail, needs t 2.5. Near miss. The first run's t of 2.54 rested on two wrong days and a dropped one. 2019 supplies over half of the develop gain; 2020, 2022 and 2025 lost |
| 1 Jan 2027 | Thirteenth batch: month-end duration buying, TLT | 1 | Same, 1 bp | Develop +8.5 (t 2.49, 249 days), validate +4.2 (t 0.75, 103 days). Other days lost 2.2 and 0.8 | Fail, by 0.01, and the bar does not move. Near miss. 2022 to 2025 averages about +2.6, against +10.3 from 2016 to 2021 |
| 1 Jan 2027 | Thirteenth batch: oil inventory report fade, USO | 1 | Same, 2 bp | Develop +9.1 (t 1.32, 171 trades), validate -3.4 (46 trades). Days with no report: -8.8 and -16.9 | Fail. A fifth fade family to fail |
| 1 Jan 2027 | Thirteenth batch: EMA and VWAP cross, 3-minute bars, QQQ and SPY | 2 | Dec 2021 to Dec 2025, 1 bp | QQQ +0.5 (t 0.13, 2,063 trades), validate -7.7 (665). SPY +0.9 (t 0.33, 2,107), validate +0.2 (644) | Fail. The reel's rule, as we had to guess it, shows no edge |

The Treasury's own record confirms both excluded days: 5 November 2019 was offered as a 3-year, and 2 December 2021 was a USD 25m
test auction. The corrected list has 24 days a year to 2019, 32 in 2020 and 36 a year since, as the calendar says it should.
No lock-box was opened. The code written to open it has been removed.

## Fourteenth batch, 1 January 2027: earnings spillover and a seven-day bitcoin desk (declared before running; all five failed)

Rules and reasons in `spillover.py` and `crypto_desk.py`; checked by `tests/test_spillover.py` and
`tests/test_crypto_desk.py`. Lock-box never downloaded (spillover) or dropped before any rule (bitcoin).

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| S1 | Earnings spillover: a company opens 3% or more away after results; trade its quiet rivals the same way, 09:35 to 15:55. Eleven fixed industry groups, 2016 onwards | 6 bp | Develop -3.6 bps a day (t -0.50, 453 days), validate -4.6 (t -0.38, 198). 3,462 rival trades from 893 events, 53 companies. Before costs +2.4 a day | Fail. No follow-through in rivals after the open. By group it is scattered: oil +55, airlines -67 a trade, which is what chance looks like |
| S2 | The same, only the first event of each group in each calendar quarter | 6 bp | Develop -10.0 (t -0.90, 207 days), validate +22.1 (t 1.01, 76) | Fail. Opposite signs in the two periods |
| C1 | Bitcoin day trend, long only: up 1% by 08:00 UTC, buy, sell at 23:00 UTC | 50 bp | Develop -11.7 bps a trade (t -0.56, 238 days), validate -50.1 (t -1.73, 67). Before fees +29.9. At the 30 bp maker fee: +8.4, then -30.1 | Fail. There is a small gross edge but the fee is larger than it, and validate is negative at either fee |
| C2 | Bitcoin, New York hours: up 1.5% by 14:00 UTC, buy, sell at 21:00 UTC | 50 bp | Develop -72.3 (t -5.10, 253 days), validate -29.5 (t -1.06, 64). Before fees -13.7 | Fail before fees |
| C3 | C1 on Saturdays and Sundays only | 50 bp | Develop -121.4 (t -2.85, 41 days), validate -12.2 (7 days) | Fail. No case for a weekend elf at this broker's fees |

Bitcoin cannot be sold short at this broker, so C1 to C3 are long only. Results at the 30 bp maker fee are reported
beside the 50 bp figure but the test is judged at 50.

## Fifteenth batch, 1 January 2027: how large orders are allowed or scheduled to trade (declared before running)

Rules and reasons in `batch15.py`; checked by `tests/test_batch15.py`. 30-minute bars from January 2016; lock-box never
downloaded.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| B1 | Buyback windows: 25 large repurchasers, held 10:00 to 15:30 against SPY on days outside each company's results blackout (35 days before results to the session after) | 3 bp | Develop -3.6 bps a day (t -4.96, 1,881 days), validate -2.2 (t -1.51, 627). Before costs -0.3. Placebo, the same on blackout days: -4.2 and +0.4 | Fail. No sign that open buyback windows lift these shares against SPY inside the day; the placebo looks the same |
| B2 | Same time tomorrow: about 120 large shares ranked on their average last-half-hour return over 20 sessions; top tenth against bottom tenth, 15:30 to the close | 4 bp | Develop -1.8 bps a day (t -5.49, 1,856 days), validate -3.3 (t -6.61, 622). Before costs +1.8 | Fail. The published pattern is there before costs (+1.8 bps a day) but a 4 bp round trip on about 24 shares takes more than all of it. Would need costs under 2 bp, which large-share spreads do not give at the close |

Placebo for B1, reported and not counted: the same trade on blackout days.

Considered today and NOT tested, because published work already answers them (no attempt counted):
- The overnight drift (buying share futures around the European open after a closing sell-off). The New York Fed
  authors who found it reported in July 2026 that it has averaged close to zero since 2021.
- Trading ahead of the end-of-day rebalancing of leveraged volatility funds. A 2020 study found it is not
  profitable after transaction costs.

## Sixteenth batch, 1 January 2027: the end-of-day reversal in shares (declared before running)

Rule and reason in `batch16.py`; checked by `tests/test_batch16.py`. About 120 large US shares, 30-minute bars from
January 2016; lock-box never downloaded. Source: Baltussen, Da and Soebhag, "End-of-day reversal" (April 2025).

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| R1 | At 15:30 buy the tenth of shares with the worst return since the prior close and short the best tenth; leave at the close | 4 bp | Develop -3.5 bps a day (t -9.13, 1,858 days), validate -3.0 (t -4.84, 616). Before costs +0.6. Negative every year | Fail. The reversal is there before costs but is a sixth of the 4 bp cost |
| R2 | The same, ranked on the return since today's open | 4 bp | Develop -3.7 (t -9.76, 1,870 days), validate -3.3 (t -5.86, 622). Before costs +0.4. Negative every year | Fail, as R1. With B2 this closes last-half-hour trades across many shares: each has a real but tiny effect that a basket's costs swamp |

## Declared before running, 1 January 2027 (seventeenth batch)

Two untested ideas from a list of ten Mark sent; he asked for IWM as well. Six attempts. Rules in `batch17.py`, checked against a
second version on made-up prices. 1 bp round trip. Develop 2016 to 2022, validate 2023 to 28 December 2025. Rule 12 applies to
each: t above 2.5, at least 100 trades, positive validate. The lock-box is not read. A fail is expected from both.

1. **Compression clock, SPY, QQQ, IWM (3).** From 10:30 to 14:30, if the last 30 minutes' range is the smallest for that time of
   day in 20 sessions, follow the first 5-minute close outside it within 30 minutes. Stop at its far side, out at 15:50.
   Reason: in a quiet spell traders who sell the range leave stops just outside it, and those orders must be filled when
   it breaks. Weakness: quiet spells tend to predict the size of the next move, not its direction.
2. **Failed move, SPY, QQQ, IWM (3).** Bell's breakout signal, loud volume included. If a 5-minute bar closes back inside the opening
   range within 30 minutes, trade against the breakout. Stop at its extreme, target the far side, out at 15:50.
   Reason: traders who bought the break are trapped and have to sell. Weakness: five fade families have already failed.

Controls, not attempts: the same break of any 30-minute range, and failed breakouts on ordinary volume. If a control does as
well as its rule, the stated reason is wrong and a pass does not count.

**Result, 1 January 2027: all six failed** (`results/batch17.md`, average bps a trade after costs).

| Date | Idea | Variants | Data | Result | Decision |
|---|---|---|---|---|---|
| 1 Jan 2027 | Seventeenth batch: compression clock, SPY, QQQ, IWM | 3 | Jan 2016 to Dec 2025, 1 bp | Develop: SPY +0.8 (t 0.75, 795 trades), QQQ +3.0 (t 1.95, 816), IWM -2.6 (t -1.75, 890). Validate: -1.2 (356), -2.7 (349), -0.8 (405) | Fail. All three lost in validate. Breaks of any 30-minute range did about as well, so quietness adds nothing |
| 1 Jan 2027 | Seventeenth batch: failed move on loud volume, SPY, QQQ, IWM | 3 | Same | Develop: -0.5 (t -0.32, 431 trades), +1.2 (t 0.64, 532), -2.4 (t -1.24, 506). Validate: -0.4 (180), -2.3 (226), -0.3 (228) | Fail. A sixth fade family to fail. Loud failures did not reverse more than ordinary ones in any consistent way |

**Looked at and not tested, 1 January 2027, no attempt used** (ideas 11 to 15 of the same list, and a reel):

- Price rejection memory: a close cousin of the sweep and fade rules, which have all failed.
- Market reaction delay: already tested as SPY leading IWM (tenth batch; Echo is the trial) and as earnings spillover.
- Failed prediction, and behaviour fingerprint: no payer named, so rule 3 stops them. Both search for patterns first and look
  for a reason afterwards, with many settings to choose between.
- Liquidity vacuum: needs the depth of the order book, which we do not have.
- VWAP with the 9 EMA (reel, "USD 29,000 in one day"): tested this morning in the thirteenth batch. Failed on QQQ and SPY.

## Eighteenth batch, 1 January 2027: the Treasury calendar (declared before running)

Mark asked whether near misses can be combined or changed to help them pass. Settings are not changed: that is
tuning. This joins the two TLT near misses of the thirteenth batch, each exactly as tested, into one rule with one
reason (a price-insensitive flow in long Treasuries on known dates). It counts as a new attempt. **It was formed
after both parts were seen, so its develop figure flatters it by construction** (the two best of five were chosen).
The expected develop t is about 3.2 for that reason alone. The honest test is the lock-box, opened once, and the luck
check after it. Rule in `batch18.py`; checked by `tests/test_batch18.py`.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| T1 | TLT: the auction trade on 10, 20 and 30-year auction days, otherwise long 09:35 to 15:50 on the last three sessions of the month | 1 bp a trade | Develop +8.3 bps a day (t 3.18, 449 days), validate +5.5 (t 1.41, 211 days); both periods t 3.41. At 2 bp a trade: +6.8 (t 2.62) and +4.0. By year: 2016 +21.2, 2017 +8.9, 2018 +2.4, 2019 +24.2, 2020 -6.5, 2021 +13.6, 2022 -2.6, 2023 +14.5, 2024 -2.3, 2025 +4.1 | Clears the develop bar, as it was bound to: it joins the two best of five. Not a pass. Lock-box opened once: failed, see below |

Reported beside it, not a separate attempt: the same at 2 bp a trade.

**Lock-box opened once for the Treasury calendar, 1 January 2027: FAILED.** The second, separately written version
agreed with the first on all 660 days. On the unseen year (29 December 2025 to 31 December 2026) the rule lost
10.6 bps a day (t -2.23, 68 days): auction days -9.0 (30 days), month-end days -11.8 (38 days). At 2 bp a trade,
-12.0. Across all three periods t 2.83, below the 3 needed. Both parts lost, so neither is carried forward as a
trial: a rule that loses in its unseen year is not a near miss (rule 14). What this shows: joining the two best
results of a batch produced a develop t of 3.18 exactly as arithmetic said it would, and the only data nobody had
seen said no. The Treasury-dates lead is closed unless a new reason appears.

## Nineteenth batch, declared 1 January 2027 before running: bond shock and absorption

From Mark's list of ten further ideas (numbers 16 to 25). Two have a payer we can name and have not been tested.
Rules in `batch19.py`, checked by `tests/test_batch19.py`. 30-minute bars from January 2016, lock-box not downloaded.
Settings are fixed here and will not be changed after the result.

**Result, 1 January 2027: all five failed** (`results/batch19.json`, average bps a trade after costs, develop to 3 July 2023).

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| A1 | Bond shock: first half-hour bar (closing 10:00 to 14:30) in which TLT moves 3 times its 20-session average. TLT up: long XLU and XLRE, short SPY, half the pot a side; TLT down: the reverse. In at the next bar's open, out at 15:30 | 2 bp | Develop -0.7 bps a trade (t -0.64, 589 trades), validate -0.2 (t -0.10, 220). Before costs +1.5 | Fail. The sectors do move with bonds in the same half hour (link 0.14), but nothing is left for the half hours after |
| A2 | The same signal: long GLD when TLT jumps, short GLD when it drops | 1 bp | Develop -1.4 (t -0.75, 632 trades), validate -2.7 (t -0.88, 223). Before costs -0.7 | Fail. Gold moves with bonds at once (link 0.29) and does not lag |
| B1 | Absorption, bar version, SPY: day has moved at least its usual amount from the open, then a bar (closing 10:30 to 14:30) with 1.5 times its usual volume that moves no more than a third of its usual amount. Trade against the day's move to 15:30 | 1 bp | Develop -10.4 (t -1.62, 112 trades), validate +4.6 (t 0.43, 38). Before costs -5.6 | Fail |
| B2 | The same on QQQ | 1 bp | Develop -0.4 (t -0.05, 139 trades), validate -12.2 (t -1.76, 47). Before costs -2.4 | Fail |
| B3 | The same on IWM | 1 bp | Develop -10.2 (t -1.55, 140 trades), validate +1.9 (t 0.19, 45). Before costs -6.2 | Fail. On all three funds the day's move tended to carry on after a loud, still bar. That is the trend Nimble already trades, and a seventh fade family to fail. Not to be turned round and re-run: that would be choosing the side after seeing the result |

**The other eight of the ten, looked at and not tested, no attempt used:**

- 16 Exhaustion without reversal, 21 False volatility breakout: fades of a move. Six fade families have failed, the last
  two this morning (compression clock, failed move on loud volume, seventeenth batch).
- 17 Stop-loss cascade: prior-day highs and lows were tested both ways (breakout, third batch; sweep and fade, ninth).
- 18 Time-of-day anomaly: the published form is "same time tomorrow", declared as B2 of the fifteenth batch and
  waiting to run. Searching all 78 five-minute slots on three funds would be 234 tests with no reason behind them.
- 22 Relative strength rotation: sector leaders and laggards, twelfth batch. Before costs -0.3 bps, so neither
  following nor fading them pays.
- 23 Micro-trend persistence: what Nimble's noise band already trades. No separate payer.
- 24 Spread behaviour: needs the order book, which we do not have. The list itself says wide spreads eat the edge.
- 25 Strategy disagreement: no payer named; pattern first, reason afterwards (rule 3). Kept as engineering item L
  (which elves are the same trade), where it is useful.
- 19 in its true form needs every trade marked buy or sell. Ten years of that for SPY is beyond the free data
  allowance, so B1 to B3 are the bar version and a fail there does not settle the tick version.

## Twentieth batch, declared 1 January 2027 before running: European close, mega-cap breadth, VIX against price

From five further ideas Mark sent. Today's share-basket tests found real effects of under 2 bps that a 4 bp basket cost
swallowed, so these three each trade ONE fund at 1 bp. Rules in `batch20.py`, checked by `tests/test_batch20.py`.
30-minute bars from January 2016, lock-box not downloaded. Settings are fixed here and will not be changed afterwards.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| E1 | European close reversal, SPY: at 11:30 New York, if the move from the open is at least its 20-session usual size, trade against it from 11:30 to 12:30 | 1 bp | Develop -0.5 bps a trade (t -0.42, 730 trades), validate -5.2 (t -2.74, 259). Control read at 13:00: -2.2, -3.1 | Fail. The morning move carried on after 11:30, more so since 2023 |
| E2 | The same on QQQ | 1 bp | Develop -1.8 (t -1.27, 761), validate -6.9 (t -2.97, 259). Control: -3.7, -5.2 | Fail, as E1. The control loses as much, so the European close is not special: a fade of the day's move loses at any hour. That is Nimble's trend seen from the other side |
| M3 | Hollow move, QQQ: first bar closing 10:30 to 14:30 at a new high for the day with four or more of NVDA, AAPL, MSFT, AMZN, META, GOOGL down on the day: short to 15:30. Mirror at a new low | 1 bp | Develop +2.4 (t 0.65, 582), validate -11.0 (t -2.14, 210). Negative every year since 2021 | Fail |
| M4 | In-step move, QQQ: the same bar with five or more of the six up on the day: buy to 15:30. Mirror at a new low | 1 bp | Develop +5.2 (t 2.41, 1,374), validate +0.2 (t 0.04, 434). By year 2023 +4.1, 2024 +2.9, 2025 -3.3 | Fail. Just under the 2.5 bar in develop and flat in validate. It buys a new high when the big shares agree, which is trend following on QQQ and overlaps Nimble. Not proposed as a trial: validate is nil and it adds no separate trade (engineering item L would measure the overlap) |
| V5 | VIX against price, SPY: first bar closing 10:30 to 14:30 at a new low for the day while VIXY falls over that bar: buy to 15:30. New high while VIXY rises: short | 1 bp | Develop -4.0 (t -2.10, 854), validate +0.1 (t 0.04, 342) | Fail. Through a futures fund, a calm VIX at a new low did not mark a turn |

Reported beside E1 and E2, not counted: the same rule read at 13:00 and held to 14:00, when nobody's market is closing.
VIXY holds VIX futures, so V5 is a stand-in for the index, which is not in our data.

**The other two of the five, not tested, no attempt used:**

- Gamma pin and flip: needs today's open option contracts by strike. Recording began today (queue item 10); a rule can be
  declared after 60 sessions. Friday pinning on shares failed in the twelfth batch.
- QQQ against SPY pairs: tested in the eleventh batch (-0.3 develop, -1.9 validate). Fail.

## Twenty-first batch, declared 1 January 2027 before running: expectation failure on QQQ

From Mark's hybrid note ("trade the failure of the expected move"). Its one measurable core is tested as written in
`batch21.py` (checked by `tests/test_batch21.py`): QQQ's 30-minute return against what SPY and its six largest shares
imply, from a fit on the prior 60 sessions only. First bar closing 10:00 to 14:30 with a gap of 2 standard deviations
or more; trade QQQ against the gap. Settings fixed here.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| X1 | Against the gap, out one bar later | 1 bp | Develop -2.1 bps a trade (t -1.63, 879 trades), validate -0.3 (t -0.13, 321). Before costs -0.6 | Fail. A typical gap is 5 bps and none of it comes back in the next half hour |
| X2 | Against the gap, out at 15:30 | 1 bp | Develop -4.3 (t -1.34, 879), validate -0.5 (t -0.11, 321). Before costs -2.3 | Fail. At 30-minute bars QQQ is already in line with its shares; the note itself says any real gap lasts seconds, which we cannot trade or test on our data |

Not tested, no attempt used: the note's 0 to 100 score with five weights, three learned classes and a trade selector.
Every weight and class boundary is a setting fitted to the past, and four of the five inputs failed on their own today
(hollow moves, pairs, VIX against price, time of day); the fifth (gamma) has no data yet. The note's own test, "keep a
part only if it helps on unseen data after costs", is rule 12.

## Older years for the two IWM near misses, declared 1 January 2027 before running

Mark asked again whether near misses can be turned into passes. Changing their settings is tuning. Fresh data is fair.
Acorn (opening range on IWM, unchanged) and Echo (the same, only after SPY's signal) were tested on December 2021 to
December 2025 only. January 2016 to December 2021 has never been read for either. Both run there exactly as they stand
(`older_years.py`), at 1 bp and 2 bp. Not a new attempt: same rules, unseen data, one reading. "Holds up" means positive
after costs with t above 1.65, as for the other elves. It cannot make a rule 12 pass, because rule 12 needs develop t
above 2.5; it can strengthen or end the case for the trials. Known beforehand: Bell and Dash, the same rule on SPY and
QQQ, did not hold up in these years (t 0.22 and 0.80).

Result, 1 January 2027 (`results/older_years.md`, 1,506 sessions): **neither holds up.** Acorn +1.0 bps a trade at 1 bp
(t 0.62, 1,208 trades), nil at 2 bp; 2021 was its only strong year (+8.4). Echo -2.5 (t -1.08, 690 trades), -12.6 in 2020.
With Bell and Dash this makes four readings of the opening range rule before 2022, all flat or worse: the rule's edge
begins in 2022. The trials starting 4 January stand as trials (rule 14), and this reading goes on their record.

## Twenty-second batch, declared 1 January 2027 before running: holding overnight and for a few days

**Mark's decision, 1 January 2027: research may now test positions held overnight and for several days.** Until today
every rule closed the same day. This changes the risk: a position held overnight can gap past any stop. No running elf
holds overnight, and none will until a rule passes and Mark decides how the session's close-out step should treat it
(that step is a safety step and is not edited by research). Rules in `batch22.py`, checked by `tests/test_batch22.py`.
Daily opens and closes from January 2016, 1 bp a round trip, lock-box not downloaded. Settings fixed here.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| N1 | Night premium, SPY: buy every close, sell the next open | 1 bp | Develop +2.0 bps a night (t 1.13, 1,883 nights), validate +5.5 (t 2.32, 627). Before costs +3.9. 2022 -6.5. Worst night -11.0% | Fail (develop t below 2.5). Positive in both periods, and unhedged: one night in March 2020 cost 11% |
| N2 | The same on QQQ | 1 bp | Develop +2.9 (t 1.43, 1,882), validate +7.7 (t 2.47, 627). Before costs +5.1. 2022 -9.9. Worst night -10.2% | Fail, as N1. The premium is there and is paid for carrying gap risk, which a day-only desk never takes |
| T3 | Turn of the month held through, SPY: in at the close of the second-to-last session, out at the close of the third session of the new month | 1 bp | Develop +32.0 bps a trade (t 1.54, 89 trades), validate -4.5 (t -0.14, 30) | Fail. 2020 alone made +123.5; validate negative |
| R4 | Three falls and a bounce, SPY: after three lower closes buy the close; sell at the first higher close or the fifth session's close | 1 bp | Develop +32.4 bps a trade (t 1.74, 88 trades), validate +60.7 (t 2.36, 31). 74% and 77% winners. Worst trade -8.2%. Above the market's usual rise over the same sessions: +22.6 (t 1.18) and +47.9 (t 1.85) | Fail rule 12 (develop t, and 88 trades against 100). Positive in both periods |
| R5 | The same on QQQ | 1 bp | Develop +58.7 bps a trade (t 3.11, 90 trades), validate +53.1 (t 2.14, 25). 74% and 80% winners, positive every year since 2017. Worst trade -4.9%. Average hold 1.6 sessions. Above the market's usual rise: +46.3 (t 2.39) and +38.1 (t 1.47) | **Near miss, the strongest yet outside trend following.** Clears develop t (3.11 against 2.5) and validate, and misses rule 12 only on count: 90 develop trades against 100. The lock-box stays shut. About a fifth of the result is the market's ordinary rise in these years. Not a day trade: it holds overnight, so a trial needs Mark's decision on the close-out step |

### Added to the twenty-second batch, declared before running: the published RSI(2) rule

Mark sent a QuantifiedStrategies post: buy SPY at the close when RSI(2) is below 15, sell at the first close above the
previous day's high. It is the same trade as R4 and R5 (buy a short fall, sell the bounce) defined another way, so it
is a second reading of one idea and not independent evidence. Run exactly as published, no stop and no time limit.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| Q6 | RSI(2) below 15 at the close, out at the first close above yesterday's high, SPY | 1 bp | Develop +58.6 bps a trade (t 3.04, 113 trades), validate +39.2 (t 1.58, 38). 75% and 74% winners. Worst trade -7.3%, longest hold 15 sessions, average 3.4. Above the market's usual rise over the same sessions: +40.2 (t 2.01) develop, +7.9 (t 0.29) validate | Clears rule 12 in develop and validate. Caution: in validate most of the result is the market's own rise. Independent re-check, then one lock-box opening (`lockbox22.py`). Verdict below |
| Q7 | The same on QQQ | 1 bp | Develop +77.5 (t 3.45, 109 trades), validate +75.3 (t 2.19, 39). 73% and 80% winners, one losing year (2018). Worst trade -8.8%, longest hold 15 sessions. Above the market's usual rise: +49.6 (t 2.10) and +40.6 (t 1.08) | Clears rule 12 in develop and validate. Independent re-check, then one lock-box opening. Verdict below. Shares 41% of its entry days with R5, so the two are one idea |

### Added to the twenty-second batch, declared before running: the published VIX spike rule

Mark sent a second QuantifiedStrategies post: when the VIX closes at a new 20-day high with its 5-day RSI above 70, buy
SPY; sell at the first close above the previous day's high. Reason: the price of protection spikes when sellers are
forced, and whoever buys then is paid for it. The same family as the RSI bounce (buy fear, sell the bounce, same exit).
One change from the post, made for honesty and declared here: the VIX closes 15 minutes after shares do, so the buy is
at the NEXT open, not that day's close. VIX closes come from Cboe's published history. If that file cannot be reached,
VIXY (a fund of VIX futures) stands in and the row says so. One attempt either way; if both run, the index is the test
and VIXY is reported beside it.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| V8 | VIX at a 20-day closing high with RSI(5) above 70: buy SPY at the next open, out at the first close above yesterday's high | 1 bp | VIX index from Cboe: develop +30.0 bps a trade (t 1.35, 71 trades), validate +52.9 (t 1.37, 25). 78% and 80% winners; 2018 -103.6. Worst trade -6.1%. Above the market's usual rise: +12.5 (t 0.54) and +19.4 (t 0.47). VIXY stand-in beside it: +52.5 (t 1.51, 48) and +41.1 (t 0.93, 17) | Fail rule 12 (develop t 1.35, and 71 trades against 100). Positive in both periods, but most of it is the market's own rise over the days held. 31% of its entries fall the day after an RSI bounce entry, so it is largely the same trade with fewer signals. Useful by-product: Cboe publishes daily VIX closes back to 1990 free, so the index is now in our data for daily rules |

### Added to the twenty-second batch, declared before running: internal bar strength (a reel Mark sent)

Rule as shown (italian_founder, citing "151 Trading Strategies"): at the close, where is price in the day's range, 0 at the
low and 1 at the high? Below the level, buy; sell at the first later close above 0.5. No stop, no target. Levels as
published: 0.10 for the Nasdaq 100 fund, 0.20 for the Dow and S&P funds. The different level for one fund looks chosen
after the fact, so it is run as published and not adjusted. The same family as the RSI bounce (buy a weak close, sell
the recovery). Reason, as for the bounce: whoever buys a close near the low is paid for taking the other side of
late selling. Daily bars from January 2016, 1 bp, lock-box not downloaded.

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| I9 | Internal bar strength below 0.10, out above 0.5, QQQ | 1 bp | Develop +62.4 bps a trade (t 3.97, 164 trades), validate +47.4 (t 2.16, 49). 71% and 76% winners, every year positive. Worst trade -7.7%, longest hold 9 sessions, average 1.6. Above the market's usual rise: +50.0 (t 3.12) and +31.9 (t 1.41) | Clears rule 12 in develop and validate. Independent re-check, then one lock-box opening (`lockbox_ibs.py`). Verdict below |
| I10 | Below 0.20, out above 0.5, DIA | 1 bp | Develop +25.4 (t 2.57, 253 trades), validate +16.5 (t 1.29, 86). Worst trade -8.9%, longest hold 11. Above the market's usual rise: +16.2 (t 1.61) and +3.8 (t 0.28) | Clears rule 12 in develop and validate, narrowly (2.57 against 2.5). Lock-box opened once. Verdict below |
| I11 | Below 0.20, out above 0.5, SPY | 1 bp | Develop +31.3 (t 3.00, 259 trades), validate +22.9 (t 1.75, 80). Worst trade -7.8%, longest hold 9. Above the market's usual rise: +22.0 (t 2.07) and +8.4 (t 0.62) | Clears rule 12 in develop and validate. Lock-box opened once. Verdict below. About a third of the RSI bounce's entry days are also entry days here: related, not the same |

Not tested, no attempt used: the same reel's 12-month momentum on the Nasdaq 100 (hold only if last month closed above
the close 12 months earlier). One decision a month and about ten changes of position in ten years, against the 100
trades rule 6 needs. It is a slow market-timing rule, like "the day gives back the night".

**Lock-box opened once each for internal bar strength on QQQ, DIA and SPY, 1 January 2027: QQQ PASSED, DIA PASSED
narrowly, SPY FAILED.** A second, separately written version gave identical trades on the data already seen (213, 339
and 339) before the unseen year was used (`lockbox_ibs.py`, `results/lockbox.json`).

| Fund | Develop | Validate | Lock-box, 2026 | All three periods | Verdict |
|---|---|---|---|---|---|
| QQQ, below 0.10 | +62.4 (t 3.97, 164) | +47.4 (t 2.16, 49) | +70.0 bps a trade (t 2.47, 18 trades, 72% winners, worst -0.9%) | t 4.88, 231 trades | Pass |
| DIA, below 0.20 | +25.4 (t 2.57, 253) | +16.5 (t 1.29, 86) | +18.7 (t 1.05, 40 trades, worst -3.8%) | t 3.04, 379 trades | Pass, by 0.04 on the combined t |
| SPY, below 0.20 | +31.3 (t 3.00, 259) | +22.9 (t 1.75, 80) | -7.0 (t -0.35, 26 trades) | t 3.32 | Fail: lost in the unseen year |

Read together, not one by one: the same rule passed on one fund clearly, on one by a hair and failed on the third. That
is what a real but modest effect with a fitted level looks like, and the reel's level for QQQ (0.10) differs from the
other two (0.20). QQQ is the only one to carry forward with any confidence. It is the same family as the RSI bounce
(buy a weak close, sell the recovery), so it adds trades to that idea and is not another strategy. Holds 1.6 to 2.1
sessions, so it needs rule 20. Still to do: the luck check on QQQ and DIA.

**Bar strength on QQQ against the other elves, 1 January 2027** (`results/elf_watch.md`, daily results since December 2021):
it moves with the RSI bounce at 0.52 (QQQ) and 0.48 (SPY), and with the trend elves at -0.05 to 0.09. So it is half the
bounce idea again and half its own: worth about half an extra strategy, not a whole one. Its luck check was started at
19:45 UK and had not finished by 20:12; read `results/luck.md` for `ibs-qqq` and `ibs-dia` before building anything.

**Looked at and not tested, 1 January 2027, no attempt used: "NQ Frontier Stack"** (a post Mark sent). Twelve strategies
sold as one system for Nasdaq futures. No rule is published, so there is nothing to test, and its size runs from 1 to
21 contracts against a buy-and-hold line with no borrowing, so its chart cannot be compared with anything. Its one
usable point is the one the desk already acts on: several unrelated rules in one book beat any single rule.

**Lock-box opened once each for the RSI(2) bounce on SPY and on QQQ, 1 January 2027: BOTH PASSED rule 12.**
A second, separately written version of the rule gave identical trades on the data already seen (151 on SPY, 148 on QQQ)
before the unseen year was used (`lockbox22.py`, `results/lockbox.json`).

| Fund | Develop | Validate | Lock-box, 31 Dec 2025 to 31 Dec 2026 | All three periods |
|---|---|---|---|---|
| SPY | +58.6 bps a trade (t 3.04, 113) | +39.2 (t 1.58, 38) | +32.2 (t 1.44, 22 trades, 77% winners, worst -2.4%) | t 3.64, 173 trades |
| QQQ | +77.5 (t 3.45, 109) | +75.3 (t 2.19, 39) | +68.2 (t 1.52, 21 trades, 62% winners, worst -3.3%) | t 4.37, 169 trades |

What to hold against it, stated before anyone is pleased:
- It is ONE idea on two funds that move together, not two strategies.
- It is not a day trade. It holds 3.5 sessions on average and up to 15, with no stop in the published rule. The worst
  trade in ten years was -8.8%. No running elf may hold overnight until Mark decides how the close-out step treats it.
- It only buys, in a decade when shares rose. Over the market's own rise for the same sessions it made +22.7 bps a trade
  on SPY and +55.2 on QQQ in the unseen year; on SPY in validate almost all of it was the market's rise.
- The unseen year alone is 22 and 21 trades (t about 1.5). QQQ's leans on two trades of +4.8% and +5.5%.
- The last trade of the year was still open and is counted at its loss on 31 December.
- About 15 trades a year a fund. Rule 11 expects an elf to trade on 30% of sessions by session 20; this is in a trade on
  roughly a fifth of sessions.
Still to do before it counts for anything beyond paper: the luck check (rule 17). The older-years check is already
inside its develop period, which starts in 2016.

**Luck check on the RSI(2) bounce, 1 January 2027** (`results/luck.md`, 288 attempts, data from 2016):
QQQ **luck unlikely, 5 of 6**; SPY **luck not ruled out, 4 of 6**. Both pass the placebo (none of 300 coin-toss
markets matched them), neighbours (RSI levels 10, 20, 25 and 30 all make money: a plateau, not a spike), spread and
bootstrap. Both fail "unseen year on its own" (about 20 trades, chance if no edge 0.09 and 0.07). SPY's t of 3.53 sits
just under the 3.56 that the best of 288 no-skill ideas reaches one time in twenty; QQQ's 4.28 is over it. The check's
by-year line counts only years with 20 trades, so it read two years: treat that item as weak for this rule.

**The bounce in the book** (`results/elf_watch.md`, since December 2021, marked daily): its daily results move with the
trend elves at 0.05 to 0.12, so it is a separate strategy; SPY and QQQ bounce move together at 0.85, so they are one.
On its own it is rougher than the trend elves (Sharpe 0.66 SPY and 1.10 QQQ, deepest falls 13.1% and 16.0%, both in
2022). Nimble, Bell, Dash and the two bounce funds at a fifth each: Sharpe 1.74 against 1.71 for the three, and a
deepest fall of 3.8% against 6.6%. Back-test figures, which flatter.

## Sizing study, declared 1 January 2027 before running (engineering item M, and one attempt)

In `elf_watch.py` (`sizing`). For information: Kelly size, a quarter of it and the worst 1% of days for Nimble, Bell and
Dash. One tested idea, counted: **S1, the book with each elf smaller in wild markets.** Size each day = the fund's normal
day range (median of the prior 250 sessions) over its recent one (mean of the prior 20), between a quarter and the
whole pot, known before the open. Reason: the same rule risks more money on a wild day for the same edge. Judged on the
book's Sharpe and deepest fall in develop and validate against the book as it trades now. It is a new version under
rule 18, not a change to a running elf, and no risk limit moves without Mark.

S1 result, 1 January 2027 (`results/elf_watch.md`): **no gain, not adopted.** Book as now: Sharpe 1.76 develop, 1.55 validate,
deepest fall 6.6%. Sized by calm: 1.86 and 1.54, deepest fall 5.3%, but a fifth less money made (3.7 bps a day against 4.7)
because size only ever goes down. Validate shows no improvement. Kelly for information: Nimble 15x the pot, Bell 22x,
Dash 16x; a quarter of that is about 4x to 5x. These come from back-test figures that flatter, so they say the elves
are not over-sized at 1x, not that borrowing is wise. Worst day: Nimble -2.1%, Bell -1.6%, Dash -2.4%.

## Options desk: sell only when options are dear, declared 1 January 2027 before running (queue item 11)

Penny (put spread, SPY) and Feather (condor, QQQ) exactly as built, on real option prices from February 2024, lock-box
not read (`replay_dear.py`, checked by `tests/test_dear.py`). Implied move: the at-the-money call plus put for that
day's expiry at the entry, over the share price. Realised: the fund's average absolute move from 10:00 to the close
over the prior 20 sessions. Reason: a seller is paid only when options price in more movement than arrives. A new
version under rule 18, not a change to the running elves. Base case 1 cent of slippage a leg each way; stress 2 cents.

| # | Variant | Result | Decision |
|---|---|---|---|
| D1 | Penny, only on days when implied is above realised | Base case: develop -8.79 USD a trade (t -3.94, 174 trades), validate -5.03 (38). Every day: -8.32 and -7.75 | Fail. Selling only on dear days loses as much as selling every day |
| D2 | Penny, only when implied is at least 20% above realised | Develop -6.91 (t -2.27, 115), validate -1.12 (26) | Fail. Less bad, still a loss, and 2 cents of slippage a leg makes it -9.55 |
| D3 | Feather, only when implied is above realised | Develop -13.96 (t -4.35, 227), validate -23.45 (66). Every day: -12.08 and -19.42 | Fail. Worse than every day |
| D4 | Feather, only when implied is at least 20% above | Develop -16.90 (t -3.53, 129), validate -17.83 (46) | Fail. Options were 'dear' on 57% of days for SPY and 63% for QQQ (median implied 6% and 10% above realised), yet the spreads lose on those days too. The premium is smaller than four legs of costs on a USD 2-wide same-day spread. Closes the same-day spread designs: nine versions have now failed |

**Rejected without a test, 1 January 2027, no attempt used: the day gives back the night** (queue item 12). The published
signal has a seven-year half-life and forecasts the next quarter. Ten years of our data holds one or two separate
readings of it. Not a day trade.

**Luck check on internal bar strength, read 1 January 2027, 21:40 UK** (`results/luck.md`, 295 attempts): QQQ **luck unlikely, 6 of 6**,
the first rule here to clear every item, selection (t 4.90 against 3.56) and the unseen year on its own (+70.0 bps a trade,
t 2.47, 18 trades) included. DIA **luck not ruled out, 4 of 6** (t 2.86; unseen year t 0.98). DIA goes no further, as already decided.

## Twenty-third batch, declared 1 January 2027 (evening run) before running: pinning on same-day volume, and weak closes in country funds

Rules in `batch23.py`, checked by `tests/test_batch23.py`. Settings fixed here. Nothing from 29 December 2025 onwards is requested
from the data feed. Rule 12 applies: develop t above 2.5 on 100 or more trades and a positive validate before any lock-box.

- **K1 (SPY) and K2 (QQQ), same-day pinning.** The rule promised in queue.md. Real option volume since February 2024: at 12:00 New York
  find the strike, within 1% of the price, with the most same-day contracts traded since 09:30 (calls plus puts). If the price
  is at least 0.10% from it, trade shares towards it at 12:05; out at the strike, or at 15:30. 1 bp. Reason: if market makers
  are net long the busiest strike, their hedging sells rises and buys dips around it. Weak prior, stated now: Cboe puts net
  same-day hedging at 0.2% of S&P liquidity at most, and a 2026 Princeton thesis finds no support for the hedging channel.
- **C1 and C2, weak closes in 13 country funds** (EWJ EWH FXI EWU EWG EWQ EWP EWA EPI EWD EWS EWI EWY: the published list without its
  two US funds). Daily bars from January 2016. Buy a fund's close when it sits in the bottom tenth of the day's range. C1: sell
  at the next close, as published. C2: sell at the first later close in the upper half of the range, our QQQ exit. Each fund
  has a thirteenth of the pot. 4 bp a round trip (8 bp shown beside it). Judged on the book's daily result, so 13 funds falling
  together count as one day, not 13 trades. Reason: late sellers of a fund whose home market is shut need someone to
  carry it until that market opens, and pay for it. Published evidence (Quantpedia, December 2026) is positive but halved since
  2013, before costs. That study runs to October 2026, so our lock-box year is not unseen by the world.
- **C3, IWM.** Internal bar strength below 0.10, out above 0.5, exactly as it passed on QQQ. 1 bp. A replication on the one large US
  index fund not yet tried.
- **Diagnostic, no attempt, no rule change whatever it shows: does deciding at 15:55 keep the edge?** The swing rules were tested at
  the 16:00 close, but the elves decide and trade at 15:55. The RSI bounce (SPY, QQQ) and bar strength (QQQ) are re-run with
  the 15:55 price for signal and fill, on 5-minute bars from 2016 to 26 December 2025.

Rejected without a test, no attempt used: **buy the close after late selling, sell the next open** (the overnight drift). The New York
Fed's own follow-up of 1 July 2026 finds the drift has averaged close to zero since 2021, because late order imbalances shrank.

**Result, 1 January 2027, 22:05 UK** (`results/batch23.json`, develop to 27 June 2023 for shares, to 9 July 2025 for pinning):

| # | Variant | Cost | Result | Decision |
|---|---|---|---|---|
| K1 | Pinning on same-day volume, SPY | 1 bp | Develop -1.3 bps a trade (t -0.41, 206 trades), validate -3.5 (t -1.09, 71). Before costs -0.8 | Fail |
| K2 | The same on QQQ | 1 bp | Develop -4.8 (t -1.35, 242), validate -5.1 (t -1.44, 78). Before costs -3.9 | Fail. The price reached the busiest strike on 45% and 47% of days, but the days it did not cost more. Not to be turned round. Closes pinning: shares on Fridays and both index funds have now failed |
| C1 | 13 country funds, weak close, out at the next close | 4 bp | Develop +2.9 bps of pot a day in use (t 2.61, 1,092 days, 2,233 purchases), validate +2.0 (t 1.21, 375 days). At 8 bp: +2.3 (t 2.05) and +1.4 | Clears develop and validate, less well than C2 and not at 8 bp. Same idea as C2, so not carried forward and its lock-box stays shut |
| C2 | The same, out at the first close in the upper half | 4 bp | Develop +3.9 (t 3.19, 1,250 days, 2,133 purchases), validate +3.8 (t 1.72, 439 days). At 8 bp: +3.4 (t 2.77) and +3.3 (t 1.50). Lost in 2018 and 2023; 2020 was three times any normal year. Above the funds' usual rise: +3.0 (t 2.44) and +2.9 (t 1.32) | Clears develop and validate, and still does at double the cost. Independent re-check, then one lock-box opening (`lockbox23.py`). Verdict below |
| C3 | IWM, bar strength below 0.10, out above 0.5 | 1 bp | Develop +33.8 bps a trade (t 2.20, 169 trades), validate +46.6 (t 1.91, 48). 65% and 75% winners | Fail (t 2.20 against 2.5). Positive in both periods: a near miss. Same family and same days as the other bounce elves, so no trial is proposed |

Two runs, and why. The first run kept only days with all 78 five-minute bars. Trading halts leave gaps, so it dropped the halted
days of March 2020 and misread C3 (develop t 1.89) and the 15:55 check. The second run keeps them and matches the logged trade
counts exactly (151, 148 and 213). C1, C2, K1 and K2 never used that frame and did not change. C3 fails either way.
Worth knowing: without those few days the SPY bounce falls from +53.7 to +28.1 bps a trade (t 3.42 to 1.60). QQQ's hardly moves.

**Deciding at 15:55 keeps the edge (diagnostic, to 26 December 2025, 1 bp):**

| Rule | At the 16:00 close | At 15:55, as the elves trade | Same entry days |
|---|---|---|---|
| RSI bounce, SPY (Spring) | +53.7 bps a trade (t 3.42, 151) | +48.0 (t 3.38, 153) | 88% |
| RSI bounce, QQQ (Pogo) | +76.9 (t 4.09, 148) | +82.8 (t 4.81, 153) | 95% |
| Bar strength, QQQ | +58.9 (t 4.51, 213) | +61.5 (t 4.79, 206) | 66% |

Bar strength picks different days a third of the time, because five minutes can move a close off the low. The result holds.

**Independent re-check of C2 before the lock-box, by a separate agent:** a third version written from the declaration matched both of
ours on 40 made-up markets, no later data leaks in, costs are right. Its warnings, kept here: any positive lock-box year will
pass, because the combined t already sits at about 3.6, so the unseen year tests little more than the sign; part of the profit is the
funds' ordinary rise; and bar strength on three US funds has already been opened on the same year.

**Lock-box opened once for weak closes in country funds (C2), 1 January 2027: PASSED rule 12, weakly** (`results/lockbox.json`).

| Period | Result at 4 bp, bps of pot a day in use |
|---|---|
| Develop | +3.9 (t 3.19, 1,250 days) |
| Validate | +3.8 (t 1.72, 439 days) |
| Lock-box, 29 Dec 2025 to 31 Dec 2026 | +2.8 (t 0.69, 190 days, 301 purchases). At 8 bp: +2.3. Above the funds' usual rise: +1.8 (t 0.45). Worst day in eleven years -3.6% |
| All three | t 3.60 |

What to hold against it: the unseen year on its own is chance (t 0.69). South Korea (EWY) and Japan (EWJ) made 67.0 of the 69.6 points
the 13 funds made between them, and the other eleven together made about nothing. The two earlier periods carried it over the line,
as the re-check said they would. The same family as the other bounce rules. **No elf is built.** It needs the luck check, a 15:55
reading, a measured spread for each fund, and a pot large enough for 13 whole-share positions (USD 300 each today) first.

**Coil built, waiting, 1 January 2027:** bar strength on QQQ (`bounce-ibs-qqq`, `swing_bot.py`) under rule 20. Status `ready`; the master
bot releases her when Pogo has closed one real paper trade. Her replay test matches `batch22.ibs_bounce` trade for trade while
sharing QQQ with Pogo. No new attempt.

**Second independent read of the overnight machinery, 1 January 2027** (asked for in queue.md before Monday). It found faults that had not
yet had a chance to bite. Fixed tonight, each with a test: one failed call to the broker was read as "nothing held" and would have
written off a real holding; a part-filled or unfilled swing order was recorded as filled; an order could be sent twice if its
status could not be read; a start hours early would have slept past the job's time limit and taken the close-out with it; another
elf's fault skipped the 15:55 decision. Not fixed, because it is the close-out step and not research's to edit: see queue.md, item N.

## Earlier decades for the daily rules, declared 2 January 2027 before running

Mark asked what more can be tested on the elves the luck check has "not ruled out", so that nothing that works is
dropped. "Not ruled out" drops nobody: every one of them trades on paper from 4 January. The honest extra test is more
unseen data. Our own data starts in 2016, but free daily prices go back to 1993 (SPY), 1998 (DIA), 1999 (QQQ) and 2000
(IWM). So the rules that hold for days are run unchanged on every year before 2016 (`decades.py`): Spring and Pogo's
RSI(2) bounce, Coil's bar strength on QQQ, bar strength on the Dow (passed narrowly) and on SPY (failed its lock-box).
One reading, not a new attempt, and it cannot change a rule 12 verdict. "Holds up": positive after costs, t above 1.65.
Costs at 1 bp and at 10 bp, because spreads were far wider before 2001. Two further rows are a reading of the idea
only (RSI bounce on the Dow and on small companies), not candidates for elves.

Nimble and Dash cannot be read this way: they trade inside the day and free five-minute data does not exist before
2016. Both have already been read on older years (rule 17) and on other funds; their remaining test is paper trading.

Result, 2 January 2027 (`results/decades.md`): **every bounce rule holds up on 1993 to 2015, in every stretch including
2000 to 2002 and 2008 to 2009, and still at 10 bp a trade.**

| Rule | Years | Trades | At 1 bp | At 10 bp | Above the market's own rise | Worst trade |
|---|---|---|---|---|---|---|
| Spring, RSI(2) bounce, SPY | 1993 to 2015 | 380 | +53.0 bps (t 4.99) | +44.0 (t 4.14) | +37.3 (t 3.39) | -12.5% |
| Pogo, RSI(2) bounce, QQQ | 1999 to 2015 | 278 | +66.1 (t 3.90) | +57.1 (t 3.37) | +51.2 (t 2.96) | -18.1% |
| Coil, bar strength, QQQ | 1999 to 2015 | 423 | +55.0 (t 4.37) | +46.0 (t 3.65) | +48.1 (t 3.80) | -12.7% |
| Bar strength, Dow | 1998 to 2015 | 666 | +26.2 (t 4.35) | +17.2 (t 2.86) | +20.4 (t 3.34) | -6.7% |
| Bar strength, SPY (failed its lock-box) | 1993 to 2015 | 868 | +24.8 (t 5.00) | +15.8 (t 3.18) | +17.7 (t 3.52) | -6.5% |
| Reading only: RSI bounce, Dow | 1998 to 2015 | 296 | +44.3 (t 3.22) | +35.3 | +31.3 (t 2.22) | -14.6% |
| Reading only: RSI bounce, IWM | 2000 to 2015 | 255 | +39.8 (t 2.26) | +30.8 | +23.5 (t 1.29) | -16.2% |

The free source agrees with our own data on 2016 to 2025 (Spring 152 trades at +52.4 against 151 at about +54).
What it changes and what it does not:
- Spring's "luck not ruled out" rested on a t of 3.53 against a bar of 3.57 and a thin unseen year. 380 more trades at
  t 4.99 on data it had never seen settle that question as far as a back-test can. The same for Pogo and Coil.
- Bar strength on the Dow passed rule 12 by 0.04; earlier decades say the effect is real there (t 4.35), if small.
- Bar strength on SPY failed its lock-box and stays failed under rule 12. But 868 earlier trades at t 5.00 say 2026 was
  a poor year for a live rule, not the end of a dead one. Kept on a watch list (queue), not an elf.
- Held against it: the rule was published about 2008, so 1993 to 2007 is where its authors found it; 2008 to 2015 is
  the fair part, and it is positive there too. These use the official close, and a real order goes minutes earlier.
  The worst trades are far worse than in our ten years (-18% on QQQ): size the swing elves on that, per rule 20(e).
- For rule 19(a), the swing elves' older-years check is this table.


## Twenty-fourth batch, declared 2 January 2027 before running: daily rules on the long history

Free daily prices from 1993 (SPY) and 1999 (QQQ), VIX closes from 1990. Develop on every year before 2016 at 5 bp a round
trip (spreads were wider then), validate on January 2016 to 28 December 2025 at 1 bp, and only a rule that clears both
gets one reading of 2026. Rules in `batch24.py`, checked by `tests/test_batch24.py`. Settings fixed here.
Said plainly: for V1, F2 and F3 the validate years are not blind, because the same rules were run on them on 1 January
(all three were positive). Their develop years and 2026 are blind. For the rest every period is new.

| # | Variant | Result | Decision |
|---|---|---|---|
| V1 | VIX at a 20-day closing high with RSI(5) above 70: buy SPY at the next open, out at the first close above yesterday's high (it failed on 1 January on trade count alone: 71 against 100) | Develop +52.0 bps a trade at 5 bp (t 3.34, 212 trades, 1993 to 2015), validate +34.3 at 1 bp (t 1.78, 97). Above the market's own rise: +36.8 (t 2.30) and +13.2 (t 0.65). Worst trade -10.9% | Clears develop and validate. One reading of 2026 (`lockbox24.py`). Verdict below |
| F2 | Three lower closes, buy the close, out at the first higher close or the fifth session: SPY | Develop +32.1 (t 4.21, 306), validate +46.3 (t 3.19, 122). Above the market: +25.4 (t 3.27) and +36.0 (t 2.43). Worst -7.7%, deepest fall of the run 10.3% | Clears both, strongly. One reading of 2026. Verdict below |
| F3 | The same on QQQ (near miss on 1 January: t 3.11 on 90 trades) | Develop +74.1 (t 4.09, 230, from 1999), validate +54.4 (t 3.27, 114). Above the market: +67.5 (t 3.70) and +41.4 (t 2.41). Worst -13.4%, deepest fall 18.7% | Clears both, strongly. One reading of 2026. Verdict below |
| T4 | Version of Spring's rule: RSI(2) below 15 only when the close is above the 200-day average, SPY | Develop +51.9 (t 5.58, 254), validate +42.3 (t 2.83, 116). Worst -10.2%, deepest fall 12.3% and 7.3%. Spring's rule as it stands: +49.2 (t 4.63, 380) and +52.4 (t 3.38, 152), worst -12.5%, deepest fall 15.7% and 8.6% | Clears both. Against the rule as it stands: the same average on a third fewer trades, a smaller worst trade and a shallower deepest fall. A trade-off, not a plain improvement: it earns less in total. One reading of 2026. Verdict below |
| T5 | The same version of Pogo's rule, QQQ | Develop +53.8 (t 3.75, 170), validate +54.2 (t 2.68, 111). Worst -8.8%, deepest fall 8.6% and 10.0%. Pogo's rule as it stands: +62.4 (t 3.68, 278) and +74.2 (t 3.98, 150), worst -18.1%, deepest fall 27.6% and 12.7% | Clears both. Against the rule as it stands: a lower average and fewer trades, but the worst trade halves and the deepest fall drops from 27.6% to 8.6%. One reading of 2026. Verdict below |
| S6 | Version of Spring's rule: add an exit at any close 5% or more below the entry, SPY | Develop +38.8 (t 3.18, 394), validate +50.0 (t 2.87, 158). Worst -9.3%, deepest fall 26.0% and 13.0% | Clears on its own figures but is WORSE than the rule as it stands on every count: lower average, and a deeper fall (26.0% against 15.7%). Not carried forward, lock-box not opened |
| S7 | The same version of Pogo's rule, QQQ | Develop +25.5 (t 1.23, 302), validate +70.4 (t 3.30, 157). Deepest fall 74.4% in develop, against 27.6% without the stop | Fail. **The stop does harm.** It sells the low the rule exists to buy and then re-enters: in 2000 to 2002 it turned a 27.6% fall into 74.4%. Settles item (d) of the swing queue: no catastrophe stop; control the risk by size, as rule 20(e) says |
| M8 | Turn of the month held through (second-to-last session to the third of the next month), SPY | Develop +26.5 (t 1.99, 275), validate +22.4 (t 1.28, 119). Above the market's own rise: +10.0 (t 0.75) and -2.2 | Fail. Over four sessions it earns about what holding the fund earns |
| H9 | The session before a US market holiday, close to close, SPY | Develop +2.2 (t 0.31, 202), validate +14.6 (t 1.77, 94) | Fail. Nothing there before 2016 |

T and S are judged against the rule as it stands (shown beside them, not counted), on the average trade and the deepest
fall of the run of trades. Reasons: V, F as before (forced selling pays whoever buys it). T: a fall in a rising market is
more often a pause than a break. S: the worst trade in 33 years was -18%, and rule 20(e) sizes on it; a stop could allow a
larger size, or could sell the very low the rule exists to buy. M: month-end money. H: sellers step back before a closure.

**Lock-box read once each for five rules of batch 24, 2 January 2027: ALL FIVE PASSED rule 12.** A second, separately
written version of each gave identical trades on the years already seen (309, 428, 344, 370 and 281 trades) before 2026
was used (`lockbox24.py`, `results/lockbox.json`).

| Rule | Develop (to 2015, 5 bp) | Validate (2016 to 2025, 1 bp) | 2026 | All periods |
|---|---|---|---|---|
| VIX spike, SPY | +52.0 (t 3.34, 212) | +34.3 (t 1.78, 97) | +113.4 bps a trade (t 4.99, 12 trades, worst -0.2%) | t 4.15, 321 trades |
| Three falls, SPY | +32.1 (t 4.21, 306) | +46.3 (t 3.19, 122) | +41.2 (t 1.76, 20 trades) | t 5.50, 448 |
| Three falls, QQQ | +74.1 (t 4.09, 230) | +54.4 (t 3.27, 114) | +59.2 (t 1.90, 16 trades) | t 5.25, 360 |
| RSI bounce above the 200-day average, SPY | +51.9 (t 5.58, 254) | +42.3 (t 2.83, 116) | +44.9 (t 1.93, 19 trades) | t 6.44, 389 |
| RSI bounce above the 200-day average, QQQ | +53.8 (t 3.75, 170) | +54.2 (t 2.68, 111) | +28.8 (t 0.79, 16 trades) | t 4.66, 297 |

How to read five passes in an afternoon, said before anyone counts them as five strategies:
- They are ONE idea, the one Spring and Pogo already trade: buy a short, sharp fall in a broad US share fund, sell the
  bounce a few days later. Three definitions of "a fall" (RSI, three lower closes, a VIX spike) and one filter.
- What they add is confidence, not breadth. The idea now holds on 33 years, three definitions, two funds, and an unseen
  year for each. It is the best-supported thing on the desk.
- 2026 samples are 12 to 20 trades each. The VIX spike's +113 bps is 12 trades in a year that suited it.
- The rule was in print by 2008. Every figure uses the official close; a real order goes a few minutes earlier.
- Not day trades: all need rule 20.
- Still to do before any of them gets an elf: how much their trades overlap with Spring's and Pogo's, and the luck check.
  The swing desk does not grow until Spring and Pogo have traded cleanly (plan).

## Twenty-fifth batch, declared 2 January 2027 before running: the bounce on funds listed in London

Mark asked whether the desk can work UK markets so the day starts earlier. Alpaca lists US shares only. Trading 212's
API covers Invest and Stocks ISA accounts with a practice mode, buying only, which is all the bounce rules do. First
question: does the idea exist in London-listed funds on their own London closes? Rules unchanged (`batch25.py`).
Free daily prices, develop on every year before 2016 at 10 bp a round trip, validate on 2016 to 28 December 2025 at
5 bp (London spreads are wider; no stamp duty on these funds). Single-day bad ticks are dropped by a rule fixed in
the code before the data was seen, and the count is reported.

| # | Variant | Result | Decision |
|---|---|---|---|
| L1 | RSI(2) bounce on ISF.L (FTSE 100 fund) | Develop +38.8 bps a trade (t 2.21, 124 trades, 2009 to 2015), validate +10.6 (t 0.61, 162). Above the fund's own rise: +30.2 and +2.2. Worst trade -19.3% | Fail. Nothing left over the fund's own rise since 2016 |
| L2 | Three falls and a bounce on ISF.L | Develop +2.3 (t 0.13, 104), validate -3.7 (t -0.35, 147) | Fail. No bounce in the FTSE 100 fund |
| L3 | RSI(2) bounce on IUSA.L (S&P 500, London line, in pounds) | Develop +26.0 (t 1.52, 113), validate +27.1 (t 1.87, 152). Above the fund's own rise: +9.1 and +7.4 | Fail. Positive, but most of it is the fund's own rise |
| L4 | Three falls and a bounce on IUSA.L | Develop -7.6 (t -0.41, 86), validate +42.2 (t 5.03, 137) | Fail: negative in develop and 86 trades. The two periods disagree, which is what a weak or absent effect looks like |
| L5 | RSI(2) bounce on EQQQ.L (Nasdaq 100, London line) | Develop +115.5 (t 1.75, 99), validate +44.2 (t 3.00, 159). 416 days dropped as bad ticks | Fail, and the data for this line is too dirty to trust either way |
| L6 | Three falls and a bounce on EQQQ.L | Develop +12.6 (t 0.55, 72), validate +58.1 (t 5.86, 131) | Fail: 72 develop trades and t 0.55. **All six fail.** Free London prices start in 2009, so develop is seven years, and the Nasdaq line lost a tenth of its days to bad ticks. On what there is: no bounce in UK shares, and a weaker, unsteady one in the London lines of US indices, whose 16:30 close falls in the middle of the US morning. The idea belongs to US funds at the US close. No Trading 212 adapter is to be built for it |

## Twenty-sixth batch, declared 2 January 2027 before running: UK day trades from the London open

Mark asked whether nothing at all can be tested for the UK. One idea failed there (the bounce); these are different.
A London day trade, in at the 08:00 open and out at the 16:30 close, needs only daily opens and closes, which are
free. Buying only, as a Stocks ISA must. Rules in `batch26.py`. "Usual gap" is the average absolute gap of the prior
20 sessions. Develop before 2016 at 10 bp a round trip, validate 2016 to 28 December 2025 at 5 bp.
Warning on the data, stated first: a free file's "open" is the first recorded trade, possibly minutes after 08:00.

| # | Variant | Result | Decision |
|---|---|---|---|
| G1 | FTSE 100 fund (ISF.L) opens down by at least its usual gap: buy the open, sell the close | Develop -9.8 bps a day (t -1.55, 278 days), validate -0.8 (t -0.18, 460) | Fail |
| U2 | ISF.L opens up by at least its usual gap: buy the open, sell the close | Develop -13.5 (t -2.86, 392), validate -0.3 (t -0.10, 552) | Fail |
| G3 | FTSE 250 fund (MIDD.L) opens down by at least its usual gap: buy the open, sell the close | Develop +13.7 (t 2.15, 296), validate +6.5 (t 1.35, 456). 57% and 55% winners | Fail rule 12, and not a near miss once the price is checked (below) |
| U4 | MIDD.L opens up by at least its usual gap: buy the open, sell the close | Develop -29.9 (t -6.30, 414), validate -16.6 (t -4.75, 587). 39% winners | Fail as a buy. The size of this loss is the clue: see below |

**Why batch 26 cannot be trusted either way** (`uk_open_probe.py`, 60 days of five-minute London prices, 2 January 2027).
The FTSE 250 fund seemed to give back its opening gap in both directions (G3 and U4). But the day's first print sits a
median 20 bps from the price five minutes later for that fund (11 bps for the FTSE 100 fund), and the first five-minute bar
spans 44 bps. The "effect" in G3 is 7 to 14 bps. So it is the width of the opening spread showing up in the first print, not
money an order sent at 08:00 would have made, and the 5 bp cost assumed is far too low for the open. Measured from 08:05 on
the 60 days we have, the signs do not even agree with the long history (7 days each way, so that says little).
**Conclusion for UK markets:** daily files cannot test a UK day rule, and free five-minute London prices go back only 60
days. `record_uk.py` now saves them every session day (`data_uk/`), started by the waker. At about 250 sessions a UK day
rule can be developed honestly. Until then the UK desk is a data-gathering job, not a strategy.

## Twenty-seventh batch, declared 2 January 2027 before running: the UK morning on one-minute history

**A correction to what was said an hour earlier.** After batch 26 the log said UK day rules could not be tested for about
a year. That was wrong for indices and currencies: `uk_data_probe.py` found that a Swiss bank's public data feed publishes
one-minute prices for the UK 100 index, GBP/USD and EUR/GBP back many years, one small file a day (`duka.py`). It is still
true for London-listed shares and funds, which is what `record_uk.py` is for.

Mark sent four groups of UK ideas. Six are written here as fixed rules (`batch27.py`, checked by `tests/test_batch27.py`).
Develop 2016 to 2022, validate 2023 to 26 December 2025, 2026 not downloaded. These markets are traded as spread bets or
CFDs, both ways, with leverage; the prices are one firm's bid, so a spread is charged: 2 bp a round trip on the UK 100,
1.5 bp on GBP/USD, 2 bp on EUR/GBP. London time throughout.

| # | Variant | Result | Decision |
|---|---|---|---|
| F1 | UK 100 opening range (08:00 to 08:30), first 5-minute close beyond it by 10:30, stop on a close through the far side, out 16:25 | PENDING | PENDING |
| F2 | UK 100 mid-morning fade: at 10:00 a move from the open of at least its usual size, traded against until 13:00 | PENDING | PENDING |
| F3 | UK 100 against sterling: at 09:00 GBP/USD has moved its usual amount since 07:00 and the index less than half its usual; trade the index against sterling until 12:00 | PENDING | PENDING |
| X1 | GBP/USD London breakout of the 00:00 to 07:00 range, first 15-minute close beyond it by 09:00, stop past the middle, out 12:00 | PENDING | PENDING |
| X2 | GBP/USD sweep and fade: a 15-minute bar trades beyond that range and closes back inside, stop beyond its extreme, out 12:00 | PENDING | PENDING |
| X3 | EUR/GBP band fade: a 15-minute close 2 standard deviations from its 20-bar average between 09:00 and 15:00, out across the average or at 16:00 | PENDING | PENDING |

Not tested from the note, no attempt used: the volume condition on the opening range (this feed's volume is one firm's,
not the market's); the FTSE 250 data-day pullback and the FTSE 100 against 250 pair (no intraday history found for the
250 index); 07:00 company-news gap trades in single shares (no free intraday share history; 0.5% stamp duty on shares).

## Batch 28, 2 January 2027: a third idea on the long daily history (declared before running)

The desk has two ideas: trend inside the day and the bounce over days. Four others, fixed here, on SPY from 1993 and QQQ
from 1999 (`batch28.py`, checked by `tests/test_batch28.py`). Develop before 2016 at 5 bp a round trip, validate 2016 to
28 December 2025 at 1 bp, nothing from 29 December 2025 on is kept. Bar: develop t above 2.5 on at least 100 trades and a
positive validate. The breakout only ever holds the fund, so it is judged on what it makes ABOVE the fund's own rise over
the same sessions; otherwise it would pass simply because shares went up.

| # | Variant | Reason | Result | Decision |
|---|---|---|---|---|
| W1 | SPY: buy a close at a 50-day high, sell a close at a 25-day low | Large investors build positions slowly | Develop +118.9 bps a trade (t 1.43, 63 trades), validate +268.1 (t 2.34, 27). Held 50 sessions on average. Against the fund's own rise over the same sessions: -74.9 (t -1.14) and -76.8 | Fail. It made less than simply holding SPY, and 63 trades in 23 years is too few |
| W2 | The same on QQQ | | Develop +153.3 (t 0.95, 46), validate +332.8 (t 1.96, 26). Against the fund's own rise: -18.4 and -125.2. Worst trade -17.2% | Fail, for the same reason |
| G1 | SPY opens below yesterday's close by at least its usual gap (20-day average): buy the open, sell the close | Overnight selling is overdone and bought back by day | Develop -6.2 bps (t -1.50, 962), validate +2.8 (t 0.56, 411) | Fail. Nothing there after costs |
| G2 | The same on QQQ | | Develop +2.6 (t 0.35, 738), validate +5.7 (t 0.86, 408) | Fail |
| G3 | SPY opens above by at least its usual gap: buy the open, sell the close | Good news carries on through the day | Develop -1.8 (t -0.63, 1,363), validate +3.4 (t 1.03, 582) | Fail |
| G4 | The same on QQQ | | Develop -2.9 (t -0.55, 982), validate -0.7 (t -0.16, 589) | Fail |
| D1 | SPY: Monday closes below Friday; buy Monday's close, sell Tuesday's close | Weekend worry is sold on Monday and bought back | Develop +11.9 (t 1.81, 465), validate +22.9 (t 2.38, 182), worst -4.5%. Above the market's usual day: +7.8 (t 1.19) and +16.7 (t 1.74) | Fail, the nearest of the ten: positive in both periods but short of the bar. It buys after a fall, so it is the bounce again, not a third idea |
| D2 | The same on QQQ | | Develop +4.1 (t 0.38, 343), validate +27.4 (t 2.45, 169) | Fail |
| N3 | SPY: buy every close, sell the next open, on the long history | Batch 22 found the night positive since 2016 but short of the bar | Develop -0.9 bps a night (t -1.11, 5,774), validate +2.9 (t 1.99, 2,510) | Fail. Before 2016 the 5 bp cost took all of it; since 2016 it is real but small, as batch 22 found |
| N4 | The same on QQQ | | Develop +0.9 (t 0.60, 4,232), validate +4.1 (t 2.38, 2,510) | Fail, same |

Month effects are not declared: turn of the month and the pre-holiday days already failed on this history (batch 24).

**Batch 28 result, 2 January 2027: all ten fail.** No third idea on daily prices of SPY and QQQ. The breakout over weeks
did worse than holding the fund. The opening gap carries nothing through the day in either direction. Turnaround Tuesday
is positive in both periods and is the bounce under another name. The night is real since 2016 and too small to trade.
What this says: on these two funds at daily frequency, the only thing found in 33 years that beats holding is buying
weakness. A third idea has to come from somewhere else: another kind of market (the UK-morning tests in batch 27),
another kind of instrument (the options desk), or a relation between markets rather than one fund's own prices.

**Overlap of the five bounce rules that passed this morning with Spring and Pogo (not a test, no attempt; `overlap28.py`,
whole history to 26 December 2025).** Share of each rule's trades that begin while Spring (SPY) or Pogo (QQQ) is entering
or already holding; its daily results against theirs; and the trades that begin while they are flat.

| Rule | Trades | Begin while Spring or Pogo is in | Sessions shared | Daily link | Trades beginning while they are flat |
|---|---|---|---|---|---|
| VIX spike, SPY | 309 | 77% | 83% | 0.75 | 72 (2.2 a year), +44.0 bps, t 2.34 |
| Three falls, SPY | 428 | 77% | 84% | 0.59 | 98 (3.0 a year), +29.7 bps, t 2.98 |
| Three falls, QQQ | 344 | 82% | 88% | 0.61 | 62 (2.3 a year), +23.3 bps, t 0.79 |
| RSI bounce above the 200-day average, SPY | 370 | 100% | 100% | 0.63 | none |
| RSI bounce above the 200-day average, QQQ | 281 | 100% | 100% | 0.59 | none |

Reading: these are Spring's and Pogo's trades under other names. Running any of them as a separate elf would add two or
three trades a year and otherwise double the same bet. None becomes an elf. They stay as evidence that the bounce is
real, and the 200-day version stays a candidate version 1.1 for the bounce desk design (rule 18). The five were added to
the luck check (`luck_check.py`, kinds falls, trend and vix). The country funds are not in it yet: that rule trades 13
funds as one book and needs its own loader and placebo.

**Luck check on the five, 2 January 2027 at 335 attempts (2016 on, `results/luck.md`):** three falls QQQ 6 of 6; three
falls SPY, RSI bounce above the 200-day average SPY and VIX spike SPY 5 of 6 (luck unlikely); RSI bounce above the 200-day
average QQQ 4 of 6 (not ruled out). The nine rules read before are unchanged. Read with the overlap table above: this is
one idea confirmed several ways, not several ideas.

Attempts to date: 335. Lock-box opened eighteen times: QQQ noise band (passed), TSLA noise band (failed), QQQ late-day momentum (failed, read by the luck check), QQQ and SPY opening range with VWAP and volume (both passed), QQQ noise band with a VWAP exit (failed), Treasury calendar on TLT (failed), RSI(2) bounce on SPY and on QQQ (both passed), internal bar strength on QQQ (passed), DIA (passed narrowly) and SPY (failed), weak closes in 13 country funds (passed weakly), and on the long history the VIX spike on SPY, three falls on SPY and QQQ, and the RSI bounce above the 200-day average on SPY and QQQ (all five passed).
