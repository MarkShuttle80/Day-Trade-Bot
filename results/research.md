# Research round

{"first_day": "2021-12-28", "develop_to": "2024-12-26", "validate_to": "2025-12-29", "lockbox_days_unread": 254, "variants_tested": 224, "cost_bps_round_trip": 2.9999999999999996}

## Underlying (net of 3 bps)

| strategy | symbol | params | dev n | dev bps | dev t | val n | val bps | val t |
|---|---|---|---|---|---|---|---|---|
| opening range with VWAP and volume, confirmed by SPY, 1 bp cost | IWM | IWM signal counts once SPY has signalled the same way | 322 | 6.46 | 1.63 | 120 | 11.06 | 1.53 |
| opening range with VWAP and volume, unchanged, 1 bp cost | IWM | the rule that passed on SPY and QQQ | 569 | 4.36 | 1.61 | 193 | 6.5 | 1.27 |
| opening range breakout as published, 1 bp cost | SPY | 15m, 1.5x volume, 2.4R | 83 | 13.39 | 2.07 | 36 | 14.81 | 1.1 |
| month-end rebalancing, 1 bp cost | SPY/TLT | SPY against TLT, 2 points apart | 91 | 11.51 | 2.0 | 25 | 8.75 | 1.08 |
| 15-minute opening range with VWAP and volume, 1 bp cost | QQQ | mid stop, half at 1.5R, half at 2.5R | 618 | 7.23 | 2.79 | 206 | 4.88 | 1.03 |
| 15-minute opening range with VWAP and volume, 1 bp cost (generous fills, bound only) | QQQ | mid stop, half at 1.5R, half at 2.5R | 618 | 7.23 | 2.79 | 206 | 4.88 | 1.03 |
| turn of the month, 1 bp cost | QQQ | last session and first three, open to close | 142 | 11.08 | 1.03 | 48 | 19.89 | 1.41 |
| turn of the month, 1 bp cost | SPY | last session and first three, open to close | 141 | 6.48 | 0.83 | 48 | 15.21 | 1.37 |
| noise band, 1 bp cost | QQQ | 14-day band, half-hourly | 734 | 5.59 | 2.72 | 250 | 3.46 | 0.79 |
| 15-minute opening range with VWAP and volume, 1 bp cost | SPY | mid stop, half at 1.5R, half at 2.5R | 529 | 5.9 | 2.9 | 199 | 2.94 | 0.7 |
| 15-minute opening range with VWAP and volume, 1 bp cost (generous fills, bound only) | SPY | mid stop, half at 1.5R, half at 2.5R | 529 | 5.94 | 2.92 | 199 | 2.94 | 0.7 |
| pre-market range break, midpoint stop, 1 bp cost | SPY | stop at midpoint | 701 | 1.55 | 0.69 | 240 | 3.52 | 0.72 |
| noise band, 1 bp cost | SMH | 14-day band, half-hourly | 733 | 6.31 | 2.07 | 248 | 4.07 | 0.67 |
| SPY leads: trade IWM on SPY's signal, 1 bp cost | IWM | IWM range midpoint as the stop | 442 | 1.94 | 0.65 | 166 | 6.94 | 1.27 |
| pre-market range break, 1 bp cost | SPY | stop at far side | 701 | 1.63 | 0.62 | 240 | 3.25 | 0.61 |
| breakout, 1 bp cost | QQQ | range 15m, target 2.0R, hold to 15:15 | 721 | 1.17 | 0.56 | 248 | 3.53 | 1.09 |
| EMA pullback continuation, trend days only, 1 bp cost | SPY | as above, outside the noise band | 390 | 1.13 | 0.54 | 125 | 8.0 | 1.55 |
| EMA pullback continuation, trend days only, 1 bp cost (generous fills, bound only) | SPY | as above, outside the noise band | 390 | 1.13 | 0.54 | 125 | 8.0 | 1.55 |
| noise band, 1 bp cost | GLD | 14-day band, half-hourly | 733 | 1.22 | 1.13 | 249 | 1.08 | 0.48 |
| noise band, 2 bp cost | TSLA | 14-day band, half-hourly | 739 | 14.36 | 2.76 | 251 | 4.33 | 0.46 |
| long-only volatility breakout, 1 bp cost | SPY | half the prior range, VWAP exit | 257 | 2.26 | 0.69 | 97 | 3.1 | 0.43 |
| noise band | QQQ | 14-day band, half-hourly | 734 | 3.75 | 1.82 | 250 | 1.79 | 0.41 |
| breakout, 1 bp cost | IWM | range 15m, target 2.0R, hold to 15:15 | 687 | 0.94 | 0.41 | 246 | 1.88 | 0.54 |
| EMA pullback continuation, 1 bp cost | SPY | 9/20 EMA, 2R target | 730 | 0.75 | 0.48 | 250 | 0.99 | 0.38 |
| EMA pullback continuation, 1 bp cost (generous fills, bound only) | SPY | 9/20 EMA, 2R target | 730 | 0.81 | 0.51 | 250 | 0.99 | 0.38 |
| long-only volatility breakout, 1 bp cost | QQQ | half the prior range, VWAP exit | 277 | 5.24 | 1.21 | 91 | 3.49 | 0.38 |
| opening range, 0.5R target, 1 bp cost | QQQ | Bell's entry, stop at far side | 618 | 4.37 | 2.01 | 206 | 1.24 | 0.35 |
| noise band, VWAP exit only, 1 bp cost | QQQ | Nimble's entry, no exit at the band | 734 | 6.62 | 3.06 | 250 | 1.56 | 0.34 |
| opening range, 0.5R target, 1 bp cost | SPY | Bell's entry, stop at far side | 529 | 1.21 | 0.71 | 199 | 0.99 | 0.33 |
| late-day momentum, 1 bp cost | QQQ | move over 1% by 15:00, to close | 311 | 7.65 | 2.43 | 82 | 1.59 | 0.29 |
| large candle, 30 minutes, 1 bp cost | IWM | 2.5x the 200-candle average, 0.5% stop | 163 | 3.66 | 0.62 | 53 | 3.25 | 0.29 |
| intraday pair, 1 bp cost | XLF/SPY | 2 deviations, out when halved | 152 | 0.34 | 0.25 | 56 | 3.25 | 1.5 |
| noise band basket, 2 bp cost | 10 shares | Nimble's rules, daily average | 733 | 2.09 | 1.1 | 248 | 1.03 | 0.24 |
| breakout, 1 bp cost | SPY | range 15m, target 2.0R, hold to 15:15 | 721 | 0.31 | 0.21 | 251 | 2.38 | 0.99 |
| first-hour range break, 1 bp cost | QQQ | stop at far side, 180 minutes | 680 | 0.39 | 0.16 | 231 | 4.34 | 0.82 |
| noise band by regime, 1 bp cost | SPY | momentum, volatile days only | 244 | 1.96 | 0.64 | 136 | 0.55 | 0.13 |
| breakout | QQQ | range 15m, target 3.0R, hold to 15:15 | 721 | 1.97 | 0.82 | 248 | 0.42 | 0.11 |
| noise band by regime, 1 bp cost | QQQ | momentum, volatile days only | 227 | 0.39 | 0.1 | 125 | 9.43 | 1.22 |
| overnight lean, 1 bp cost | SPY | 0.3%+ from 04:00, 09:35 to 11:00 | 303 | 0.28 | 0.09 | 79 | 3.94 | 0.51 |
| large candle, 30 minutes, 1 bp cost | SPY | 2.5x the 200-candle average, 0.5% stop | 93 | 13.54 | 1.88 | 52 | 0.59 | 0.05 |
| large candle, 30 minutes, 1 bp cost | GLD | 2.5x the 200-candle average, 0.5% stop | 172 | 2.69 | 0.72 | 61 | 0.35 | 0.05 |
| VWAP two-deviation breakout, 1 bp cost | QQQ | out through VWAP | 665 | 0.64 | 0.2 | 212 | 0.15 | 0.02 |
| pre-market range break, midpoint stop, 1 bp cost | QQQ | stop at midpoint | 709 | 4.37 | 1.43 | 233 | 0.1 | 0.02 |
| noise band, 1 bp cost | HYG | 14-day band, half-hourly | 733 | 0.01 | 0.01 | 248 | 0.04 | 0.06 |
| turnaround Tuesday, 1 bp cost | QQQ | weak Monday, reclaim of its low | 18 | 18.98 | 1.32 | 2 | 0.0 | 0.0 |
| noise band, 1 bp cost | SPY | 14-day band, half-hourly | 733 | 3.76 | 2.32 | 251 | -0.02 | -0.01 |
| closing-pressure reversal, 1 bp cost | SPY | last half hour 0.3%+, other side next day | 75 | -0.5 | -0.03 | 17 | 47.85 | 1.71 |
| pre-market range break, 1 bp cost | QQQ | stop at far side | 709 | 5.68 | 1.64 | 233 | -0.29 | -0.04 |
| opening range breakout as published, 1 bp cost | QQQ | 15m, 1.5x volume, 2.4R | 55 | -0.74 | -0.07 | 24 | 33.28 | 1.23 |
| EMA pullback continuation, trend days only, 1 bp cost | QQQ | as above, outside the noise band | 382 | 3.96 | 1.45 | 115 | -0.49 | -0.11 |
| EMA pullback continuation, trend days only, 1 bp cost (generous fills, bound only) | QQQ | as above, outside the noise band | 382 | 3.96 | 1.45 | 115 | -0.49 | -0.11 |
| turn of the month, 1 bp cost | IWM | last session and first three, open to close | 141 | -1.2 | -0.11 | 47 | 31.08 | 2.11 |
| late-day momentum, 1 bp cost | IWM | move over 1% by 15:00, to close | 337 | 0.0 | 0.0 | 88 | -0.66 | -0.16 |
| all other days (comparison only), 1 bp cost | SPY | open to close | 606 | -0.59 | -0.16 | 203 | -0.77 | -0.1 |
| prior-day sweep fade, 1 bp cost | IWM | reclaim within 3 bars, target mid-range | 388 | -0.47 | -0.18 | 114 | -0.15 | -0.04 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | IWM | reclaim within 3 bars, target mid-range | 388 | -0.47 | -0.18 | 114 | -0.15 | -0.04 |
| turnaround Tuesday, 1 bp cost | SPY | weak Monday, reclaim of its low | 13 | -2.68 | -0.2 | 2 | 0.0 | 0.0 |
| large candle, 60 minutes, 1 bp cost | GLD | 2.5x the 200-candle average, 0.5% stop | 87 | -0.89 | -0.21 | 29 | 7.45 | 0.73 |
| first-hour range break, 1 bp cost | SPY | stop at far side, 180 minutes | 703 | -0.4 | -0.21 | 239 | -0.59 | -0.19 |
| breakout | SPY | range 15m, target 3.0R, hold to 15:15 | 721 | -0.38 | -0.23 | 251 | -0.49 | -0.17 |
| noise band, 1 bp cost | SLV | 14-day band, half-hourly | 733 | -0.47 | -0.23 | 251 | 2.99 | 0.72 |
| closing-pressure reversal, 1 bp cost | QQQ | last half hour 0.3%+, other side next day | 106 | -3.53 | -0.23 | 23 | 39.76 | 1.37 |
| large candle, 60 minutes, 1 bp cost | IWM | 2.5x the 200-candle average, 0.5% stop | 70 | 14.09 | 1.53 | 34 | -2.89 | -0.23 |
| breakout | QQQ | range 15m, target 1.5R, hold to 15:15 | 721 | -0.46 | -0.24 | 248 | 1.03 | 0.36 |
| noise band, 1 bp cost | EEM | 14-day band, half-hourly | 733 | -0.29 | -0.25 | 248 | 1.64 | 0.71 |
| overnight lean, 1 bp cost | QQQ | 0.3%+ from 04:00, 09:35 to 11:00 | 385 | -0.95 | -0.25 | 107 | 3.2 | 0.43 |
| overnight drift | QQQ | 3 bps cost | 752 | -0.82 | -0.26 | 251 | 2.7 | 0.46 |
| late-day momentum, 1 bp cost | SPY | move over 1% by 15:00, to close | 196 | 1.22 | 0.34 | 52 | -1.92 | -0.3 |
| overnight drift | IWM | 3 bps cost | 752 | 0.24 | 0.08 | 251 | -1.99 | -0.33 |
| breakout + SPY filter | QQQ | range 15m, target 2.0R | 699 | -0.72 | -0.34 | 244 | 1.42 | 0.44 |
| breakout | QQQ | range 15m, target 3.0R, hold 90 | 721 | -0.7 | -0.37 | 248 | 0.32 | 0.1 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | QQQ | reclaim within 3 bars, target mid-range | 365 | -0.87 | -0.37 | 115 | 0.43 | 0.14 |
| all other days (comparison only), 1 bp cost | QQQ | open to close | 606 | -0.92 | -0.18 | 202 | -3.52 | -0.37 |
| breakout | QQQ | range 15m, target 2.0R, hold to 15:15 | 721 | -0.83 | -0.4 | 248 | 1.53 | 0.47 |
| noise band by regime, 1 bp cost | IWM | fade, every day | 733 | 1.69 | 0.74 | 249 | -1.54 | -0.4 |
| noise band, 2 bp cost | MSFT | 14-day band, half-hourly | 733 | -0.74 | -0.3 | 248 | -1.65 | -0.41 |
| breakout | IWM | range 15m, target 3.0R, hold to 15:15 | 687 | -1.05 | -0.42 | 246 | -0.29 | -0.07 |
| ATR channel breakout, 1 bp cost | QQQ | 14-day ATR from prior close | 154 | 12.61 | 2.03 | 53 | -8.8 | -0.43 |
| relative momentum, 1 bp cost | QQQ/IWM | stronger vs weaker from 10:00 | 746 | -0.51 | -0.44 | 249 | 1.12 | 0.57 |
| prior-day sweep fade, 1 bp cost | QQQ | reclaim within 3 bars, target mid-range | 365 | -1.03 | -0.45 | 115 | 0.43 | 0.14 |
| breakout | IWM | range 15m, target 2.0R, hold to 15:15 | 687 | -1.06 | -0.47 | 246 | -0.12 | -0.03 |
| pre-market range fade, 1 bp cost | SPY | poke and close back inside, to midpoint | 568 | 0.02 | 0.02 | 184 | -1.02 | -0.52 |
| prior-day range breakout, 1 bp cost | QQQ | 30m close, mid-bar stop, 2.5R | 561 | -0.26 | -0.14 | 190 | -1.86 | -0.54 |
| breakout | IWM | range 30m, target 2.0R, hold to 15:15 | 629 | -1.3 | -0.51 | 224 | -2.33 | -0.55 |
| overnight drift | SPY | 3 bps cost | 752 | -1.36 | -0.58 | 251 | 0.04 | 0.01 |
| noise band by regime, 1 bp cost | IWM | fade, calm days only | 395 | -1.03 | -0.37 | 120 | -3.32 | -0.6 |
| noise band, 1 bp cost | DIA | 14-day band, half-hourly | 733 | -0.91 | -0.6 | 248 | -1.07 | -0.43 |
| noise band, 2 bp cost | AAPL | 14-day band, half-hourly | 735 | -1.65 | -0.63 | 249 | 4.05 | 0.66 |
| flush below 5-day low, 1 bp cost | QQQ | 3x volume, top-half close | 45 | -0.87 | -0.08 | 23 | -6.94 | -0.64 |
| breakout + SPY filter | IWM | range 30m, target 2.0R | 580 | -0.27 | -0.1 | 189 | -3.15 | -0.65 |
| overnight drift | IWM | 3 bps cost plus 2 bps financing | 752 | -1.76 | -0.56 | 251 | -3.99 | -0.67 |
| large candle, 60 minutes, 1 bp cost | SPY | 2.5x the 200-candle average, 0.5% stop | 53 | 10.34 | 1.03 | 34 | -7.08 | -0.67 |
| noise band | SPY | 14-day band, half-hourly | 733 | 1.83 | 1.12 | 251 | -1.84 | -0.68 |
| breakout + SPY filter | IWM | range 15m, target 2.0R | 604 | -1.73 | -0.7 | 219 | 0.33 | 0.09 |
| VWAP band fade, range days only, 1 bp cost (generous fills, bound only) | QQQ | as above, inside the noise band | 515 | -1.16 | -0.71 | 168 | -0.29 | -0.13 |
| EMA pullback, mid-morning only, 1 bp cost | QQQ | triggers 10:30 to 12:00 | 573 | -1.46 | -0.73 | 201 | -1.66 | -0.48 |
| EMA pullback, mid-morning only, 1 bp cost (generous fills, bound only) | QQQ | triggers 10:30 to 12:00 | 573 | -1.46 | -0.73 | 201 | -1.66 | -0.48 |
| pre-market range fade, 1 bp cost | QQQ | poke and close back inside, to midpoint | 559 | -1.21 | -0.75 | 176 | -1.1 | -0.38 |
| noise band, 2 bp cost | META | 14-day band, half-hourly | 733 | 0.43 | 0.12 | 249 | -4.26 | -0.76 |
| noise band, 1 bp cost | IWM | 14-day band, half-hourly | 733 | -1.67 | -0.81 | 249 | -2.38 | -0.65 |
| breakout | QQQ | range 15m, target 3.0R, hold 60 | 721 | -1.35 | -0.82 | 248 | 1.0 | 0.32 |
| breakout | IWM | range 30m, target 3.0R, hold to 15:15 | 629 | -1.84 | -0.68 | 224 | -3.6 | -0.82 |
| closing-pressure reversal, 1 bp cost | IWM | last half hour 0.3%+, other side next day | 80 | -12.43 | -0.82 | 14 | 77.22 | 2.25 |
| all other days (comparison only), 1 bp cost | IWM | open to close | 606 | -3.98 | -0.82 | 202 | -2.46 | -0.26 |
| breakout | QQQ | range 15m, target 2.0R, hold 90 | 721 | -1.49 | -0.84 | 248 | 0.71 | 0.26 |
| breakout | IWM | range 30m, target 1.5R, hold to 15:15 | 629 | -2.04 | -0.85 | 224 | -2.01 | -0.51 |
| overnight drift | QQQ | 3 bps cost plus 2 bps financing | 752 | -2.82 | -0.91 | 251 | 0.7 | 0.12 |
| breakout | IWM | range 15m, target 1.5R, hold to 15:15 | 687 | -1.89 | -0.91 | 246 | -2.08 | -0.67 |
| pre-market range break, 1 bp cost | IWM | stop at far side | 711 | -3.36 | -0.94 | 229 | -2.58 | -0.35 |
| pre-market range break, midpoint stop, 1 bp cost | IWM | stop at midpoint | 711 | -1.88 | -0.63 | 229 | -5.42 | -0.94 |
| VWAP band fade, range days only, 1 bp cost | QQQ | as above, inside the noise band | 515 | -1.65 | -1.0 | 168 | -0.29 | -0.13 |
| prior-day sweep fade to VWAP, 1 bp cost (generous fills, bound only) | QQQ | reclaim within 3 bars, target VWAP | 226 | -1.56 | -1.0 | 69 | 4.04 | 0.71 |
| noise band by regime, 1 bp cost | IWM | momentum, volatile days only | 271 | -3.43 | -1.01 | 129 | -4.48 | -0.91 |
| intraday pair, 1 bp cost | SPY/QQQ | 2 deviations, out when halved | 171 | -0.29 | -0.25 | 51 | -1.92 | -1.03 |
| breakout | QQQ | range 15m, target 1.5R, hold 90 | 721 | -1.75 | -1.05 | 248 | 0.08 | 0.03 |
| noise band by regime, 1 bp cost | IWM | regime switch: momentum when volatile, fade when calm | 666 | -2.01 | -0.92 | 249 | -3.92 | -1.07 |
| noise band, 2 bp cost | NVDA | 14-day band, half-hourly | 737 | 4.65 | 0.96 | 251 | -7.89 | -1.08 |
| VWAP pullback on trend days, 1 bp cost (generous fills, bound only) | QQQ | 9/21 EMA, RSI 50, 2R target | 422 | 0.12 | 0.06 | 144 | -4.39 | -1.1 |
| noise band, 1 bp cost | XLF | 14-day band, half-hourly | 733 | -1.86 | -1.11 | 248 | -1.94 | -0.61 |
| VWAP pullback on trend days, 1 bp cost | QQQ | 9/21 EMA, RSI 50, 2R target | 422 | -0.03 | -0.02 | 144 | -4.42 | -1.11 |
| large candle, 60 minutes, 1 bp cost | QQQ | 2.5x the 200-candle average, 0.5% stop | 38 | 27.5 | 1.83 | 33 | -14.62 | -1.11 |
| MACD with 200-bar trend, 1 bp cost | QQQ | 12/26/9 on 5m bars | 706 | 2.26 | 1.06 | 231 | -3.81 | -1.15 |
| breakout | SPY | range 15m, target 2.0R, hold to 15:15 | 721 | -1.69 | -1.18 | 251 | 0.38 | 0.16 |
| noise band breakout with fixed stop, 1 bp cost | QQQ | 30m close, mid-bar stop, 2.5R | 434 | 6.83 | 2.66 | 134 | -4.28 | -1.2 |
| gap follow, 1 bp cost | SPY | gap over 0.5%, 09:35 to close | 253 | -3.14 | -0.47 | 74 | -22.43 | -1.21 |
| EMA pullback continuation, 1 bp cost | QQQ | 9/20 EMA, 2R target | 726 | 0.52 | 0.26 | 250 | -3.86 | -1.21 |
| EMA pullback continuation, 1 bp cost (generous fills, bound only) | QQQ | 9/20 EMA, 2R target | 726 | 0.59 | 0.29 | 250 | -3.86 | -1.21 |
| noise band, 1 bp cost | XLE | 14-day band, half-hourly | 733 | -1.75 | -0.8 | 248 | -4.5 | -1.22 |
| breakout | QQQ | range 15m, target 2.0R, hold 60 | 721 | -1.99 | -1.27 | 248 | 0.37 | 0.14 |
| VWAP band fade, 1 bp cost (generous fills, bound only) | QQQ | 2 dev tag then reclaim, target VWAP | 649 | -2.05 | -1.27 | 212 | 2.72 | 0.97 |
| large candle, 30 minutes, 1 bp cost | QQQ | 2.5x the 200-candle average, 0.5% stop | 107 | 13.8 | 1.78 | 56 | -10.87 | -1.27 |
| breakout | IWM | range 15m, target 2.0R, hold 90 | 687 | -2.61 | -1.32 | 246 | 0.55 | 0.19 |
| gap follow, 1 bp cost | IWM | gap over 0.5%, 09:35 to close | 354 | -4.43 | -0.67 | 118 | -17.59 | -1.32 |
| breakout | IWM | range 15m, target 3.0R, hold 90 | 687 | -2.8 | -1.37 | 246 | -0.03 | -0.01 |
| prior-day sweep fade to VWAP, 1 bp cost | QQQ | reclaim within 3 bars, target VWAP | 226 | -2.14 | -1.37 | 69 | 4.04 | 0.71 |
| breakout + SPY filter | QQQ | range 30m, target 2.0R | 657 | -0.39 | -0.16 | 228 | -4.91 | -1.39 |
| breakout | QQQ | range 30m, target 2.0R, hold to 15:15 | 665 | -0.41 | -0.17 | 228 | -4.91 | -1.39 |
| breakout | QQQ | range 30m, target 3.0R, hold 60 | 665 | -2.28 | -1.39 | 228 | -4.04 | -1.39 |
| EMA pullback, mid-morning only, 1 bp cost | SPY | triggers 10:30 to 12:00 | 569 | -2.02 | -1.4 | 192 | 0.29 | 0.11 |
| EMA pullback, mid-morning only, 1 bp cost (generous fills, bound only) | SPY | triggers 10:30 to 12:00 | 569 | -2.02 | -1.4 | 192 | 0.29 | 0.11 |
| prior-day sweep fade, 1 bp cost | SPY | reclaim within 3 bars, target mid-range | 346 | -2.3 | -1.41 | 116 | -1.65 | -0.54 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | SPY | reclaim within 3 bars, target mid-range | 346 | -2.3 | -1.41 | 116 | -1.65 | -0.54 |
| overnight drift | SPY | 3 bps cost plus 2 bps financing | 752 | -3.36 | -1.42 | 251 | -1.96 | -0.42 |
| breakout | QQQ | range 15m, target 1.5R, hold 60 | 721 | -2.13 | -1.42 | 248 | -0.1 | -0.04 |
| breakout | SPY | range 30m, target 1.5R, hold to 15:15 | 677 | -2.05 | -1.39 | 242 | -3.75 | -1.51 |
| VWAP band fade, 1 bp cost | QQQ | 2 dev tag then reclaim, target VWAP | 649 | -2.44 | -1.51 | 212 | 1.95 | 0.65 |
| breakout | QQQ | range 30m, target 1.5R, hold 90 | 665 | -2.71 | -1.55 | 228 | -4.21 | -1.57 |
| pre-market range fade, 1 bp cost | IWM | poke and close back inside, to midpoint | 528 | -2.8 | -1.58 | 176 | -0.22 | -0.09 |
| gap follow, 1 bp cost | QQQ | gap over 0.5%, 09:35 to close | 334 | 2.02 | 0.28 | 103 | -19.44 | -1.6 |
| breakout | IWM | range 15m, target 1.5R, hold 90 | 687 | -3.03 | -1.62 | 246 | -0.28 | -0.1 |
| prior-day sweep fade to VWAP, 1 bp cost (generous fills, bound only) | SPY | reclaim within 3 bars, target VWAP | 254 | -0.09 | -0.08 | 79 | -4.9 | -1.64 |
| breakout | QQQ | range 30m, target 2.0R, hold 90 | 665 | -2.85 | -1.58 | 228 | -4.53 | -1.66 |
| prior-day sweep fade to VWAP, 1 bp cost | SPY | reclaim within 3 bars, target VWAP | 254 | -0.68 | -0.59 | 79 | -5.05 | -1.69 |
| breakout | QQQ | range 30m, target 2.0R, hold 60 | 665 | -2.73 | -1.71 | 228 | -3.59 | -1.25 |
| breakout | QQQ | range 30m, target 1.5R, hold 60 | 665 | -2.78 | -1.77 | 228 | -4.27 | -1.53 |
| VWAP pullback on trend days, 1 bp cost (generous fills, bound only) | SPY | 9/21 EMA, RSI 50, 2R target | 458 | -2.24 | -1.78 | 137 | 3.46 | 0.86 |
| noise band | IWM | 14-day band, half-hourly | 733 | -3.72 | -1.79 | 249 | -4.29 | -1.17 |
| breakout | QQQ | range 30m, target 1.5R, hold to 15:15 | 665 | -0.25 | -0.12 | 228 | -6.16 | -1.85 |
| noise band, 1 bp cost | USO | 14-day band, half-hourly | 733 | -5.07 | -1.88 | 248 | -5.88 | -1.31 |
| breakout | SPY | range 30m, target 2.0R, hold to 15:15 | 677 | -0.96 | -0.59 | 242 | -4.91 | -1.89 |
| VWAP pullback on trend days, 1 bp cost | SPY | 9/21 EMA, RSI 50, 2R target | 458 | -2.42 | -1.93 | 137 | 3.36 | 0.84 |
| noise band, 2 bp cost | AMZN | 14-day band, half-hourly | 737 | 1.58 | 0.51 | 249 | -9.28 | -1.99 |
| breakout | SPY | range 30m, target 3.0R, hold 90 | 677 | -2.3 | -1.76 | 242 | -4.13 | -2.02 |
| noise band by regime, 1 bp cost | SPY | regime switch: momentum when volatile, fade when calm | 666 | -3.45 | -2.03 | 251 | -0.27 | -0.1 |
| breakout | QQQ | range 30m, target 3.0R, hold to 15:15 | 665 | 0.86 | 0.33 | 228 | -7.3 | -2.04 |
| flush below 5-day low, 1 bp cost | IWM | 3x volume, top-half close | 73 | -9.91 | -2.06 | 23 | 5.87 | 0.34 |
| breakout | SPY | range 30m, target 3.0R, hold to 15:15 | 677 | 0.57 | 0.31 | 242 | -5.69 | -2.08 |
| breakout | SPY | range 30m, target 3.0R, hold 60 | 677 | -2.39 | -2.09 | 242 | -2.69 | -1.18 |
| breakout | IWM | range 30m, target 3.0R, hold 90 | 629 | -4.33 | -2.13 | 224 | -2.09 | -0.63 |
| breakout | IWM | range 15m, target 2.0R, hold 60 | 687 | -3.87 | -2.17 | 246 | -1.25 | -0.46 |
| breakout | SPY | range 30m, target 2.0R, hold 90 | 677 | -2.76 | -2.23 | 242 | -3.38 | -1.62 |
| breakout | SPY | range 15m, target 1.5R, hold to 15:15 | 721 | -2.85 | -2.24 | 251 | 0.16 | 0.08 |
| noise band, 1 bp cost | TLT | 14-day band, half-hourly | 733 | 0.86 | 0.66 | 248 | -3.75 | -2.24 |
| breakout | SPY | range 30m, target 2.0R, hold 60 | 677 | -2.52 | -2.26 | 242 | -2.19 | -0.94 |
| breakout | QQQ | range 30m, target 3.0R, hold 90 | 665 | -2.21 | -1.19 | 228 | -6.12 | -2.27 |
| breakout | IWM | range 30m, target 2.0R, hold 90 | 629 | -4.5 | -2.27 | 224 | -1.0 | -0.3 |
| breakout | IWM | range 30m, target 1.5R, hold 90 | 629 | -4.42 | -2.28 | 224 | -0.69 | -0.21 |
| breakout | IWM | range 15m, target 3.0R, hold 60 | 687 | -4.24 | -2.36 | 246 | -2.19 | -0.78 |
| breakout | SPY | range 15m, target 3.0R, hold 90 | 721 | -3.1 | -2.43 | 251 | 0.1 | 0.04 |
| breakout | IWM | range 15m, target 1.5R, hold 60 | 687 | -4.18 | -2.45 | 246 | -1.55 | -0.61 |
| flush below 5-day low, 1 bp cost | SPY | 3x volume, top-half close | 47 | 0.76 | 0.12 | 25 | -15.71 | -2.5 |
| breakout | SPY | range 30m, target 1.5R, hold 60 | 677 | -2.81 | -2.58 | 242 | -2.46 | -1.09 |
| breakout | IWM | range 30m, target 2.0R, hold 60 | 629 | -4.7 | -2.6 | 224 | -1.52 | -0.43 |
| breakout | IWM | range 30m, target 3.0R, hold 60 | 629 | -4.82 | -2.67 | 224 | -2.83 | -0.82 |
| breakout | IWM | range 30m, target 1.5R, hold 60 | 629 | -4.77 | -2.69 | 224 | -1.37 | -0.39 |
| noise band by regime, 1 bp cost | QQQ | regime switch: momentum when volatile, fade when calm | 667 | -6.14 | -2.83 | 250 | 4.99 | 1.13 |
| breakout | SPY | range 30m, target 1.5R, hold 90 | 677 | -3.35 | -2.85 | 242 | -3.08 | -1.51 |
| last half hour | QQQ | threshold 0.2% | 580 | -3.96 | -2.87 | 193 | -5.42 | -2.34 |
| short RSI dip-buy, 1 bp cost | SPY | RSI 2/3/5 below 10/20/30 | 702 | -3.48 | -2.95 | 236 | -3.61 | -1.49 |
| breakout | SPY | range 15m, target 3.0R, hold 60 | 721 | -3.4 | -2.97 | 251 | 0.09 | 0.04 |
| last half hour | SPY | threshold 0.0% | 746 | -3.07 | -2.98 | 250 | -3.23 | -2.04 |
| breakout | SPY | range 15m, target 2.0R, hold 90 | 721 | -3.64 | -3.08 | 251 | 0.47 | 0.22 |
| last half hour | SPY | threshold 0.2% | 506 | -3.91 | -3.12 | 162 | -5.65 | -2.58 |
| noise band by regime, 1 bp cost | SPY | fade, calm days only | 422 | -6.58 | -3.3 | 115 | -1.24 | -0.36 |
| breakout | SPY | range 15m, target 1.5R, hold 90 | 721 | -3.88 | -3.53 | 251 | -0.39 | -0.21 |
| breakout | SPY | range 15m, target 2.0R, hold 60 | 721 | -3.89 | -3.59 | 251 | 0.07 | 0.03 |
| short RSI dip-buy, 1 bp cost | QQQ | RSI 2/3/5 below 10/20/30 | 699 | -5.55 | -3.62 | 237 | -3.9 | -1.36 |
| noise band by regime, 1 bp cost | QQQ | fade, calm days only | 440 | -9.51 | -3.68 | 125 | 0.56 | 0.13 |
| last half hour | QQQ | threshold 0.0% | 746 | -4.51 | -3.76 | 250 | -4.45 | -2.34 |
| breakout | SPY | range 15m, target 1.5R, hold 60 | 721 | -3.97 | -3.89 | 251 | -0.67 | -0.36 |
| VWAP band fade, range days only, 1 bp cost (generous fills, bound only) | SPY | as above, inside the noise band | 548 | -4.56 | -4.14 | 183 | -3.54 | -1.96 |
| last half hour | IWM | threshold 0.2% | 641 | -5.19 | -4.28 | 206 | -3.46 | -1.87 |
| last half hour | IWM | threshold 0.0% | 744 | -4.92 | -4.39 | 249 | -3.55 | -2.13 |
| VWAP band fade, range days only, 1 bp cost | SPY | as above, inside the noise band | 548 | -4.86 | -4.42 | 183 | -4.44 | -2.64 |
| VWAP band fade, 1 bp cost (generous fills, bound only) | SPY | 2 dev tag then reclaim, target VWAP | 694 | -5.21 | -5.0 | 220 | -3.07 | -1.39 |
| VWAP band fade, 1 bp cost | SPY | 2 dev tag then reclaim, target VWAP | 694 | -5.45 | -5.25 | 220 | -3.82 | -1.61 |

## Breakout expressed as one long option (all symbols)

| params | dev n | dev $/contract | dev % of premium | val n | val $/contract | val % of premium | avg premium $ |
|---|---|---|---|---|---|---|---|
| hold to 15:15, 0 days to expiry, at the money | 2129 | -23.68 | -12.98 | 745 | -25.24 | -10.88 | 182.0 |
| hold to 15:15, 0 days to expiry, 2% in the money | 2129 | -18.32 | -2.58 | 745 | -16.16 | -1.68 | 710.0 |
| hold to 15:15, 5 days to expiry, at the money | 2129 | -17.89 | -3.87 | 745 | -16.89 | -2.86 | 463.0 |
| hold to 15:15, 5 days to expiry, 2% in the money | 2129 | -23.95 | -2.67 | 745 | -23.4 | -1.97 | 896.0 |
| hold to 15:15, 10 days to expiry, at the money | 2129 | -19.72 | -3.14 | 745 | -19.27 | -2.4 | 628.0 |
| hold to 15:15, 10 days to expiry, 2% in the money | 2129 | -26.31 | -2.53 | 745 | -26.77 | -1.96 | 1039.0 |
| hold 60, 0 days to expiry, at the money | 2129 | -13.91 | -7.63 | 745 | -8.91 | -3.84 | 182.0 |
| hold 60, 0 days to expiry, 2% in the money | 2129 | -21.41 | -3.01 | 745 | -15.74 | -1.64 | 710.0 |
| hold 60, 5 days to expiry, at the money | 2129 | -16.81 | -3.63 | 745 | -13.22 | -2.24 | 463.0 |
| hold 60, 5 days to expiry, 2% in the money | 2129 | -24.81 | -2.77 | 745 | -21.63 | -1.82 | 896.0 |
| hold 60, 10 days to expiry, at the money | 2129 | -19.67 | -3.13 | 745 | -17.03 | -2.12 | 628.0 |
| hold 60, 10 days to expiry, 2% in the money | 2129 | -27.45 | -2.64 | 745 | -25.61 | -1.87 | 1039.0 |
| hold 90, 0 days to expiry, at the money | 2129 | -14.86 | -8.15 | 745 | -10.75 | -4.63 | 182.0 |
| hold 90, 0 days to expiry, 2% in the money | 2129 | -20.61 | -2.9 | 745 | -14.54 | -1.51 | 710.0 |
| hold 90, 5 days to expiry, at the money | 2129 | -16.72 | -3.61 | 745 | -13.09 | -2.21 | 463.0 |
| hold 90, 5 days to expiry, 2% in the money | 2129 | -24.37 | -2.72 | 745 | -20.85 | -1.76 | 896.0 |
| hold 90, 10 days to expiry, at the money | 2129 | -19.43 | -3.09 | 745 | -16.62 | -2.07 | 628.0 |
| hold 90, 10 days to expiry, 2% in the money | 2129 | -27.0 | -2.6 | 745 | -24.77 | -1.81 | 1039.0 |
