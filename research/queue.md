# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top. During the testing phase
research runs every weekday evening after the US close, not weekly. There is no cap on new ideas in
the testing phase (rule 5); every one is still declared, logged and held to rule 12.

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
4. **Semiconductors (SMH) noise band.** Near miss on 30 December (develop t 2.07). Do not re-test the same
   rules on the same data. Revisit only with new data or as a trial if Mark asks.
5. **Longer-dated option selling.** Spreads sold for larger premiums and held for days. Not day trading and
   carries overnight risk, so it needs Mark's agreement before any paper bot is built.
