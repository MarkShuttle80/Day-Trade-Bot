# Research queue

Ideas waiting to be tested, in order. The research bot takes from the top.

1. **Stocks in play** using the pre-market screener in `isa-price-feed`. Reason: news attracts
   one-sided retail flow. Weakest candidate: the day trade desk's 45-session test failed.
2. **Breakout with a market filter** (trade only when SPY is on the same side of its session VWAP).
   Reason: breakouts against the index are more often absorbed. The day trade desk found this cut the
   loss from -0.07R to -0.02R on 60 sessions; test on four years.
