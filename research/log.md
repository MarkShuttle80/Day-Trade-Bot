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
| 30 Dec 2026 | Option selling, three forward tests: SPY put spread, QQQ iron condor, IWM breakout-side spread | 3 | Forward on paper, 60 sessions each | Built and replay-tested. Held until the first bot has three sessions with a real fill | In progress |
| 30 Dec 2026 | Breakout with SPY market filter (QQQ and IWM, 15 and 30 minute ranges) | 4 | Dec 2021 to Dec 2025 | Develop -0.5 to -1.9 bps, validate -4.7 to +1.6 bps; no t above 0.5 | No edge. The desk's 60-session improvement did not hold on four years |

Attempts to date: 95. Lock-box (29 Dec 2025 onwards): unopened.
