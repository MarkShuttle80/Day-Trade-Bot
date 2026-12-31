# Research round

{"first_day": "2021-12-27", "develop_to": "2024-12-24", "validate_to": "2025-12-29", "lockbox_days_unread": 253, "variants_tested": 182, "cost_bps_round_trip": 2.9999999999999996}

## Underlying (net of 3 bps)

| strategy | symbol | params | dev n | dev bps | dev t | val n | val bps | val t |
|---|---|---|---|---|---|---|---|---|
| opening range breakout as published, 1 bp cost | SPY | 15m, 1.5x volume, 2.4R | 83 | 13.39 | 2.07 | 36 | 14.81 | 1.1 |
| 15-minute opening range with VWAP and volume, 1 bp cost | QQQ | mid stop, half at 1.5R, half at 2.5R | 619 | 7.16 | 2.76 | 206 | 4.88 | 1.03 |
| 15-minute opening range with VWAP and volume, 1 bp cost (generous fills, bound only) | QQQ | mid stop, half at 1.5R, half at 2.5R | 619 | 7.16 | 2.76 | 206 | 4.88 | 1.03 |
| noise band, 1 bp cost | QQQ | 14-day band, half-hourly | 735 | 5.52 | 2.69 | 250 | 3.46 | 0.79 |
| 15-minute opening range with VWAP and volume, 1 bp cost | SPY | mid stop, half at 1.5R, half at 2.5R | 530 | 5.91 | 2.91 | 199 | 2.94 | 0.7 |
| 15-minute opening range with VWAP and volume, 1 bp cost (generous fills, bound only) | SPY | mid stop, half at 1.5R, half at 2.5R | 530 | 5.95 | 2.93 | 199 | 2.94 | 0.7 |
| noise band, 1 bp cost | SMH | 14-day band, half-hourly | 734 | 6.31 | 2.07 | 248 | 4.07 | 0.67 |
| noise band, 2 bp cost | TSLA | 14-day band, half-hourly | 739 | 13.91 | 2.69 | 252 | 5.65 | 0.6 |
| EMA pullback continuation, trend days only, 1 bp cost | SPY | as above, outside the noise band | 390 | 1.13 | 0.54 | 125 | 8.0 | 1.55 |
| EMA pullback continuation, trend days only, 1 bp cost (generous fills, bound only) | SPY | as above, outside the noise band | 390 | 1.13 | 0.54 | 125 | 8.0 | 1.55 |
| breakout, 1 bp cost | QQQ | range 15m, target 2.0R, hold to 15:15 | 721 | 1.04 | 0.5 | 249 | 3.66 | 1.14 |
| noise band, 1 bp cost | GLD | 14-day band, half-hourly | 734 | 1.19 | 1.1 | 249 | 1.08 | 0.48 |
| noise band | QQQ | 14-day band, half-hourly | 735 | 3.69 | 1.79 | 250 | 1.79 | 0.41 |
| EMA pullback continuation, 1 bp cost | SPY | 9/20 EMA, 2R target | 731 | 0.69 | 0.44 | 250 | 0.99 | 0.38 |
| EMA pullback continuation, 1 bp cost (generous fills, bound only) | SPY | 9/20 EMA, 2R target | 731 | 0.75 | 0.48 | 250 | 0.99 | 0.38 |
| breakout, 1 bp cost | IWM | range 15m, target 2.0R, hold to 15:15 | 687 | 0.81 | 0.35 | 247 | 2.05 | 0.59 |
| late-day momentum, 1 bp cost | QQQ | move over 1% by 15:00, to close | 311 | 7.65 | 2.43 | 82 | 1.59 | 0.29 |
| noise band by regime, 1 bp cost | QQQ | momentum, volatile days only | 229 | 0.84 | 0.21 | 125 | 9.43 | 1.22 |
| breakout | QQQ | range 15m, target 3.0R, hold to 15:15 | 721 | 1.82 | 0.75 | 249 | 0.63 | 0.17 |
| breakout, 1 bp cost | SPY | range 15m, target 2.0R, hold to 15:15 | 721 | 0.21 | 0.15 | 252 | 2.47 | 1.03 |
| noise band by regime, 1 bp cost | SPY | momentum, volatile days only | 244 | 1.96 | 0.64 | 136 | 0.55 | 0.13 |
| VWAP two-deviation breakout, 1 bp cost | QQQ | out through VWAP | 666 | 0.7 | 0.22 | 212 | 0.15 | 0.02 |
| noise band, 1 bp cost | HYG | 14-day band, half-hourly | 734 | 0.01 | 0.01 | 248 | 0.04 | 0.06 |
| turnaround Tuesday, 1 bp cost | QQQ | weak Monday, reclaim of its low | 18 | 18.98 | 1.32 | 2 | 0.0 | 0.0 |
| noise band, 1 bp cost | SPY | 14-day band, half-hourly | 734 | 3.75 | 2.32 | 251 | -0.02 | -0.01 |
| opening range breakout as published, 1 bp cost | QQQ | 15m, 1.5x volume, 2.4R | 55 | -0.74 | -0.07 | 24 | 33.28 | 1.23 |
| EMA pullback continuation, trend days only, 1 bp cost | QQQ | as above, outside the noise band | 382 | 3.96 | 1.45 | 115 | -0.49 | -0.11 |
| EMA pullback continuation, trend days only, 1 bp cost (generous fills, bound only) | QQQ | as above, outside the noise band | 382 | 3.96 | 1.45 | 115 | -0.49 | -0.11 |
| late-day momentum, 1 bp cost | IWM | move over 1% by 15:00, to close | 337 | 0.0 | 0.0 | 88 | -0.66 | -0.16 |
| prior-day sweep fade, 1 bp cost | IWM | reclaim within 3 bars, target mid-range | 389 | -0.5 | -0.19 | 114 | -0.15 | -0.04 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | IWM | reclaim within 3 bars, target mid-range | 389 | -0.5 | -0.19 | 114 | -0.15 | -0.04 |
| turnaround Tuesday, 1 bp cost | SPY | weak Monday, reclaim of its low | 13 | -2.68 | -0.2 | 2 | 0.0 | 0.0 |
| noise band, 1 bp cost | SLV | 14-day band, half-hourly | 734 | -0.51 | -0.25 | 251 | 2.99 | 0.72 |
| noise band, 1 bp cost | EEM | 14-day band, half-hourly | 734 | -0.29 | -0.25 | 248 | 1.64 | 0.71 |
| overnight drift | QQQ | 3 bps cost | 752 | -0.84 | -0.27 | 252 | 2.82 | 0.48 |
| breakout | SPY | range 15m, target 3.0R, hold to 15:15 | 721 | -0.49 | -0.3 | 252 | -0.35 | -0.12 |
| late-day momentum, 1 bp cost | SPY | move over 1% by 15:00, to close | 196 | 1.22 | 0.34 | 52 | -1.92 | -0.3 |
| breakout | QQQ | range 15m, target 1.5R, hold to 15:15 | 721 | -0.57 | -0.31 | 249 | 1.12 | 0.4 |
| overnight drift | IWM | 3 bps cost | 752 | 0.18 | 0.06 | 252 | -1.88 | -0.31 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | QQQ | reclaim within 3 bars, target mid-range | 366 | -0.76 | -0.33 | 115 | 0.43 | 0.14 |
| breakout + SPY filter | QQQ | range 15m, target 2.0R | 699 | -0.85 | -0.4 | 245 | 1.56 | 0.48 |
| noise band by regime, 1 bp cost | IWM | fade, every day | 734 | 1.8 | 0.79 | 249 | -1.54 | -0.4 |
| prior-day sweep fade, 1 bp cost | QQQ | reclaim within 3 bars, target mid-range | 366 | -0.92 | -0.4 | 115 | 0.43 | 0.14 |
| noise band, 2 bp cost | MSFT | 14-day band, half-hourly | 734 | -0.9 | -0.37 | 248 | -1.65 | -0.41 |
| ATR channel breakout, 1 bp cost | QQQ | 14-day ATR from prior close | 154 | 12.61 | 2.03 | 53 | -8.8 | -0.43 |
| breakout | QQQ | range 15m, target 3.0R, hold 90 | 721 | -0.84 | -0.45 | 249 | 0.5 | 0.16 |
| breakout | QQQ | range 15m, target 2.0R, hold to 15:15 | 721 | -0.96 | -0.46 | 249 | 1.66 | 0.52 |
| breakout | IWM | range 15m, target 3.0R, hold to 15:15 | 687 | -1.18 | -0.47 | 247 | -0.11 | -0.03 |
| relative momentum, 1 bp cost | QQQ/IWM | stronger vs weaker from 10:00 | 747 | -0.54 | -0.47 | 249 | 1.12 | 0.57 |
| breakout | IWM | range 15m, target 2.0R, hold to 15:15 | 687 | -1.19 | -0.52 | 247 | 0.05 | 0.02 |
| prior-day range breakout, 1 bp cost | QQQ | 30m close, mid-bar stop, 2.5R | 562 | -0.32 | -0.17 | 190 | -1.86 | -0.54 |
| overnight drift | SPY | 3 bps cost | 752 | -1.38 | -0.58 | 252 | 0.11 | 0.02 |
| breakout | IWM | range 30m, target 2.0R, hold to 15:15 | 629 | -1.5 | -0.59 | 225 | -2.13 | -0.5 |
| breakout + SPY filter | IWM | range 30m, target 2.0R | 580 | -0.49 | -0.18 | 190 | -2.91 | -0.6 |
| noise band by regime, 1 bp cost | IWM | fade, calm days only | 395 | -1.41 | -0.49 | 120 | -3.32 | -0.6 |
| noise band, 1 bp cost | DIA | 14-day band, half-hourly | 734 | -0.96 | -0.63 | 248 | -1.07 | -0.43 |
| flush below 5-day low, 1 bp cost | QQQ | 3x volume, top-half close | 45 | -0.87 | -0.08 | 23 | -6.94 | -0.64 |
| overnight drift | IWM | 3 bps cost plus 2 bps financing | 752 | -1.82 | -0.58 | 252 | -3.88 | -0.65 |
| noise band, 2 bp cost | AAPL | 14-day band, half-hourly | 736 | -1.7 | -0.65 | 249 | 4.05 | 0.66 |
| VWAP band fade, range days only, 1 bp cost (generous fills, bound only) | QQQ | as above, inside the noise band | 516 | -1.08 | -0.66 | 168 | -0.29 | -0.13 |
| noise band | SPY | 14-day band, half-hourly | 734 | 1.83 | 1.12 | 251 | -1.84 | -0.68 |
| breakout + SPY filter | IWM | range 15m, target 2.0R | 604 | -1.88 | -0.76 | 220 | 0.52 | 0.14 |
| noise band, 2 bp cost | META | 14-day band, half-hourly | 734 | 0.34 | 0.09 | 249 | -4.26 | -0.76 |
| breakout | IWM | range 30m, target 3.0R, hold to 15:15 | 629 | -2.03 | -0.75 | 225 | -3.4 | -0.78 |
| EMA pullback, mid-morning only, 1 bp cost | QQQ | triggers 10:30 to 12:00 | 574 | -1.57 | -0.79 | 201 | -1.66 | -0.48 |
| EMA pullback, mid-morning only, 1 bp cost (generous fills, bound only) | QQQ | triggers 10:30 to 12:00 | 574 | -1.57 | -0.79 | 201 | -1.66 | -0.48 |
| noise band, 1 bp cost | IWM | 14-day band, half-hourly | 734 | -1.75 | -0.85 | 249 | -2.38 | -0.65 |
| breakout | QQQ | range 15m, target 3.0R, hold 60 | 721 | -1.46 | -0.89 | 249 | 1.1 | 0.35 |
| breakout | QQQ | range 15m, target 2.0R, hold 90 | 721 | -1.62 | -0.91 | 249 | 0.85 | 0.31 |
| overnight drift | QQQ | 3 bps cost plus 2 bps financing | 752 | -2.84 | -0.92 | 252 | 0.82 | 0.14 |
| breakout | IWM | range 30m, target 1.5R, hold to 15:15 | 629 | -2.27 | -0.95 | 225 | -1.72 | -0.43 |
| VWAP band fade, range days only, 1 bp cost | QQQ | as above, inside the noise band | 516 | -1.57 | -0.95 | 168 | -0.29 | -0.13 |
| breakout | IWM | range 15m, target 1.5R, hold to 15:15 | 687 | -2.05 | -0.99 | 247 | -1.81 | -0.59 |
| prior-day sweep fade to VWAP, 1 bp cost (generous fills, bound only) | QQQ | reclaim within 3 bars, target VWAP | 226 | -1.56 | -1.0 | 69 | 4.04 | 0.71 |
| noise band by regime, 1 bp cost | IWM | momentum, volatile days only | 272 | -3.42 | -1.01 | 129 | -4.48 | -0.91 |
| noise band by regime, 1 bp cost | IWM | regime switch: momentum when volatile, fade when calm | 667 | -2.23 | -1.02 | 249 | -3.92 | -1.07 |
| VWAP pullback on trend days, 1 bp cost (generous fills, bound only) | QQQ | 9/21 EMA, RSI 50, 2R target | 422 | 0.12 | 0.06 | 144 | -4.39 | -1.1 |
| noise band, 1 bp cost | XLF | 14-day band, half-hourly | 734 | -1.86 | -1.11 | 248 | -1.94 | -0.61 |
| noise band, 2 bp cost | NVDA | 14-day band, half-hourly | 737 | 4.64 | 0.95 | 252 | -8.09 | -1.11 |
| VWAP pullback on trend days, 1 bp cost | QQQ | 9/21 EMA, RSI 50, 2R target | 422 | -0.03 | -0.02 | 144 | -4.42 | -1.11 |
| breakout | QQQ | range 15m, target 1.5R, hold 90 | 721 | -1.87 | -1.12 | 249 | 0.18 | 0.07 |
| MACD with 200-bar trend, 1 bp cost | QQQ | 12/26/9 on 5m bars | 707 | 2.25 | 1.06 | 231 | -3.81 | -1.15 |
| noise band breakout with fixed stop, 1 bp cost | QQQ | 30m close, mid-bar stop, 2.5R | 435 | 6.68 | 2.6 | 134 | -4.28 | -1.2 |
| gap follow, 1 bp cost | SPY | gap over 0.5%, 09:35 to close | 253 | -3.14 | -0.47 | 74 | -22.43 | -1.21 |
| EMA pullback continuation, 1 bp cost | QQQ | 9/20 EMA, 2R target | 727 | 0.39 | 0.19 | 250 | -3.86 | -1.21 |
| EMA pullback continuation, 1 bp cost (generous fills, bound only) | QQQ | 9/20 EMA, 2R target | 727 | 0.46 | 0.22 | 250 | -3.86 | -1.21 |
| noise band, 1 bp cost | XLE | 14-day band, half-hourly | 734 | -1.64 | -0.75 | 248 | -4.5 | -1.22 |
| VWAP band fade, 1 bp cost (generous fills, bound only) | QQQ | 2 dev tag then reclaim, target VWAP | 650 | -1.99 | -1.23 | 212 | 2.72 | 0.97 |
| breakout | SPY | range 15m, target 2.0R, hold to 15:15 | 721 | -1.79 | -1.24 | 252 | 0.47 | 0.2 |
| breakout + SPY filter | QQQ | range 30m, target 2.0R | 657 | -0.55 | -0.23 | 229 | -4.67 | -1.32 |
| breakout | QQQ | range 30m, target 2.0R, hold to 15:15 | 665 | -0.57 | -0.24 | 229 | -4.67 | -1.32 |
| gap follow, 1 bp cost | IWM | gap over 0.5%, 09:35 to close | 354 | -4.43 | -0.67 | 118 | -17.59 | -1.32 |
| breakout | QQQ | range 15m, target 2.0R, hold 60 | 721 | -2.12 | -1.35 | 249 | 0.51 | 0.19 |
| breakout | IWM | range 15m, target 2.0R, hold 90 | 687 | -2.68 | -1.35 | 247 | 0.57 | 0.19 |
| prior-day sweep fade to VWAP, 1 bp cost | QQQ | reclaim within 3 bars, target VWAP | 226 | -2.14 | -1.37 | 69 | 4.04 | 0.71 |
| breakout | IWM | range 15m, target 3.0R, hold 90 | 687 | -2.88 | -1.41 | 247 | -0.01 | -0.0 |
| prior-day sweep fade, 1 bp cost | SPY | reclaim within 3 bars, target mid-range | 346 | -2.3 | -1.41 | 116 | -1.65 | -0.54 |
| prior-day sweep fade, 1 bp cost (generous fills, bound only) | SPY | reclaim within 3 bars, target mid-range | 346 | -2.3 | -1.41 | 116 | -1.65 | -0.54 |
| overnight drift | SPY | 3 bps cost plus 2 bps financing | 752 | -3.38 | -1.43 | 252 | -1.89 | -0.41 |
| breakout | QQQ | range 30m, target 3.0R, hold 60 | 665 | -2.39 | -1.46 | 229 | -3.95 | -1.36 |
| EMA pullback, mid-morning only, 1 bp cost | SPY | triggers 10:30 to 12:00 | 570 | -2.1 | -1.46 | 192 | 0.29 | 0.11 |
| EMA pullback, mid-morning only, 1 bp cost (generous fills, bound only) | SPY | triggers 10:30 to 12:00 | 570 | -2.1 | -1.46 | 192 | 0.29 | 0.11 |
| breakout | SPY | range 30m, target 1.5R, hold to 15:15 | 677 | -2.18 | -1.47 | 243 | -3.59 | -1.45 |
| VWAP band fade, 1 bp cost | QQQ | 2 dev tag then reclaim, target VWAP | 650 | -2.37 | -1.47 | 212 | 1.95 | 0.65 |
| breakout | QQQ | range 15m, target 1.5R, hold 60 | 721 | -2.25 | -1.49 | 249 | 0.01 | 0.0 |
| flush below 5-day low, 1 bp cost | IWM | 3x volume, top-half close | 74 | -8.05 | -1.58 | 23 | 5.87 | 0.34 |
| gap follow, 1 bp cost | QQQ | gap over 0.5%, 09:35 to close | 334 | 2.02 | 0.28 | 103 | -19.44 | -1.6 |
| breakout | QQQ | range 30m, target 1.5R, hold 90 | 665 | -2.83 | -1.62 | 229 | -4.11 | -1.54 |
| prior-day sweep fade to VWAP, 1 bp cost (generous fills, bound only) | SPY | reclaim within 3 bars, target VWAP | 254 | -0.09 | -0.08 | 79 | -4.9 | -1.64 |
| breakout | QQQ | range 30m, target 2.0R, hold 90 | 665 | -2.96 | -1.65 | 229 | -4.42 | -1.63 |
| breakout | IWM | range 15m, target 1.5R, hold 90 | 687 | -3.1 | -1.66 | 247 | -0.25 | -0.09 |
| prior-day sweep fade to VWAP, 1 bp cost | SPY | reclaim within 3 bars, target VWAP | 254 | -0.68 | -0.59 | 79 | -5.05 | -1.69 |
| breakout | QQQ | range 30m, target 2.0R, hold 60 | 665 | -2.84 | -1.77 | 229 | -3.51 | -1.22 |
| breakout | QQQ | range 30m, target 1.5R, hold to 15:15 | 665 | -0.41 | -0.19 | 229 | -5.93 | -1.78 |
| VWAP pullback on trend days, 1 bp cost (generous fills, bound only) | SPY | 9/21 EMA, RSI 50, 2R target | 459 | -2.25 | -1.79 | 137 | 3.46 | 0.86 |
| breakout | SPY | range 30m, target 2.0R, hold to 15:15 | 677 | -1.11 | -0.68 | 243 | -4.7 | -1.81 |
| noise band | IWM | 14-day band, half-hourly | 734 | -3.8 | -1.83 | 249 | -4.29 | -1.17 |
| breakout | QQQ | range 30m, target 1.5R, hold 60 | 665 | -2.89 | -1.84 | 229 | -4.18 | -1.5 |
| noise band, 1 bp cost | USO | 14-day band, half-hourly | 734 | -5.03 | -1.87 | 248 | -5.88 | -1.31 |
| VWAP pullback on trend days, 1 bp cost | SPY | 9/21 EMA, RSI 50, 2R target | 459 | -2.43 | -1.95 | 137 | 3.36 | 0.84 |
| breakout | SPY | range 30m, target 3.0R, hold to 15:15 | 677 | 0.39 | 0.21 | 243 | -5.38 | -1.97 |
| breakout | SPY | range 30m, target 3.0R, hold 90 | 677 | -2.42 | -1.85 | 243 | -4.02 | -1.97 |
| breakout | QQQ | range 30m, target 3.0R, hold to 15:15 | 665 | 0.69 | 0.27 | 229 | -7.05 | -1.98 |
| noise band, 2 bp cost | AMZN | 14-day band, half-hourly | 737 | 1.62 | 0.52 | 250 | -9.36 | -2.02 |
| noise band by regime, 1 bp cost | SPY | regime switch: momentum when volatile, fade when calm | 667 | -3.73 | -2.17 | 251 | -0.27 | -0.1 |
| breakout | SPY | range 30m, target 3.0R, hold 60 | 677 | -2.5 | -2.18 | 243 | -2.6 | -1.15 |
| breakout | IWM | range 30m, target 3.0R, hold 90 | 629 | -4.48 | -2.19 | 225 | -2.05 | -0.62 |
| breakout | IWM | range 15m, target 2.0R, hold 60 | 687 | -3.93 | -2.2 | 247 | -1.26 | -0.47 |
| breakout | QQQ | range 30m, target 3.0R, hold 90 | 665 | -2.33 | -1.25 | 229 | -6.0 | -2.24 |
| noise band, 1 bp cost | TLT | 14-day band, half-hourly | 734 | 0.94 | 0.72 | 248 | -3.75 | -2.24 |
| breakout | SPY | range 15m, target 1.5R, hold to 15:15 | 721 | -2.94 | -2.3 | 252 | 0.22 | 0.11 |
| breakout | SPY | range 30m, target 2.0R, hold 90 | 677 | -2.88 | -2.32 | 243 | -3.28 | -1.57 |
| breakout | IWM | range 30m, target 2.0R, hold 90 | 629 | -4.65 | -2.34 | 225 | -0.97 | -0.29 |
| breakout | IWM | range 30m, target 1.5R, hold 90 | 629 | -4.56 | -2.35 | 225 | -0.65 | -0.2 |
| breakout | SPY | range 30m, target 2.0R, hold 60 | 677 | -2.63 | -2.36 | 243 | -2.09 | -0.9 |
| breakout | IWM | range 15m, target 3.0R, hold 60 | 687 | -4.31 | -2.39 | 247 | -2.2 | -0.78 |
| breakout | IWM | range 15m, target 1.5R, hold 60 | 687 | -4.24 | -2.48 | 247 | -1.56 | -0.61 |
| flush below 5-day low, 1 bp cost | SPY | 3x volume, top-half close | 47 | 0.76 | 0.12 | 25 | -15.71 | -2.5 |
| breakout | SPY | range 15m, target 3.0R, hold 90 | 721 | -3.22 | -2.52 | 252 | 0.24 | 0.1 |
| breakout | IWM | range 30m, target 2.0R, hold 60 | 629 | -4.82 | -2.66 | 225 | -1.53 | -0.43 |
| breakout | SPY | range 30m, target 1.5R, hold 60 | 677 | -2.92 | -2.67 | 243 | -2.36 | -1.05 |
| breakout | IWM | range 30m, target 3.0R, hold 60 | 629 | -4.95 | -2.73 | 225 | -2.84 | -0.83 |
| breakout | IWM | range 30m, target 1.5R, hold 60 | 629 | -4.89 | -2.75 | 225 | -1.39 | -0.4 |
| noise band by regime, 1 bp cost | QQQ | regime switch: momentum when volatile, fade when calm | 668 | -6.07 | -2.78 | 250 | 4.99 | 1.13 |
| last half hour | QQQ | threshold 0.2% | 580 | -3.96 | -2.87 | 193 | -5.42 | -2.34 |
| short RSI dip-buy, 1 bp cost | SPY | RSI 2/3/5 below 10/20/30 | 703 | -3.47 | -2.94 | 236 | -3.61 | -1.49 |
| breakout | SPY | range 30m, target 1.5R, hold 90 | 677 | -3.46 | -2.95 | 243 | -2.98 | -1.46 |
| last half hour | SPY | threshold 0.0% | 747 | -3.07 | -2.99 | 250 | -3.23 | -2.04 |
| breakout | SPY | range 15m, target 3.0R, hold 60 | 721 | -3.52 | -3.07 | 252 | 0.22 | 0.09 |
| last half hour | SPY | threshold 0.2% | 507 | -3.91 | -3.12 | 162 | -5.65 | -2.58 |
| breakout | SPY | range 15m, target 2.0R, hold 90 | 721 | -3.74 | -3.16 | 252 | 0.55 | 0.26 |
| noise band by regime, 1 bp cost | SPY | fade, calm days only | 423 | -7.01 | -3.45 | 115 | -1.24 | -0.36 |
| breakout | SPY | range 15m, target 1.5R, hold 90 | 721 | -3.97 | -3.6 | 252 | -0.33 | -0.17 |
| short RSI dip-buy, 1 bp cost | QQQ | RSI 2/3/5 below 10/20/30 | 700 | -5.54 | -3.62 | 237 | -3.9 | -1.36 |
| breakout | SPY | range 15m, target 2.0R, hold 60 | 721 | -3.98 | -3.68 | 252 | 0.16 | 0.08 |
| noise band by regime, 1 bp cost | QQQ | fade, calm days only | 439 | -9.68 | -3.71 | 125 | 0.56 | 0.13 |
| last half hour | QQQ | threshold 0.0% | 747 | -4.51 | -3.77 | 250 | -4.45 | -2.34 |
| breakout | SPY | range 15m, target 1.5R, hold 60 | 721 | -4.06 | -3.97 | 252 | -0.6 | -0.33 |
| VWAP band fade, range days only, 1 bp cost (generous fills, bound only) | SPY | as above, inside the noise band | 549 | -4.5 | -4.09 | 183 | -3.54 | -1.96 |
| last half hour | IWM | threshold 0.2% | 642 | -5.25 | -4.33 | 206 | -3.46 | -1.87 |
| VWAP band fade, range days only, 1 bp cost | SPY | as above, inside the noise band | 549 | -4.8 | -4.37 | 183 | -4.44 | -2.64 |
| last half hour | IWM | threshold 0.0% | 745 | -4.97 | -4.43 | 249 | -3.55 | -2.13 |
| VWAP band fade, 1 bp cost (generous fills, bound only) | SPY | 2 dev tag then reclaim, target VWAP | 695 | -5.17 | -4.96 | 220 | -3.07 | -1.39 |
| VWAP band fade, 1 bp cost | SPY | 2 dev tag then reclaim, target VWAP | 695 | -5.41 | -5.21 | 220 | -3.82 | -1.61 |

## Breakout expressed as one long option (all symbols)

| params | dev n | dev $/contract | dev % of premium | val n | val $/contract | val % of premium | avg premium $ |
|---|---|---|---|---|---|---|---|
| hold to 15:15, 0 days to expiry, at the money | 2129 | -23.86 | -13.09 | 748 | -24.96 | -10.76 | 182.0 |
| hold to 15:15, 0 days to expiry, 2% in the money | 2129 | -18.71 | -2.64 | 748 | -15.63 | -1.63 | 710.0 |
| hold to 15:15, 5 days to expiry, at the money | 2129 | -18.1 | -3.91 | 748 | -16.61 | -2.81 | 463.0 |
| hold to 15:15, 5 days to expiry, 2% in the money | 2129 | -24.26 | -2.71 | 748 | -22.98 | -1.94 | 896.0 |
| hold to 15:15, 10 days to expiry, at the money | 2129 | -19.93 | -3.17 | 748 | -18.99 | -2.36 | 628.0 |
| hold to 15:15, 10 days to expiry, 2% in the money | 2129 | -26.6 | -2.56 | 748 | -26.39 | -1.93 | 1039.0 |
| hold 60, 0 days to expiry, at the money | 2129 | -14.08 | -7.72 | 748 | -8.72 | -3.76 | 182.0 |
| hold 60, 0 days to expiry, 2% in the money | 2129 | -21.76 | -3.06 | 748 | -15.35 | -1.6 | 710.0 |
| hold 60, 5 days to expiry, at the money | 2129 | -17.0 | -3.67 | 748 | -13.01 | -2.2 | 463.0 |
| hold 60, 5 days to expiry, 2% in the money | 2129 | -25.08 | -2.8 | 748 | -21.31 | -1.8 | 896.0 |
| hold 60, 10 days to expiry, at the money | 2129 | -19.86 | -3.16 | 748 | -16.82 | -2.09 | 628.0 |
| hold 60, 10 days to expiry, 2% in the money | 2129 | -27.71 | -2.67 | 748 | -25.31 | -1.85 | 1039.0 |
| hold 90, 0 days to expiry, at the money | 2129 | -15.04 | -8.25 | 748 | -10.54 | -4.54 | 182.0 |
| hold 90, 0 days to expiry, 2% in the money | 2129 | -20.97 | -2.95 | 748 | -14.11 | -1.47 | 710.0 |
| hold 90, 5 days to expiry, at the money | 2129 | -16.92 | -3.66 | 748 | -12.87 | -2.18 | 463.0 |
| hold 90, 5 days to expiry, 2% in the money | 2129 | -24.66 | -2.75 | 748 | -20.51 | -1.73 | 896.0 |
| hold 90, 10 days to expiry, at the money | 2129 | -19.63 | -3.12 | 748 | -16.39 | -2.04 | 628.0 |
| hold 90, 10 days to expiry, 2% in the money | 2129 | -27.26 | -2.62 | 748 | -24.46 | -1.79 | 1039.0 |
