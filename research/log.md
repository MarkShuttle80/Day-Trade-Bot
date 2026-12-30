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
| 30 Dec 2026 | Option selling, second batch declared before running: hold to 15:15 with no target or stop; strikes 0.25% from the market; both together (per bot) | 9 | Same replay | Pending | Pending |
| 30 Dec 2026 | Low-cost instrument case (1 bp round trip, as on index futures or commission-free ETF shares): noise band momentum and base breakout, three ETFs | 6 | Dec 2021 to Dec 2025 | Noise band on QQQ: +5.5 bps a day develop (t 2.69, 735 days), +3.5 bps validate (t 0.79, 250 days). SPY: develop t 2.32 but validate flat. IWM negative. Breakout: positive but no t above 1.2 | QQQ noise band passes the first two tests. Lock-box to be opened once; pass means a positive average after costs over 100 or more days |
| 30 Dec 2026 | LOCK-BOX opened once: noise band momentum on QQQ at 1 bp cost | 0 | 29 Dec 2025 to 29 Dec 2026, 252 unseen days | +4.3 bps a day after costs (t 1.29), +10.8% over the year, no leverage | PASSED. Trading on paper as noise-qqq. Independent audit of the test code still to do before any real money |
| 30 Dec 2026 | Third batch, declared before running, all at 1 bp cost: gap follow (3), late-day momentum (3), QQQ against IWM relative momentum (1), noise band unchanged on Dow, gold, long Treasuries and financials (4) | 11 | Dec 2021 to Dec 2025 | Late-day momentum on QQQ: +7.7 bps develop (t 2.43, 311 trades), +1.6 validate. Everything else between -4.4 and +2.0 bps develop with no t above 1.1. Noise band did not carry to the Dow, Treasuries or financials; gold slightly positive | No pass. QQQ late-day momentum is a near miss under rule 12 (needs t above 2.5). The noise band edge looks specific to the Nasdaq |

Attempts to date: 121. Lock-box opened once (QQQ noise band, passed).
