# Audit for 2026-12-30

Read-only check of the Alpaca paper account against the bots' own log.

**Result: 1 item(s) to look at.** 9 orders, 13 filled legs, 2 logged trades. Open positions now: 0. Account equity USD 100,553.46.

## Reconciliation by underlying

| Underlying | Filled quantity | Logged (in and out) | Verdict |
|---|---|---|---|
| IWM | 10 | 10 | matches |
| QQQ | 28 | 8 | quantities differ |

## Every order

| Sent | Filled | Symbol | Side | Qty | Filled qty | Price | Status | Type |
|---|---|---|---|---|---|---|---|---|
| 09:55:13 | 09:55:30 | IWM261230P00265000 | buy | 5 | 5 | 0.31 | filled | limit |
| 10:00:05 | 10:00:05 | QQQ261230C00681000 | sell | 1 | 1 | 0.2 | filled | limit |
| 10:00:05 | 10:00:05 | QQQ261230C00683000 | buy | 1 | 1 | 0.09 | filled | limit |
| 10:00:05 | 10:00:05 | QQQ261230P00671000 | buy | 1 | 1 | 0.13 | filled | limit |
| 10:00:05 | 10:00:05 | QQQ261230P00673000 | sell | 1 | 1 | 0.26 | filled | limit |
| 10:07:10 |  | QQQ261230C00681000 | buy | 1 | 0 |  | canceled | limit |
| 10:07:10 |  | QQQ261230C00683000 | sell | 1 | 0 |  | canceled | limit |
| 10:07:10 |  | QQQ261230P00671000 | sell | 1 | 0 |  | canceled | limit |
| 10:07:10 |  | QQQ261230P00673000 | buy | 1 | 0 |  | canceled | limit |
| 10:07:42 | 10:07:42 | QQQ261230C00681000 | buy | 1 | 1 | 0.12 | filled | limit |
| 10:07:42 | 10:07:42 | QQQ261230C00683000 | sell | 1 | 1 | 0.04 | filled | limit |
| 10:07:42 | 10:07:42 | QQQ261230P00671000 | sell | 1 | 1 | 0.16 | filled | limit |
| 10:07:42 | 10:07:42 | QQQ261230P00673000 | buy | 1 | 1 | 0.35 | filled | limit |
| 11:05:51 |  | IWM261230P00265000 | sell | 5 | 0 |  | canceled | limit |
| 11:06:12 | 11:06:12 | IWM261230P00265000 | sell | 5 | 5 | 1.41 | filled | market |
| 14:00:20 | 14:00:23 | QQQ | sell | 5 | 5 | 667.896 | filled | market |
| 15:00:20 | 15:00:21 | QQQ | sell | 5 | 5 | 667.286 | filled | market |
| 15:00:53 | 15:00:54 | QQQ | buy | 10 | 10 | 666.9 | filled | market |
