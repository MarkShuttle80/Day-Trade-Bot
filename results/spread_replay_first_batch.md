# Option-selling bots replayed on real option prices

{"run": "2026-12-30 11:12 UTC", "first_day": "2024-02-05", "lockbox_from": "2025-12-29", "api_calls": 1404, "errors": [], "slippage_per_leg": {"base": 0.01, "stress": 0.02}}

Per contract, after commission. Base case assumes 1 cent of slippage per leg each way, stress case 2 cents.

| Bot | Case | Trades | Win rate | Avg USD | Total USD | t | Worst USD | Max drawdown USD | Develop avg | Validate avg | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| spread-put-spy | base | 323 | 0.598 | -8.22 | -2654.0 | -5.7 | -94.0 | 2641.0 | -8.32 | -7.75 | no |
| spread-put-spy | stress | 299 | 0.472 | -11.63 | -3477.0 | -7.71 | -96.0 | 3447.0 | -10.97 | -14.56 | no |
| spread-put-spy | days 476, priced 474, skipped {'no option prices': 2} | | | | | | | | | | |
| spread-condor-qqq | base | 460 | 0.509 | -13.82 | -6357.0 | -6.94 | -126.0 | 6333.0 | -12.08 | -19.42 | no |
| spread-condor-qqq | stress | 445 | 0.38 | -22.3 | -9925.0 | -11.05 | -130.0 | 9866.0 | -19.2 | -32.87 | no |
| spread-condor-qqq | days 476, priced 469, skipped {'no option prices': 7} | | | | | | | | | | |
| spread-trend-iwm | base | 202 | 0.569 | -7.03 | -1420.0 | -5.63 | -61.0 | 1412.0 | -6.77 | -8.19 | no |
| spread-trend-iwm | stress | 170 | 0.329 | -11.15 | -1895.0 | -8.19 | -60.0 | 1890.0 | -10.99 | -11.84 | no |
| spread-trend-iwm | days 476, priced 430, skipped {'no option prices': 22, 'no breakout': 22, 'short session': 2} | | | | | | | | | | |
