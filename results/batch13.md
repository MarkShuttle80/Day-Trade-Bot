# Thirteenth batch

Average basis points per day traded, after costs. The lock-box is not read.

{"lockbox_from": "2025-12-29", "auctions": 310, "report_days": 443, "data": {"TLT": ["2016-01-04", "2025-12-26", 2511], "USO": ["2016-01-04", "2025-12-26", 2511], "QQQ": ["2021-12-01", "2025-12-26", 1022], "SPY": ["2021-12-01", "2025-12-26", 1022]}}

| Rule | Develop | Validate | Before costs, all | Clears |
|---|---|---|---|---|
| 1. Treasury auction days, TLT | +9.8 (t 2.54, 201 days, 402 trades) | +6.7 (t 1.23, 108 days, 216 trades) | +10.7 | yes |
| control: every other day | -5.0 (t -3.60, 1542 days, 3084 trades) | -2.3 (t -0.97, 633 days, 1266 trades) | -2.2 | not an attempt |
| part: short before the auction | +6.4 (t 1.92, 201 days, 201 trades) | +2.6 (t 0.61, 108 days, 108 trades) | +6.1 | not an attempt |
| part: long after the auction | +3.4 (t 1.27, 201 days, 201 trades) | +4.1 (t 1.12, 108 days, 108 trades) | +4.6 | not an attempt |
| 2. Month-end duration buying, TLT | +8.5 (t 2.49, 249 days, 249 trades) | +4.2 (t 0.75, 103 days, 103 trades) | +8.2 | no |
| control: every other day | -2.2 (t -1.44, 1494 days, 1494 trades) | -0.8 (t -0.34, 638 days, 638 trades) | -0.8 | not an attempt |
| 3. Oil inventory report fade, USO | +9.1 (t 1.32, 171 days, 171 trades) | -3.4 (t -0.40, 46 days, 46 trades) | +8.4 | no |
| control: same rule, days with no report | -8.8 (t -1.41, 200 days, 200 trades) | -16.9 (t -3.01, 64 days, 64 trades) | -8.7 | not an attempt |
| 4. EMA and VWAP cross, QQQ | +0.5 (t 0.13, 676 days, 2063 trades) | -7.7 (t -1.07, 210 days, 665 trades) | +1.6 | no |
| 4. EMA and VWAP cross, SPY | +0.9 (t 0.33, 679 days, 2107 trades) | +0.2 (t 0.04, 214 days, 644 trades) | +3.8 | no |

## By year

- 1. Treasury auction days, TLT: 2016: +16.6, 2017: +1.5, 2018: +3.4, 2019: +36.0, 2020: +1.3, 2021: +16.5, 2022: -2.8, 2023: +17.6, 2024: +3.5, 2025: -0.9
- control: every other day: 2016: -6.8, 2017: -3.3, 2018: -1.1, 2019: -6.0, 2020: -10.0, 2021: -5.6, 2022: -2.1, 2023: -0.2, 2024: -1.4, 2025: -5.3
- part: short before the auction: 2016: +14.0, 2017: -1.5, 2018: +1.0, 2019: +31.0, 2020: -0.7, 2021: +8.1, 2022: -2.3, 2023: +8.7, 2024: -0.2, 2025: -0.6
- part: long after the auction: 2016: +2.6, 2017: +3.0, 2018: +2.4, 2019: +5.1, 2020: +2.0, 2021: +8.4, 2022: -0.4, 2023: +8.9, 2024: +3.8, 2025: -0.3
- 2. Month-end duration buying, TLT: 2016: +24.3, 2017: +13.8, 2018: +1.8, 2019: +16.1, 2020: -6.9, 2021: +12.6, 2022: -2.4, 2023: +11.4, 2024: -8.3, 2025: +9.7
- control: every other day: 2016: -6.3, 2017: +3.8, 2018: -2.8, 2019: -1.4, 2020: -0.6, 2021: +0.3, 2022: -8.5, 2023: -1.2, 2024: +0.2, 2025: -1.4
- 3. Oil inventory report fade, USO: 2016: +21.3, 2017: +0.9, 2018: +1.5, 2019: -19.4, 2020: +42.4, 2021: +5.9, 2022: +5.5, 2023: -18.2, 2024: -10.2, 2025: +26.4
- control: same rule, days with no report: 2016: -7.3, 2017: -12.3, 2018: -1.8, 2019: -10.4, 2020: -17.9, 2021: -18.5, 2022: -0.2, 2023: -20.2, 2024: -18.8, 2025: -6.4
- 4. EMA and VWAP cross, QQQ: 2021: +7.9, 2022: -1.5, 2023: -0.7, 2024: +3.5, 2025: -7.9
- 4. EMA and VWAP cross, SPY: 2021: +10.6, 2022: +1.3, 2023: +0.8, 2024: +0.4, 2025: +0.3
