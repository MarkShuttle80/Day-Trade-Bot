# Learning bot review

Saturday 2 January 2027. Paper trading only. Research, not financial advice.

Two sessions so far, 30 and 31 December, so this week and all time are the same figures. The US market was shut on 1 January.
**Every elf has under 40 trades. All results below are noise, and no strategy was changed.**

## Results by elf

A trade here is one entry. Bell and Dash sell in two halves, which the trade log counts as two.

| Elf | Sessions | Trades | Net USD | Average a trade | Rough 95% range | Back-test average |
|---|---|---|---|---|---|---|
| Zip | 2 | 1 | +543.50 | +543.50 | one trade, none | -12.75 |
| Penny | 2 | 1 | -3.00 | -3.00 | one trade, none | -8.22 |
| Feather | 2 | 2 | -11.00 | -5.50 | -75 to +64 | -13.82 |
| Rusty | 2 | 0 | 0.00 | none | none | -7.03 |
| Nimble | 2 | 2 | +0.12 | +0.06 | -58 to +58 | +4.9 bps a day |
| Bell | 1 | 1 | +5.19 | +5.19 | one trade, none | +5.4 bps a trade (unseen year) |
| Dash | 1 | 1 | +0.59 | +0.59 | one trade, none | +5.4 bps a trade (unseen year) |
| Dusk (retired) | 2 | 2 | +4.21 | +2.10 | -4 to +9 | -2.8 bps a day (unseen year) |
| Volt | 2 | 0 | 0.00 | none | none | +10.1 bps a day |
| Chip | 1 | 0 | 0.00 | none | none | +6.3 bps a day (develop) |

- Total: USD +539.61 after USD 28.51 of modelled costs. Zip's one put is more than all of it. Without it the team is USD 3.89 down.
- Zip's rule lost 92% of its pot in the back-test. One win does not change that.
- In basis points (bps): Nimble +13.9 then -13.7, Bell +14.4, Dash +1.8, Dusk +4.8 then +7.9.
- Acorn, Echo, Chime, Dart, Spring and Pogo have not traded yet. Their first session is Monday 4 January.

## Where the results fell

Net USD, with the number of trades in brackets. UK time.

| Entry time | Options desk | Share elves |
|---|---|---|
| 14:30 to 15:00 | +543.50 (1) | none |
| 15:00 to 15:30 | -11.00 (1) | none |
| 15:30 to 16:00 | none | +0.66 (2) |
| 16:30 to 17:00 | -3.00 (2) | none |
| 19:00 to 19:30 | none | +4.65 (1) |
| 20:00 to 20:30 | none | +4.80 (3) |

| Exit reason | Options desk | Share elves |
|---|---|---|
| Target | +529.50 (4) | none |
| Close | none | +8.39 (3) |
| Left the band | none | -4.53 (1) |
| Closed early by the close-out | none | +6.25 (2) |

| Day | Market, first to last logged price | Options desk | Share elves |
|---|---|---|---|
| Wed 30 Dec | QQQ -1.49% (15:00 to 20:00), IWM -0.66% (14:55 to 16:06) | +532.50 (2) | +6.25 (2) |
| Thu 31 Dec | QQQ -0.13% (15:40 to 20:50), SPY -0.15% (15:45 to 20:50) | -3.00 (2) | +3.86 (4) |

- Market moves come from the trade log only, so they cover part of each day.
- Every share trade was a short, and both days drifted down. Day of week, direction and size of move cannot be told apart on two days.

## Fills

| Check | Figure | Reading |
|---|---|---|
| Nimble, late entry on 31 Dec | 42.6 bps worse | Late start. Fixed on 31 Dec: old decisions are now skipped |
| The other 7 share orders | 3.3 bps better on average | Too good to trust. The reference price can be stale (queue item I) |
| Feather, 30 Dec | Target USD 0.12, paid 0.27 | False target |
| Penny, 31 Dec | Target USD 0.08, paid 0.15 | False target |
| Feather, 31 Dec | Target USD 0.24, paid 0.40 | False target |

- All three spreads left at a "target" the market was not offering. The fix is already in `spread_bot.py`: two checks, one bid at the
  target, never pay up. It passes its tests but has not yet met a live session.
- The credit or debit an option elf aimed for at entry is not logged, so option entry slippage cannot be measured.

## Why trades were skipped

| Reason | Times | Cause |
|---|---|---|
| Breakout missed | 6 | 4 on 31 Dec from the late start. 2 on 30 Dec while Zip held IWM: one position at a time, as designed |
| Credit too small | 2 | Penny and Rusty on 30 Dec. The USD 0.10 minimum worked |
| No band break | 1 | Volt, 30 Dec. Normal |

No cases of no quote, entry not filled, no same-day contract or a daily loss limit.

## Faults

| Fault | State |
|---|---|
| Timed starts came about seven hours late on 30 and 31 Dec | Replaced by the waker relay. It is running now. It has not yet started a real trading session |
| 30 Dec: Nimble and Dusk closed 50 minutes early because the hand-over was not saved | Saving was rebuilt, and the 31 Dec hand-over worked |
| 31 Dec: audit alert, 12 option legs missing from the log | Explained: an extra options session. Merged, and the audit re-run matches |
| Monday's first job could run out of time | Fixed on 2 January with Mark's agreement. See below. Not yet proven in a live session |
| `state/health.md` dates from 30 Dec and says 0 sessions | The weekly Autopilot has not run since. Next due Sunday 3 Jan, 06:11 UK, on a GitHub timer that has been unreliable |
| Supabase has no row for the 30 Dec trades of Nimble and Dusk, or the 31 Dec daily results of Penny and Feather's extra session | The repository was rebuilt from the broker record and is the fuller copy. Supabase not edited |

### Monday's time limit

Before the fix, the waker started the session at about 14:15 UK. The first job would have been cut off after 355 minutes, between about 20:10 and 20:12 UK.

- The share elves hand over at 20:10 UK, so the save has between a few seconds and two minutes. On 31 December it took four seconds.
- An option elf still in a trade holds to 20:15 UK. That is past the limit, so its exit would not be logged by the elf.
  In Zip's back-test 54 of 281 trades (19%) ran to that time.
- If the save is lost, the close-out shuts the day elves' trades early, as on 30 December.
- Neither real session showed this: they began at 14:27 and 15:40 UK.

**Fixed, agreed by Mark on 2 January:** the waker now starts the session at about 14:25 UK (`555` changed to `565` in `.github/workflows/waker.yml`).
The cut-off moves to about 20:20 UK, and no elf acts before 14:45 UK.

No fault with a clear cause was found in those two files, so no bot code changed.

## Evolution and master bots

- Evolution bot: last ran on 30 December. Nothing promoted, nothing retired.
- Master bot: no elf paused. Zip, Penny, Feather and Rusty have used 2 of their 5 sessions.
- Dusk was retired by Mark on 1 January, not by a rule. Coil waits for Pogo's first completed trade.

## Learning

- No rule change proposed: no elf is near 40 trades.
- No new idea added: two days of trades do not suggest one.
- Watch on Monday: the start time, the 20:10 UK hand-over, the first 20:55 UK decisions by Spring and Pogo, and a clean audit.
