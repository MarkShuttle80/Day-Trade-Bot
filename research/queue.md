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
5. **Opening range bot, version 1.1.** Version 1.0 (Bell on SPY, Dash on QQQ) started on 31 December 2026.
   Still to do, as a new version with its own record: stop and targets as broker-side orders so fills sit at
   the level; compare the live-feed volume test with full-market volume on the same days (the drift check);
   whole-share halves are uneven on a small pot.
4a. **Options desk: a second entry each day (Penny on SPY, Feather on QQQ).** Agreed by Mark on 31 December 2026,
    to run first tonight. Today's rule is one sale at 15:00 UK (10:00 New York). Test a second sale at 17:00 UK
    (12:00 New York), same strikes rule, same exits, on option bars since February 2024, after USD 0.65 a contract.
    Reason: same-day premium decays fastest late in the day, so a midday sale may earn a different share of the
    credit for the same width; and two trades a day doubles what each session teaches us. Declare the variants in
    the log before running: (1) 15:00 only, the baseline; (2) 17:00 only; (3) both. Report each plainly. Do not
    change the live elves until a variant passes; a near miss may run as a labelled trial (rule 14).
4b. **Options desk: a second breakout (Rusty on IWM, Zip on SPY, QQQ and IWM).** Agreed by Mark on 31 December 2026.
    Today both act on the first opening-range breakout only and stand down if they miss it. Test re-arming once:
    after the first break fails or is missed, take the next close beyond the opening range before 17:00 UK.
    Reason: a late start (31 December) or a failed first break leaves the desk idle all day. Declare the variants
    first. Same standards as every other idea.

4c. **Pre-market range break (SPY, QQQ, IWM).** From a reel Mark sent on 31 December 2026 (five strategies on gold,
    USDJPY and the US 500; the two yen ones trade the break of a quiet overnight range). We have no currency or
    24-hour gold data, so this is the nearest thing we can test: the range from 04:00 to 09:30 New York on
    full-market bars with extended hours. Reason: the overnight range marks where thin-hours traders are
    positioned; a break in regular hours with volume forces them out. Declare before running: (1) follow the
    first 5-minute close beyond the range, stop at the other side, flat at 15:50; (2) the same with the stop at
    the range midpoint; (3) the fade, which is the reel's fourth idea (a sweep beyond the range that closes back
    inside, entered 10:00 to 14:00, target the midpoint). Note the reel's own author dropped the fade, and our
    prior-day sweep fade failed in the ninth batch, so (3) is the least likely.
4d. **Unusually large candle, follow it (SPY, QQQ, IWM, GLD).** Same reel, first idea (gold, hourly). An hourly
    candle more than 2.5 times the 200-bar average range that closes in its top or bottom quarter; follow it.
    The reel holds for days with a 0.5% stop and 3.5% target. We are day traders, so declare: (1) follow to
    15:50 with a 0.5% stop; (2) the same on 30-minute candles. Reason: a move that large is usually news, and
    prices tend to under-react to news at first. GLD is the gold stand-in.
    Not taken forward: the 175-bar hourly channel break on gold. It holds for days, and the reel's own figures
    show a 10.5% drawdown for 33.9% over ten years.

4f. **Four ideas from a reel of seven Nasdaq futures strategies ("Vader", sent by Mark 31 December 2026).** The
    reel shows results only, not rules, and it is a product for sale: seven kept out of 22 tried, so the figures
    are picked winners. We test the ideas on QQQ and SPY with our own rules. Declare each before running.
    (a) First-hour range break ("initial balance"): range 09:30 to 10:30, follow the first 5-minute close
        beyond it, stop at the other side, out after 180 minutes or 15:50. Reason: the first hour sets the
        day's reference range for larger traders; a later break shows one side has given up. Not tested here
        before (our ranges were 15 and 30 minutes).
    (b) Long-only volatility breakout with a VWAP exit: a 5-minute close above the prior day's high-low range
        added to today's open times 0.5, exit on a close back under VWAP or at 15:50. Reason: share indices
        drift up, and shorts are where our noise-band tests made least.
    (c) High win-rate opening range: Bell's entry, target 0.5R, stop at the far side of the range. Reason to
        doubt it: a small target with a wide stop wins often and loses big, and the reel's own drawdown for
        this one is its worst. Test it to know, not because it is likely.
    (d) Overnight lean at the open: if 04:00 to 09:30 moved more than 0.3% one way, follow it from 09:35 to
        11:00. Runs with item 4c, which uses the same pre-market bars. Our gap-follow test (third batch) failed,
        so this is the least likely.
    Already covered, no new test: the plain New York opening range (Bell and Dash, and 56 earlier attempts) and
    the two-way volatility breakout (seventh batch, failed). The seventeen-setup version needs Asian and London
    session data that we do not have.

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

A. **Daily audit step** (`audit.py`, runs in the close job, writes `state/audit.md`). Live: (1) every order at
   the broker reconciled against the log, and the account checked flat; (2) fill quality from
   `logs/fills.csv`, the price each share elf expected against the price it paid, as a round-trip cost in
   basis points (from 31 December). Still to build: (3) drift, re-running each share elf's rule on the day's
   final full-market bars and comparing with what it did. Then show the figures on the workshop page.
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

- **F. Remove the two old session timers** (`cron` lines at 13:25 and 14:25 UTC in `paper-bot.yml`). Agreed by
  Mark on 31 December 2026, on condition that the waker rehearsal on 1 January starts a session on time. They
  arrived seven hours late on 30 and 31 December; the gate stopped them trading but each ran a close-out and
  raised a duplicate alert. Leave the waker, `workflow_dispatch` and the `session-request` trigger in place.
- **G. IWM trial elf** (tenth batch near misses). Waiting for Mark's choice of variant and trial slot. Variant 2
  needs the leader's bars in `range_bot.py`; mirror `batch10.confirmed` and extend `tests/test_range.py`.

## Parked by Mark (do not run until he asks)

- **ISA fit: long-only versions of the passes.** Mark wants a pilot to run inside his Stocks and Shares ISA if
    it can (31 December 2026). An ISA cannot short, borrow or hold options, so re-run the three passes long
    only: Nimble (QQQ noise band), Bell (SPY opening range), Dash (QQQ opening range). These are not new ideas
    and not tuning: report the long side of the existing develop, validate and lock-box results, already
    recorded trade by trade. Then report each at three round-trip costs: 1 bp (as tested), 6 bp (a broker
    charging 0.03% currency conversion each way) and 30 bp (0.15% each way). Also list which ISA-eligible
    instruments could carry it: US single shares, or London-listed funds that only overlap the US session
    from 14:30 to 16:30 UK. Report plainly whether any version survives ISA costs.
  Parked on 31 December 2026: ignore the ISA route for now and perfect the day-trade strategy first.
