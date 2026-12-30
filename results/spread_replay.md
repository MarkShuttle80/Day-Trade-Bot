# Option-selling bots replayed on real option prices

{"run": "2026-12-30 11:54 UTC", "first_day": "2024-02-05", "lockbox_from": "2025-12-29", "api_calls": 5616, "errors": [], "slippage_per_leg": {"base": 0.01, "stress": 0.02}}

Per contract, after commission. Base case assumes 1 cent of slippage per leg each way, stress case 2 cents.

| Bot and design | Case | Trades | Win rate | Avg USD | Total USD | t | Worst USD | Max drawdown USD | Develop avg | Validate avg | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| spread-put-spy | as built | base | 323 | 0.598 | -8.22 | -2654.0 | -5.7 | -94.0 | 2641.0 | -8.32 | -7.75 | no |
| spread-put-spy | as built | stress | 299 | 0.472 | -11.63 | -3477.0 | -7.71 | -96.0 | 3447.0 | -10.97 | -14.56 | no |
| spread-put-spy | hold to 15:15 | base | 323 | 0.728 | -8.49 | -2742.0 | -2.85 | -199.0 | 2794.0 | -7.81 | -11.51 | no |
| spread-put-spy | hold to 15:15 | stress | 299 | 0.686 | -12.56 | -3756.0 | -3.95 | -201.0 | 3783.0 | -11.83 | -15.8 | no |
| spread-put-spy | closer 0.25% | base | 452 | 0.626 | -8.96 | -4048.0 | -5.81 | -116.0 | 4171.0 | -8.26 | -11.17 | no |
| spread-put-spy | closer 0.25% | stress | 438 | 0.527 | -13.01 | -5697.0 | -8.37 | -105.0 | 5689.0 | -12.1 | -15.9 | no |
| spread-put-spy | closer and hold | base | 452 | 0.708 | -5.92 | -2677.0 | -2.25 | -194.0 | 2935.0 | -5.31 | -7.86 | no |
| spread-put-spy | closer and hold | stress | 438 | 0.674 | -9.87 | -4325.0 | -3.65 | -196.0 | 4486.0 | -9.15 | -12.18 | no |
| spread-condor-qqq | as built | base | 460 | 0.509 | -13.82 | -6357.0 | -6.94 | -126.0 | 6333.0 | -12.08 | -19.42 | no |
| spread-condor-qqq | as built | stress | 445 | 0.38 | -22.3 | -9925.0 | -11.05 | -130.0 | 9866.0 | -19.2 | -32.87 | no |
| spread-condor-qqq | hold to 15:15 | base | 460 | 0.565 | -13.78 | -6339.0 | -5.01 | -196.0 | 6542.0 | -11.17 | -22.19 | no |
| spread-condor-qqq | hold to 15:15 | stress | 445 | 0.474 | -21.67 | -9644.0 | -7.67 | -204.0 | 9733.0 | -18.88 | -31.19 | no |
| spread-condor-qqq | closer 0.25% | base | 472 | 0.54 | -14.83 | -7001.0 | -6.05 | -122.0 | 7157.0 | -14.31 | -16.38 | no |
| spread-condor-qqq | closer 0.25% | stress | 471 | 0.49 | -22.81 | -10745.0 | -9.38 | -128.0 | 10793.0 | -21.99 | -25.27 | no |
| spread-condor-qqq | closer and hold | base | 472 | 0.496 | -13.95 | -6586.0 | -4.85 | -189.0 | 6937.0 | -12.01 | -19.71 | no |
| spread-condor-qqq | closer and hold | stress | 471 | 0.465 | -21.82 | -10279.0 | -7.6 | -193.0 | 10456.0 | -19.85 | -27.73 | no |
| spread-trend-iwm | as built | base | 202 | 0.569 | -7.03 | -1420.0 | -5.63 | -61.0 | 1412.0 | -6.77 | -8.19 | no |
| spread-trend-iwm | as built | stress | 170 | 0.329 | -11.15 | -1895.0 | -8.19 | -60.0 | 1890.0 | -10.99 | -11.84 | no |
| spread-trend-iwm | hold to 15:15 | base | 202 | 0.653 | -7.53 | -1522.0 | -3.4 | -102.0 | 1517.0 | -6.78 | -10.92 | no |
| spread-trend-iwm | hold to 15:15 | stress | 170 | 0.618 | -11.3 | -1921.0 | -4.53 | -104.0 | 1868.0 | -10.26 | -15.78 | no |
| spread-trend-iwm | closer 0.25% | base | 337 | 0.564 | -7.79 | -2625.0 | -7.42 | -67.0 | 2653.0 | -7.84 | -7.62 | no |
| spread-trend-iwm | closer 0.25% | stress | 304 | 0.382 | -12.17 | -3699.0 | -11.11 | -55.0 | 3714.0 | -12.63 | -10.81 | no |
| spread-trend-iwm | closer and hold | base | 337 | 0.635 | -6.85 | -2310.0 | -3.86 | -102.0 | 2364.0 | -6.41 | -8.24 | no |
| spread-trend-iwm | closer and hold | stress | 304 | 0.595 | -10.68 | -3248.0 | -5.59 | -102.0 | 3316.0 | -10.11 | -12.36 | no |
