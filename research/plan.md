# Rolling plan

Updated 31 December 2026 after attempt 162. One screen. Research, not financial advice.

## Where the evidence points
- **Going with the move beats fading it, but only just.** Every fade tested has failed, most of them badly. The only
  passes or near passes are momentum on Nasdaq names.
- **The one pass is thin.** Nimble earns 4.8 bps a day at t 2.94. The best of 148 pure-chance ideas would reach 3.38 one time in 20, so
  luck is not ruled out. Paper sessions are the test that counts now.
- **Costs decide most results.** Few ideas make more than 5 bps a day. Same-day options have never covered theirs.
- **New momentum entries add nothing.** Fixed stops, ATR, VWAP and MACD versions on QQQ all failed in validate.
  Stop adding variants of this family.

## Next, in order (rules in queue.md)
| Idea | Who is on the other side, and why they keep paying | Blocker |
|---|---|---|
| Earnings day | Holders taking profit before large orders are filled | `SEC_CONTACT` secret to be added |
| Month-end rebalancing | Pension and target-date funds that must return to fixed weights | None |
| Noise band basket | Option hedgers and retail chasers in busy shares | None |
| Closing-pressure reversal | Hedgers who must trade before the close at any price | None |
| Overnight favourites fade | Retail orders at the open | Costs may take it all |

The shift is towards **forced flows** (rebalancing, hedging) and away from chart patterns.

## What would change the plan
- Nimble's live fills cost more than 1 bp a round trip: its edge falls to 4.0 bps at 2 bp and 3.1 at 3 bp.
- Nimble down more than 10% at its 20-session read: retired under rule 11, and the family has no pass left.
- A pass on month-end rebalancing: first edge from a second source, so worth more than another momentum pass.

## Markets under consideration
- TLT as one leg of month-end rebalancing. Already downloaded; tight spread.
- Ten busy shares for the basket. New to this project, so status `research` (rule 10).
- Bitcoin funds (IBIT): not yet. They listed in January 2024, too short for develop and validate.

## Sources
- Noise area momentum, SPY, 2007 to early 2024, Sharpe 1.33 net of costs: [Swiss Finance Institute 24-97](https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy)
- Hedging pushes the last half hour and reverts over the next days: [Baltussen and others, 2021](https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/)
- Leveraged fund effects have faded; option hedging effects have not: [Barbon and others](https://papers.ssrn.com/abstract=3925725)
- Rebalancing moves shares 17 bps over the next day: [NBER 33554](https://www.nber.org/papers/w33554)
- Overnight against intraday returns by share: [Lou, Polk and Skouras, 2019](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf)
- Prices jump within seconds of results: [Christensen and others](https://arxiv.org/pdf/2601.08962)
- SEC access rules: [Accessing EDGAR data](https://www.sec.gov/os/accessing-edgar-data)
