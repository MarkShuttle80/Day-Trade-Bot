# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top. During the testing phase
research runs every weekday evening after the US close, not weekly. There is no cap on new ideas in
the testing phase (rule 5); every one is still declared, logged and held to rule 12.

**State at 22:15 UK, 1 January 2027.** Batches 12 to 23 are all run and logged; nothing is pending. Tested tonight and removed: pinning on
same-day volume (fails on SPY and QQQ), bar strength on IWM (near miss), weak closes in country funds (passes weakly). Removed
earlier today: gold by day, sector ranking, Friday pinning, news or no news, bitcoin's weekend, same time tomorrow, dear options.
Next run: start at item 14. Run data jobs one at a time.

14. **Country funds: the three checks before any elf (C2).** Not a new attempt. (a) Luck check, with the 13-fund book as one rule.
    (b) Decide at 15:55 in place of the close, on 5-minute bars. (c) Measure each fund's quoted spread at 15:55 over recent days: 4 bp
    is an assumption. If (b) or (c) takes it below t 2.5 in develop, say so and close it.
15. **The day after a sharp fall in breadth, SPY.** Reason: when nearly every share falls together, selling is being forced by
    index redemptions and risk limits, not by news about companies, and whoever buys is paid as it clears. Declare: percentage of the
    11 sector funds closing lower; buy the SPY close when all 11 fall and SPY loses at least 1%; out at the first higher close
    or the fifth session. One variant. Expect overlap with Spring: report it, and reject if more than 60% of entries are shared.
16. **Bonds after a sharp fall, TLT and IEF, RSI(2) as published.** Reason: dealers carry bond inventory after heavy selling and are paid
    to hold it, as in shares, but for a different set of sellers. A swing rule outside shares would be a separate risk, which
    the desk lacks. Unchanged settings (15, out above yesterday's high), 1.5 bp. Two variants. Not a return to Treasury dates.
17. **Single large shares after a weak close, no news.** Reason: the same liquidity payment, in names where the seller is a fund
    meeting redemptions. Ten busy shares as one book, below 0.10, out above 0.5, earnings days and the day after excluded, 3 bp. One
    variant. Single shares can gap a long way, so the worst trade is reported first.
18. **New for 2027, watch only: shares as tokens.** Nasdaq has said it wants to issue tokenised shares with round-the-clock trading by
    2027; no approval was found, and the report is second-hand. If it starts, closing and weekend prices may form elsewhere, which is the
    hour the swing elves trade. Check monthly. No rule yet.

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

- **Bounce elves BUILT on 1 January 2027 (evening), ahead of the Saturday reminder.** `swing_bot.py`, Spring (`bounce-spy`)
  and Pogo (`bounce-qqq`), Swing desk, rule 20 exemption in `paper_bot.flatten` and `audit.py`, `tests/test_swing.py`,
  step in the close job. Luck check and book reading done. DONE, 1 January (evening): a position held overnight shows on the workshop page; second independent read (item N). STILL TO DO: (c) on Monday 4 January
  check the first 15:55 decision in the session log and that the audit is clean; (d) a catastrophe stop as a
  version 1.1 idea, tested as one, with Mark.
- **P. DONE, 2 January 2027: the first job could run out of time.** Agreed by Mark. The waker now starts the session at about 09:25 New
  York, not 09:15, so the 355-minute limit falls at about 15:20, after the 15:10 hand-over and the 15:15 option exit. Check on 4 January.
- **N. Overnight close-out: two changes that need Mark** (independent read, 1 January 2027). Research does not edit this step.
  (1) DONE, 2 January 2027 (the session that built the function, under Mark's standing "go with all recommendations"): `close_all_except`
  now tries every position, carries on past a refusal and fails at the end; tested in `tests/test_swing.py` (5a). Was: it stopped at the first position the broker refused. The audit already raises the alert, so this is about the positions, not about finding out.
  (2) DONE, 2 January 2027, Mark's decision ("go with your recommendation"): with no decision from the master on file for the day a swing
  elf holds, may still make the sale its own rule calls for, never buys, and fails the step so the alert goes out. Sent home by the master
  or the STOP file still means sell. Tested in `tests/test_swing.py`. Was: it sold at 15:55, a sale the tested rule never makes.
- **O. Overnight order code, smaller items.** A day elf that crashes while short nets against a swing holding: close stranded day positions
  by their own records before 15:55. A limit order can reserve the shares another elf needs (Bell with Chime, Dash with Dart) when
  a swing holding is long: wait and try again. **Before Coil starts:** save
  the swing order's id before waiting on it, so the next run can settle an unknown one (two elves share QQQ, so one could sell the other's).
  Save the state straight after the 15:55 step. `close_spread` can send a second package after an unknown one: cancel first.

- **Watch list, 2 January 2027 (Mark: "I don't want any strategies ruled out that will work").** Bar strength on the Dow (passed
  narrowly) and on SPY (failed its 2026 lock-box) both hold up on 1993 to 2015 (t 4.35 and 5.00, `results/decades.md`). Neither
  gets an elf yet: the swing desk grows only after Spring and Pogo have traded cleanly and the shared-fund order safeguard (item O)
  is in. Until then keep a forward table of their signals with no orders, and re-read both at 60 sessions. Also: add the
  country-funds rule to the luck check.

- **Master elf in full control (Mark, 2 January 2027). DONE the same day:** `floor_watch.py` (account against the elves' records every
  five minutes), rule 21 (halt on NEW trades when the desk is down 2% or a difference stands 15 minutes; every elf reads
  `state/halt_new.json` before opening), and the dress rehearsal `tests/rehearsal.py` (11 share elves, one account, one clock:
  25 sessions, 349 trades identical to each elf alone, 1,875 watch checks matched, three staged bad days handled). Run the
  rehearsal (`python tests/rehearsal.py`, four minutes) after any change to an elf, the close-out or the watch.
  NOT covered by the rehearsal, so watch for these on Monday 4 January: the made-up broker never refuses an order, so the
  real broker's refusal of an order that takes the account through zero, its wash-trade refusals and its rate limit are untested
  together; and two elves ordering in the same second (the rehearsal runs one at a time). If either shows, build the per-fund
  order lock (held back on purpose: a faulty lock would stop every elf). At pilot size a ranking rule is needed (one pot).
- **COLLECT FIRST in the next round: batch 27 (the UK morning), started 11:44 UK on 2 January and still running after an hour.**
  Six rows in research/log.md say PENDING (F1 to F3, X1 to X3). Read `results/batch27_log.txt`. If the job timed out (90 minutes),
  the cause is the 11,000 daily files in `duka.py`: download one instrument at a time with four threads, print progress by year,
  keep the parsed minutes in the Actions cache keyed by instrument and year so a re-run does not fetch them again, then re-run.
  If any rule clears develop and validate: a second, separately written version, then one reading of 2026, as `lockbox24.py` does.
  Brokers, for Mark, only if something passes: Trading 212's API covers Invest and Stocks ISA only (no spread bets, CFDs or
  currencies, buying only), so these six would need a spread-betting or currency broker with an API and a demo account; confirm
  which by looking it up before naming one to Mark. Leverage applies to all of them: say so.
- **UK markets (Mark, 2 January 2027): recording, not trading.** Batches 25 and 26 failed or could not be trusted (the London
  "open" in daily files is 10 to 20 bps from a tradable price). `record_uk.py` saves five-minute London prices for five funds
  each session day into `data_uk/` (the waker starts it). Re-open when there are about 250 sessions (early 2028), or sooner if
  Mark wants to pay for London intraday history. If a rule ever passes, the broker would be Trading 212's practice API (Invest
  or Stocks ISA, buying only).
- **An earlier start for UK hours (Mark, 2 January 2027).** Tested: the bounce on three London-listed funds, all six fail (batch 25).
  What is open: Alpaca trades US funds nearly round the clock on the account we have (pre-market from 04:00 New York, 09:00 UK;
  an overnight session before that), limit orders, thin books. So an earlier day means a rule for US funds in those hours, tested
  on pre-market bars we can already download: (1) does the move from 04:00 to 09:00 New York carry on or reverse by 09:30 and by
  10:30, on SPY and QQQ, at a cost that fits pre-market spreads (5 bp, not 1); (2) the night premium (N1, N2 of batch 22,
  positive in both periods, t 1.1 to 2.5) split into its three legs: evening, overnight session and pre-market, to see where it
  is earned; (3) do Spring's and Pogo's exits do better taken in the pre-market after a gap up than at 15:55. Pre-market range
  and gap-follow rules failed on 30 and 31 December, so expect fails. Also cheap and worth doing whatever the tests say: mark the
  swing elves' overnight holdings on the page from 09:00 UK using pre-market prices.
- **Batch 27 (the UK morning) is NOT run yet, 2 January 15:20 UK.** The free one-minute feed refuses fast requests (HTTP 503 and
  timeouts after three runs at 6 to 16 at once; `results/uk_data_probe_log.txt`). `duka.py` now asks two at a time, waits
  when refused, stops after 40 refusals in a row and keeps every day it has in `data_cache` (kept between runs by the
  workflow), so each run carries on from the last. To carry on: write a timestamp to `.github/batch27-request`, push, and read
  `results/batch27_log.txt`; repeat, a few hours apart, until it says the history is complete and prints six results. Do not
  raise the thread count. The six rows in the log stay PENDING; the attempts are already counted.
- **Direction agreed by Mark, 2 January 2027 ("go with all recommendations").** No more daily rules on SPY and QQQ: 33 years
  gave only the bounce. Research moves to (1) the UK morning (batch 27, carry on the download), (2) the options desk, (3) relations
  between two markets rather than one fund's own prices. Each idea still needs a reason and a declaration before it runs.
- **After batch 28 (2 January 2027).** Ten fails: no third idea on SPY and QQQ daily prices. The five bounce passes of batch 24
  are Spring's and Pogo's trades (77% to 100% overlap), so none becomes an elf. Still open from this round: the country funds in
  the luck check (needs a 13-fund loader); US funds in the UK morning (pre-market); the swing elves' holdings on the page from
  09:00 UK, which needs a first holding to show. Next research should look between markets or at the options desk, not at more
  daily rules on these two funds.
- **After batch 24 (2 January 2027).** The bounce idea now has five more passes and needs no more definitions. Next rounds:
  (a) overlap: how many of the VIX-spike, three-falls and 200-day trades are days Spring or Pogo already trade, and the luck
  check on all five plus the country funds; (b) ONE bounce desk design: which definitions together, at what size each, judged
  on the deepest fall over 33 years (2000 to 2002 and 2008 are in the data now); (c) a third INDEPENDENT idea on the long
  daily history, which is what the desk actually lacks: trend following over weeks (for example a 50-day breakout, or holding
  only above the 200-day average), the gap at the open, seasonal effects by weekday and month. Each needs a reason and a
  declaration first. (d) No catastrophe stop on the swing elves: S6 and S7 showed it does harm.
- **Research rounds, 2 and 3 January 2027 (Mark: "more strategies testing and ideas rest of today and tomorrow").** Daily prices
  from 1993 are now free (`decades.py`), so daily rules can be developed on 1993 to 2015, validated on 2016 to 2025 and read once
  on 2026. Candidates, each to be declared before running: (1) the VIX spike rule on the long history (it failed in 2016+ on
  trade count only, 71 against 100; VIX closes are free from 1990); (2) the RSI bounce only when the fund is above its 200-day
  average, as its authors publish it (a version 1.1 under rule 18, judged on the deepest fall as well as the average);
  (3) a catastrophe stop for the swing elves as version 1.1 (does a stop help or hurt over 33 years?); (4) turn of the month held
  through, on 1993+; (5) the days before US holidays; (6) three falls and a bounce on the long history (near miss, ten trades
  short). Add the country funds rule to the luck check. Keep to two data jobs at a time.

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
