# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top. During the testing phase
research runs every weekday evening after the US close, not weekly. There is no cap on new ideas in
the testing phase (rule 5); every one is still declared, logged and held to rule 12.

**For tonight's 21:37 run, 1 January 2027 (written 11:55 UK). Already tested today, do not repeat:** P1, P2, P3 and P5 (batch 12),
Treasury auctions, month-end bonds, oil report, EMA and VWAP cross (batch 13), earnings spillover and bitcoin desk
(batch 14). All failed; results are in log.md. P4 (news) and batch 15 (buybacks, same time tomorrow) were declared and
running: if log.md still says PENDING, read their files in `results/` and log them before starting anything new. Then start
at item 11. Run data jobs one at a time.

**Mark's priority, 1 January 2027: five ideas from outside all earlier thinking. Run these first, in this order.**
None uses price momentum on an index fund, which is where every pass so far has come from. Each is declared here;
copy the variants into the log before running. Rule 12 and the single lock-box opening apply as always.

P1. **Gold by day (GLD, and GDX as a second reading).** Reason: physical buyers in Asia bid gold up while New York
    sleeps, and New York futures hours give it back. A peer-reviewed study finds overnight returns significantly
    positive and day returns significantly negative in gold futures, the London fix, gold miners and gold funds
    (Blose, Gondhalekar and Kort, Journal of Economics and Finance 2018). Declare: (1) short GLD 09:35 to 15:55
    every day; (2) the same on GDX; (3) short GLD only on days it opened above the prior close. Cost 1 bp GLD,
    2 bp GDX. Few settings and a daily trade, so declare on 2016 onwards. Gold rose strongly in 2024 to 2026, so
    expect the recent years to be the hard test. GLD is already downloaded.
P2. **Sector leaders and laggards (the 11 sector funds: XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC).** Reason: news
    reaches some industries before others and funds rebalance across them during the day, so the morning's ranking
    persists. Market-neutral: it does not care which way the index goes. Published work finds the first half-hour
    return predicts the last half-hour in the cross-section as well as for the index (Gao, Han, Li and Zhou, JFE
    2018; a Southampton thesis extends it across shares). Declare: at 10:00 rank by return since the prior close;
    (1) long the top two, short the bottom two, equal weight, to 15:55; (2) the same held only 15:30 to 15:55.
    Cost 1.5 bp a fund. XLC starts June 2018 and XLRE October 2015: use the funds that exist on each day.
P3. **Friday pinning (the ten busy shares already downloaded).** Reason: on option expiry days market makers who are
    long options hedge by selling rises and buying dips around the nearest strike, pulling the share towards it
    (Ni, Pearson and Poteshman, JFE 2005). Evidence on weekly expiries is mixed: one study finds clustering only
    where option volume is high, which is why this uses the busiest names only. Declare, Fridays only: at 14:30,
    if the share is between 0.3% and 1.0% from the nearest strike (USD 5 steps above USD 100, USD 2.50 from 25 to
    100), trade towards the strike; exit at the strike or 15:55; stop at 1.5% from the strike. (1) all Fridays;
    (2) third Fridays only. Other weekdays run as a placebo, reported and not counted. Cost 2 bp.
P4. **News or no news (S&P 500 shares; needs Alpaca's news history, 2015 onwards, same keys).** Reason: a move on real
    information continues because investors take time to absorb it; a move on no news is someone needing to
    trade, and it is given back. Two studies find exactly this split: reversals after big moves with no news
    and continuation after identified news (Boudoukh, Feldman, Kogan and Richardson, NBER 18725; Jiang, Li and
    Wang, "News Momentum"). Declare: at 10:00 take shares that have moved 2% or more since the prior close,
    earnings days excluded (tested in the eighth batch). (1) No headline since the prior close: fade to 15:55.
    (2) One or more headlines: follow to 15:55. (3) Both together. Cost 6 bp. Build `news.py` and a `news-request`
    workflow that saves headline times by symbol to `results/`; no article text is needed. Check on a sample
    first that headlines are stamped when published, not when edited, or the test looks ahead.
P5. **Bitcoin's weekend and Monday's open (QQQ, IWM; COIN and MSTR as a second reading).** Reason: bitcoin trades all
    weekend and shares do not, so weekend selling shows where risk appetite is before shares can react. A 2025
    study finds the effect one-sided: a negative crypto weekend predicts lower shares on Monday, a positive one
    predicts nothing, and it strengthened after May 2022 (Mourey, Shahrour and Soiman, Finance Research Letters
    2025). Declare: bitcoin's return from Friday 16:00 to Monday 09:25 New York, from Alpaca's crypto bars.
    (1) Below minus 3%: short QQQ 09:35 to 15:55. (2) The same on IWM. (3) The same on COIN and MSTR at 6 bp.
    About 50 Mondays a year and a threshold, so few trades: report the count first and say plainly if it is too
    small to judge. One opposing source found shorting technology on this signal lost money on Monday mornings.
    Not a rule for weekends: shares only, so the elves still rest on Saturday and Sunday.

In reserve, same family: each share's return in a given half hour tends to repeat in the same half hour on later
days (Heston, Korajczyk and Sadka, 2010). Very high turnover, so cost will probably decide it. Test after P1 to P5.

6. **Opening range bot, version 1.1.** Version 1.0 (Bell on SPY, Dash on QQQ) started on 31 December 2026.
   Still to do, as a new version with its own record: stop and targets as broker-side orders so fills sit at
   the level; compare the live-feed volume test with full-market volume on the same days (the drift check);
   whole-share halves are uneven on a small pot.
7. **Longer-dated option selling.** Spreads sold for larger premiums and held for days. Not day trading and
   carries overnight risk, so it needs Mark's agreement before any paper bot is built.
8. **New for 2027: Nimble's rule on single shares, expiry days only.** Reason: since early 2026 more large shares have
   options expiring on Mondays and Wednesdays, so sellers must hedge the same day and push the price the way it is
   already going. Declare: noise band unchanged on NVDA, AAPL, AMZN, META, MSFT and AMD, equal weight, days with an
   expiry against days without, 2 bp cost. One variant. All the relevant data sits in the lock-box year, so do not
   back-test it: measure forward from January 2027. Check the expiry list with the exchange first.
9. **New for 2027: does the new overnight session change the open?** Reason: news that used to land at 04:00 or 09:30
   can now be priced overnight, so gaps may be smaller and early moves may fade or run differently. Measure first,
   no attempt: gap size, first half-hour range and Bell, Dash and Nimble's results before and after 6 December
   2026, forward from January 2027. Declare a rule only if a clear change shows after 40 sessions.
10. **Dusk 2.0 candidate: option hedging into the close (SPY, QQQ).** Reason: when dealers have sold more options than they
   hold, they must buy as prices rise and sell as they fall, which pushes the last half hour. Published work finds
   this force lasting while the leveraged-fund one shrinks. The old rule could not tell which side dealers were on.
   **Recording since 1 January 2027, no attempt used:** Alpaca gives open contracts by strike, one trading day behind, and
   `record_oi.py` saves SPY and QQQ for the next seven days' expiries each weekday into `results/oi/`. Limits: the count does
   not say which side dealers are on, and same-day contracts opened that day are missing. Declare a rule only after
   60 sessions of data (about the end of March 2027).

Not queued: the SPY opening range breakout with the volume test. It was positive in both periods on 31 December but
missed the bar, and changing its settings now would be tuning a failed strategy.

Tested and removed on 31 December 2026 (results in log.md): month-end rebalancing, noise band basket, closing-pressure
reversal, turn of the month, noise band with a VWAP exit, intraday pairs, large candle, first-hour break, long-only
volatility breakout, 0.5R opening range, pre-market range break and fade, overnight lean, a second options entry, a
second options breakout. Rejected untested: Fed decision days (32 days in our data; rule 6 needs 100 trades).

11. **Sell options only when they are dear (Penny on SPY, Feather on QQQ).** From a concepts sheet Mark sent on
    1 January 2027 (gamma against theta). Reason: an option seller is paid only when the move the option prices
    in is larger than the move that happens. Our same-day spreads lose on average, and they sell every day
    regardless. Declare before running: sell only on days when the morning's implied move (from the at-the-money
    straddle at 10:00 New York) is above the average realised daily move of the last 20 days by (1) any amount,
    (2) 20%. Baseline is every day. Use the option replay data since February 2024. This is a new version under
    rule 18, not a change to the running elves.

12. **The day gives back the night (SPY, QQQ): rejected untested on 1 January 2027, no attempt used.** Read the paper for
    its smoothing rule as this item asked (Lou, Polk and Skouras, FMG discussion paper 961). The signal is a monthly
    average of overnight returns with a half-life of about seven years and a four-year burn-in, forecasting the next
    quarter. Our ten years would give six usable years in which the signal hardly moves, so a day rule built on it would
    sit long or short for years: one or two separate readings, against the 100 trades rule 6 needs. It is a slow
    market-timing signal, not a day trade.
13. **Treasury dates, watched forward with no orders (TLT).** The auction and month-end rules both made money in both periods
    and both missed the bar on 1 January 2027. Re-tuning them is not allowed, but new days are fair evidence. Build: after
    each month, work out what the two unchanged rules would have made from 4 January 2027 at 1.5 bp a trade, and add
    it to a table. No attempt and no paper orders. About 70 days a year, so a first useful reading is a year away.
    An auction or month-end day is rare, so a trial elf would break rule 11 (trade on 30% of sessions by session 20).
    Update, 1 January 2027: the joined rule's lock-box year (2026) lost 10.6 bps a day, both parts negative. The forward
    table may still be kept, but it starts from a failed unseen year, not from two near misses.

Tested and removed on 1 January 2027 (thirteenth batch): Treasury auction days, month-end bond buying, oil report fade, EMA and
VWAP cross. Rejected untested: overnight favourites fade by day (costs of 12 bps against a likely 6 bps).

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

- **F. Done, 1 January 2027.** Old session timers removed; the waker is a relay started by push (`.github/waker-request`).
  Original note: **F. Remove the two old session timers** (`cron` lines at 13:25 and 14:25 UTC in `paper-bot.yml`). Agreed by
  Mark on 31 December 2026, on condition that the waker rehearsal on 1 January starts a session on time. They
  arrived seven hours late on 30 and 31 December; the gate stopped them trading but each ran a close-out and
  raised a duplicate alert. Leave the waker, `workflow_dispatch` and the `session-request` trigger in place.
- **G. IWM trial elf** (tenth batch near misses). Waiting for Mark's choice of variant and trial slot. Variant 2
  needs the leader's bars in `range_bot.py`; mirror `batch10.confirmed` and extend `tests/test_range.py`.

- **H. Early-close days** (found 31 December 2026). A few early-close days with after-hours prints reach 78 bars and pass
  as full days in `engine.load_bars`; the live elves skip such days. Fix from the exchange calendar, re-run
  everything, and log each figure before and after. Small: about three QQQ days in four years.
- **I. Fill-quality yardstick.** On 31 December the 15:50 closes show fills 4 to 10 bps better than expected, which is not
  believable. The "expected" price is the last trade on one exchange and can be stale. Judge fills against the
  full-market bar the next day (part of the drift check in item A) before trusting the average.
- **J. Run data jobs one at a time.** Two at once share the data allowance: the download took 25 minutes, not 7.

- **K. Fast-track scorecard (rule 19).** Build `fast_track.py`: for each paper elf report sessions, whether every
  trade matches its back-test rule on the day (replay), round-trip fill cost over its fills, clean audits in a
  row and drawdown, and write `results/fast_track.md` after each close. Show it on the "Road to real money" card.
  Nimble is the only eligible elf today.

- **L. Built, 1 January 2027.** `elf_watch.py` now ends with the desk as one book (Nimble, Bell, Dash, a third each) and a
  table of how closely every pair of elves moves together. Original note: **L. Which elves are the same trade?** Add to `elf_watch.py` a table of how closely each pair of share elves' daily
  results move together (correlation over the back-test days), and the combined result of the team as one
  portfolio. Three elves were short QQQ together on 31 December. A pilot should not count three copies of one
  trade as three strategies. Diagnostic only.
- **M. Built, 1 January 2027** in `elf_watch.py` (`sizing`), with attempt S1. Original note: **M. Sizing study before any pilot.** Report for each passed elf the growth-optimal fraction (Kelly) from its
  back-test mean and spread, then a quarter of it, against the size it trades now, and its worst 1% of days
  (expected shortfall). For Mark's information only: no risk limit changes without his decision.
- **E (addition). The overfitting yardstick.** Report in `results/luck.md` the Sharpe ratio the best of N no-skill
  ideas would show by luck, about the square root of (2 ln N / years), beside each elf's own figure. At 233
  attempts that is about 1.0 over 11 years and about 1.65 over 4.

- **Closed, 1 January 2027: Treasury auction days and month-end bond buying on TLT.** Joined as one rule at Mark's
  request, they cleared develop (t 3.18) and then lost 10.6 bps a day in the unseen year (t -2.23), both parts
  negative. No trial elf is to be built for either. Do not re-test with changed dates, hours or instruments
  unless there is a new reason that does not come from these results.

- **Blocked on data, 1 January 2027: anything that needs old headlines** (news or no news, analyst upgrades and
  downgrades before the open). Our feed keeps headlines from 29 April 2026 only, all inside the lock-box year.
  Two ways on: (a) record each morning's headlines from now, as the open-interest recorder does, and test forward;
  (b) use SEC filing times, which go back years and are free, for the events they cover (results, deals, director
  dealings). The three P4 attempts stay counted.

- **Limit-order trial, from 4 January 2027 (Mark, 1 January).** Chime (`range-spy-limit`) and Dart (`range-qqq-limit`) make
  Bell's and Dash's trades with limit orders: entry at the last price for 20 seconds, target exits at the target for
  10 seconds, the rest at market. Read at 40 fills each: compare `slip_bps` in `logs/fills.csv` and the audit's fill
  figures with Bell's and Dash's on the same days. Paper limit fills are simulated and can flatter. If cheaper by
  1 bp or more a round trip, propose version 1.1 under rule 18 and re-cost the cost-bound near misses.

- **Internal bar strength passed on QQQ (clearly) and DIA (narrowly), failed on SPY, 1 January 2027.** Next: luck check
  on both (add kind "ibs" to `luck_check.py`); how its daily results move with Spring and Pogo; then, only for QQQ and
  only if the luck check does not say "looks like luck", a third swing elf using `swing_bot.py` with the IBS signal
  (needs today's high and low at 15:55, so a different data call). Do not build a DIA elf on a combined t of 3.04.
  The same-day option spread designs are closed (nine versions failed); the options desk's next test is the pinning
  rule on volume by strike.
- **Bounce elves BUILT on 1 January 2027 (evening), ahead of the Saturday reminder.** `swing_bot.py`, Spring (`bounce-spy`)
  and Pogo (`bounce-qqq`), Swing desk, rule 20 exemption in `paper_bot.flatten` and `audit.py`, `tests/test_swing.py`,
  step in the close job. Luck check and book reading done. STILL TO DO: (a) show a position held overnight on the
  workshop page (the close job deletes `state/open_*.json`, so the card shows nothing between sessions); (b) a second,
  independent read of `close_all_except` and the audit change, since they are safety steps; (c) on Monday 4 January
  check the first 15:55 decision in the session log and that the audit is clean; (d) a catastrophe stop as a
  version 1.1 idea, tested as one, with Mark.
- **NEXT, 1 January 2027: the RSI(2) bounce passed rule 12 on SPY and QQQ.** (1) Run the luck check on both (rule 17).
  (2) Measure how its daily results move with Nimble, Bell and Dash and add it to the one-book table. (3) Build the
  paper elf (`swing_bot.py`): one order at the close, positions carried between sessions, its own state file. It
  cannot start until Mark decides in writing that the session's close-out step may leave this elf's shares open
  overnight; research does not edit that step. (4) Decide with Mark whether a catastrophe stop belongs in a version
  1.1 (a new idea, tested as one). Do not change 15, the 2-day RSI or the exit: they are the published settings.
- **Options history without paying (Mark, 1 January 2027).** Free sources give one row a day for the whole chain, not
  strikes. Workaround with data we hold: Alpaca option bars since February 2024 carry volume by strike every five
  minutes. For same-day options the positions that matter are opened that day, so morning volume by strike is a fair
  stand-in for positioning. Declare one pinning rule on it (largest same-day volume strike at 12:00 within 1% of
  price; trade towards it to 15:30) on SPY and QQQ. It still cannot say which side dealers are on.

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
