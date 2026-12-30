# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top. During the testing phase
research runs every weekday evening after the US close, not weekly. There is no cap on new ideas in
the testing phase (rule 5); every one is still declared, logged and held to rule 12.

0. **Luck check on Nimble, Volt and Dusk** (rule 17). Not an attempt. Write a timestamp to
   `.github/luck-request` after the close; results land in `results/luck.md`.
1. **Stocks in play, settled on 1-minute bars.** The two-year test turns on whether stops were hit inside
   the entry bar. Re-run `.github/sip-request` after the close (it was cancelled on 30 December to protect
   the live session). No new attempt: it resolves attempt 122.
2. **Earnings-day momentum on individual shares.** Reason: earnings are the largest scheduled news a share
   gets, and prices are known to keep drifting in the direction of the surprise. Test whether a share that
   gaps on its earnings day keeps going to the close. Earnings dates come from SEC filings (8-K item 2.02,
   with the filing time showing whether the news came before the open or after the close), using the SEC's
   own data service or the `edgartools` library. If it works on shares, test it with options on real
   prices, since a move this large may cover option costs.
3. **Prior-day range breakout with a fixed stop and target (QQQ).** Seen by Mark in a social clip sold as
   "Blackout" on Nasdaq futures: a 30-minute bar closes beyond a pre-drawn level, entry at the close, stop
   just inside the level, target about 2.5 times the risk. The clip does not disclose how the level is set,
   so this is our own declared version, not a test of that product. Reason: same intraday momentum as the
   noise band, where the Nasdaq gave our one pass. Declare before running: level = prior day's high and low;
   30-minute closes from 10:00 to 15:00 New York; stop = midpoint of the breakout bar; target 2.5R; flat
   15:50; one trade a day; 1 bp cost. One variant only, plus the same rule with Nimble's noise band as the
   level for comparison. Rule 12 applies.
4. **Turnaround Tuesday, intraday (SPY, QQQ).** From a vendor blog Mark sent (tradertoolkit.org, unverified).
   Reason: a known calendar effect; weak Mondays driven by weekend news and forced selling tend to recover.
   Declare: Monday closes in the bottom 20% of its day's range; on Tuesday buy the first 15-minute close back
   above Monday's low (or the 09:45 close if already above); stop 0.5% below Tuesday's low so far; exit at
   Monday's midpoint or 15:50. Few trades a year, so expect a wide error bar.
5. **Dip-buy on stacked short RSI (SPY, QQQ), flat by the close.** Same source. Reason: liquidity providers
   are paid to absorb a fast flush. Our intraday fade tests failed badly on calm days, so this is the
   oversold-only version. Declare: on 5-minute bars RSI(2) below 10, RSI(3) below 20 and RSI(5) below 30
   together; buy next bar's open; exit on a close above the 5-bar average, a 1.5% stop, or 15:50.
6. **Flush below the 5-day low (SPY, QQQ, IWM).** Same source, rules not given there, so ours: first 5-minute
   bar that trades below the prior five days' low on at least three times its usual volume and closes in the
   top half of its range; buy next open; stop at the bar's low; exit 15:50.
7. **Opening range breakout exactly as published (SPY, QQQ).** Same source claims profit factor 2.28. Our 54
   breakout variants failed, so this is a check of the claim, one attempt per symbol: 09:30 to 09:45 range;
   first 15-minute close fully outside it on volume at least 1.5 times the opening bar; enter next open;
   stop at the range midpoint; target 2.4R or exit 15:55.
8. **VWAP two-deviation breakout (QQQ).** From a social post Mark sent (proplensapp, 50 strategies on Nasdaq
   futures, unverified): fading a move two deviations from VWAP was its worst loser, and our own fade tests
   lost heavily. Reason: same intraday momentum as the noise band, measured from VWAP instead of the open.
   Declare: on 5-minute bars after 10:00, go with a close beyond session VWAP plus or minus two standard
   deviations of price around VWAP; exit on a close back through VWAP or at 15:50; one position at a time;
   1 bp cost. Same family as Nimble, so a pass here is confirmation, not a second independent strategy.
9. **ATR channel breakout (QQQ).** Same source, a top-five result there. Declare: channel = prior close plus
   or minus one 14-day ATR; go with the first 30-minute close outside it; hold to 15:50; 1 bp cost.
10. **MACD with a 200-bar trend filter (QQQ).** Same source, third best there. Reason is weak (a trend filter
   on a trend signal), so one attempt only. Declare: 5-minute bars; long when MACD(12,26,9) crosses above
   its signal with price above the 200-bar EMA, short on the mirror; exit on the opposite cross or 15:50.
11. **Semiconductors (SMH) noise band.** Near miss on 30 December (develop t 2.07). Do not re-test the same
   rules on the same data. Revisit only with new data or as a trial if Mark asks.
12. **Longer-dated option selling.** Spreads sold for larger premiums and held for days. Not day trading and
   carries overnight risk, so it needs Mark's agreement before any paper bot is built.

## Engineering queue (not research attempts)

A. **Daily audit step** (`audit.py`, run in the close job after flatten; read-only on the paper account):
   1. Reconcile: every Alpaca paper order and fill today against `logs/paper_trades.csv`, and confirm the
      account is flat. Any mismatch raises the alert issue.
   2. Fill quality: for share bots, fill price against the 5-minute close the signal used, in basis points.
      Nimble's pass depends on a 1 bp round trip, so this is the number that matters most.
   3. Drift: re-run each share bot's rule on the day's final SIP bars and compare with what the bot did.
   Write `state/audit.md` and show the three figures on the workshop page.
B. **Scheduled-news days.** Tag Fed decision, CPI and jobs-report days and report Nimble's results on and off
   them. Diagnostic first; a filter would be a new declared idea, not a tweak to Nimble.
