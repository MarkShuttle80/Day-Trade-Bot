# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top.

1. **Overnight drift** (buy the close, sell the open). Reason: investors are paid for holding risk
   when markets are shut. Test on existing data. *Requested 30 December 2026.*
2. **Selling defined-risk option spreads** (for example put credit spreads on SPY). Reason: option
   buyers overpay for protection; our own tests show buyers lose to time decay and costs. Needs real
   option quotes, so this is a forward paper test on Alpaca, built only after the first bot has proved
   the Alpaca order code.
3. **Stocks in play** using the pre-market screener in `isa-price-feed`. Reason: news attracts
   one-sided retail flow. Weakest candidate: the day trade desk's 45-session test failed.
