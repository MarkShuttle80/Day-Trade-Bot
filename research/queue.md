# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top. During the testing phase
research runs every weekday evening after the US close, not weekly. There is no cap on new ideas in
the testing phase (rule 5); every one is still declared, logged and held to rule 12.

1. **Month-end rebalancing, S&P 500 against long Treasuries.** Reason: pension and target-date funds with fixed
   weights must sell whichever of shares and bonds has done better, whatever the price. Published estimate: 17 bps
   on shares the next day when they are overweight. Declare: on the last four sessions of each month, compare SPY
   with TLT for the month to the prior close; if they differ by more than 2 points, short the stronger and buy the
   weaker, half the pot each, 09:35 to 15:50, 1 bp cost on each leg. One variant. About 190 days at most.
2. **Noise band on a basket of heavily traded shares.** Reason: same as Nimble and Volt (option hedging and
   retail chasing), spread across names so that one share cannot decide the answer. Declare: AMD, NFLX, INTC, BA,
   DIS, BAC, F, BABA, MU and COIN, equal weight, rules unchanged, 2 bp cost, judged on the basket's daily average.
   One variant. Known bias: the names are chosen today. None has had this rule tested here before.
3. **Closing-pressure reversal (SPY, QQQ, IWM).** Reason: the last half hour is pushed by hedging that has to be
   done that day, and published work finds that push reverses over the next days. Declare: if the last half
   hour moved 0.3% or more in the same direction as the day, take the other side next day from 09:35 to 15:50,
   1 bp cost. One variant a symbol.
4. **Overnight favourites fade by day (S&P 500 shares).** Reason: retail orders set the open and institutions trade
   through the day, so shares bid up overnight tend to fall intraday. Published: the top against the bottom tenth
   by last month's overnight return differ by 3.2% a month intraday, or about 15 bps a day, before costs. Two legs
   at 6 bps leave about 3 bps, so check the cost first and drop it if the margin is not there.
5. **Build the paper bot for the opening range with VWAP and volume (SPY and QQQ).** Passed develop, validate
   and the lock-box on both funds on 31 December 2026 (rules in `batch9.orb_vwap`). Needs: a share bot that
   places the entry after the 15-minute close, a stop at the range midpoint and two targets (half at 1.5R,
   half at 2.5R) as broker-side orders so fills match the test; hand-over between the trade and close jobs;
   a replay test against `batch9.orb_vwap` like `tests/test_noise.py`; registry entries with status paper.
   Target: Monday 4 January 2027. This replaces the earlier plan to trial the published SPY version.
5a. **EMA and VWAP cross on 3-minute bars (QQQ, SPY).** From a reel Mark sent: one creator calling it the best
   influencer rule he has tested. Rules not shown beyond the name. Ours: on 3-minute bars built from 1-minute
   data, go long when the 9 EMA closes above session VWAP and short when it closes below, after 09:45; leave
   on the opposite cross or at 15:50; 1 bp cost. One variant per fund. Needs 1-minute bars, so it runs as its
   own job. Our MACD and VWAP breakout tests on 5-minute bars both failed, so expect a fail.
6. **Turn of the month (SPY, QQQ, IWM), open to close.** Reason: pension contributions and month-end
   rebalancing arrive on fixed dates. Declare: long from the open to the close on the last trading day of the
   month and the first three of the next; compare with all other days; 1 bp cost. One variant per symbol.
7. **Fed decision days (SPY).** Reason: published work finds shares drift up ahead of the 14:00 announcement
   as hedges are unwound. Declare: long SPY from 09:35 to 13:55 on scheduled Fed decision days; 1 bp cost.
   Eight days a year, so the error bar is wide.
8. **Noise band with a trailing exit (QQQ).** Mark's steer on 31 December: accept more losing trades for
   larger winners. Declare as a NEW idea, not a change to Nimble: same entry; exit only at the close or when
   price crosses back through VWAP (no exit at the band). One variant.
9. **Intraday pairs (relative value), flat by the close.** From a social post Mark sent on quant projects.
   Reason: when two closely linked funds drift apart within a day, arbitrage and index flows pull them back;
   the bet is on the gap, not the market, so it is a different source from Nimble. Our single-share fades all
   failed, and a pair pays costs on two legs, so expect a fail. Declare: SPY against QQQ and XLF against SPY;
   on 5-minute bars after 10:00, when the day's return gap is more than two of its 14-day standard deviations
   for that time, buy the laggard and short the leader in equal value; exit when the gap halves or at 15:50;
   1 bp a leg. Two variants. The multi-day version in the post holds overnight and needs Mark's agreement.
10. **Longer-dated option selling.** Spreads sold for larger premiums and held for days. Not day trading and
   carries overnight risk, so it needs Mark's agreement before any paper bot is built.

Not queued: the SPY opening range breakout with the volume test. It was positive in both periods on 31 December but
missed the bar, and changing its settings now would be tuning a failed strategy.

## Engineering queue (not research attempts)

A. **Daily audit step** (`audit.py`). Part 1 is live from 31 December: the close job lists every order at the
   broker, reconciles fills against `logs/paper_trades.csv`, checks the account is flat and alerts on a
   mismatch (`state/audit.md`). On its first run it found two share trades the log had lost. Still to build:
   2. Fill quality: for share bots, fill price against the 5-minute close the signal used, in basis points.
      Nimble's pass depends on a 1 bp round trip, so this is the number that matters most.
   3. Drift: re-run each share bot's rule on the day's final SIP bars and compare with what the bot did.
   Then show the three figures on the workshop page.
B. **Scheduled-news days.** Tag Fed decision, CPI and jobs-report days and report Nimble's results on and off
   them. Diagnostic first; a filter would be a new declared idea, not a tweak to Nimble.
C. **Trade tags for the critic (Quill).** Tag every paper trade with the conditions it was taken in: time of
   entry, size of the opening gap, the day's volatility against its 14-day average, scheduled-news day or not,
   and how far price ran for and against it before exit. Store in `logs/trade_tags.csv`. Diagnostic only.
   A pattern in the tags is a reason to declare a NEW idea and test it on data the bot has not traded; it is
   never a reason to filter a running bot's trades (rule 7).
D. **Version labels.** Give each bot a version in the registry (all start at 1.0). Any rule change is a new
   version with its own record from zero, so results before and after a change are never blended.
E. **Luck check upgrades.** (1) Deflated Sharpe ratio: the published form of the selection test, which also
   adjusts for lopsided and fat-tailed returns. (2) Walk-forward folds: score a pass over four or five
   successive unseen blocks instead of one validate block, with a gap between blocks. (3) Count effective
   trials: many of our attempts are close cousins, so the true number of independent tries is below the raw
   count and the selection bar may be set too high. Diagnostic only, same guard rails as rule 17.
