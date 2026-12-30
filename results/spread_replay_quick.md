# Option-selling bots replayed on real option prices

{"run": "2026-12-30 11:02 UTC", "first_day": "2024-02-05", "lockbox_from": "2025-12-29", "api_calls": 29, "errors": [], "slippage_per_leg": {"base": 0.01, "stress": 0.02}}

Per contract, after commission. Base case assumes 1 cent of slippage per leg each way, stress case 2 cents.

| Bot | Case | Trades | Win rate | Avg USD | Total USD | t | Worst USD | Max drawdown USD | Develop avg | Validate avg | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| spread-put-spy | base | 6 | 0.333 | -27.33 | -164.0 | -2.58 | -52.0 | 123.0 | -27.33 | None | no |
| spread-put-spy | stress | 6 | 0.333 | -30.0 | -180.0 | -2.82 | -56.0 | 130.0 | -30.0 | None | no |
| spread-put-spy | days 10, priced 10, skipped {} | | | | | | | | | | |
| spread-condor-qqq | base | 9 | 0.556 | -12.22 | -110.0 | -0.88 | -84.0 | 83.0 | -14.86 | None | no |
| spread-condor-qqq | stress | 8 | 0.375 | -29.5 | -236.0 | -2.05 | -91.0 | 162.0 | -32.57 | None | no |
| spread-condor-qqq | days 10, priced 10, skipped {} | | | | | | | | | | |
| spread-trend-iwm | base | 2 | None | None | None | None | None | None | None | None | no |
| spread-trend-iwm | stress | 1 | None | None | None | None | None | None | None | None | no |
| spread-trend-iwm | days 10, priced 9, skipped {'short session': 1} | | | | | | | | | | |
