# Audit for 2026-12-31

Read-only check of the Alpaca paper account against the bots' own log.

**Result: 2 item(s) to look at.** 14 orders, 20 filled legs, 6 logged trades. Open positions now: 0. Account equity USD 100,566.85.

## Reconciliation by underlying

| Underlying | Filled quantity | Logged (in and out) | Verdict |
|---|---|---|---|
| QQQ | 38 | 30 | quantities differ |
| SPY | 14 | 10 | quantities differ |

## Every order

| Sent | Filled | Symbol | Side | Qty | Filled qty | Price | Status | Type |
|---|---|---|---|---|---|---|---|---|
| 10:40:43 | 10:40:46 | QQQ | sell | 5 | 5 | 661.59 | filled | market |
| 10:45:20 | 10:45:20 | SPY | sell | 5 | 5 | 723.12 | filled | market |
| 11:53:32 | 11:53:32 | QQQ261231C00663000 | sell | 1 | 1 | 0.36 | filled | limit |
| 11:53:32 | 11:53:32 | QQQ261231C00665000 | buy | 1 | 1 | 0.16 | filled | limit |
| 11:53:32 | 11:53:32 | QQQ261231P00654000 | buy | 1 | 1 | 0.3 | filled | limit |
| 11:53:32 | 11:53:32 | QQQ261231P00656000 | sell | 1 | 1 | 0.58 | filled | limit |
| 11:53:32 | 11:53:32 | SPY261231P00715000 | buy | 1 | 1 | 0.18 | filled | limit |
| 11:53:32 | 11:53:32 | SPY261231P00717000 | sell | 1 | 1 | 0.34 | filled | limit |
| 11:56:37 |  | SPY261231P00715000 | sell | 1 | 0 |  | canceled | limit |
| 11:56:37 |  | SPY261231P00717000 | buy | 1 | 0 |  | canceled | limit |
| 11:57:10 | 11:57:10 | SPY261231P00715000 | sell | 1 | 1 | 0.14 | filled | limit |
| 11:57:10 | 11:57:10 | SPY261231P00717000 | buy | 1 | 1 | 0.29 | filled | limit |
| 13:06:20 |  | QQQ261231C00663000 | buy | 1 | 0 |  | canceled | limit |
| 13:06:20 |  | QQQ261231C00665000 | sell | 1 | 0 |  | canceled | limit |
| 13:06:20 |  | QQQ261231P00654000 | sell | 1 | 0 |  | canceled | limit |
| 13:06:20 |  | QQQ261231P00656000 | buy | 1 | 0 |  | canceled | limit |
| 13:06:52 | 13:06:52 | QQQ261231C00663000 | buy | 1 | 1 | 0.2 | filled | limit |
| 13:06:52 | 13:06:52 | QQQ261231C00665000 | sell | 1 | 1 | 0.08 | filled | limit |
| 13:06:52 | 13:06:52 | QQQ261231P00654000 | sell | 1 | 1 | 0.21 | filled | limit |
| 13:06:52 | 13:06:52 | QQQ261231P00656000 | buy | 1 | 1 | 0.49 | filled | limit |
| 15:00:20 | 15:00:22 | QQQ | sell | 5 | 5 | 661.314 | filled | market |
| 15:00:20 | 15:00:22 | QQQ | sell | 5 | 5 | 661.318 | filled | market |
| 15:30:21 | 15:30:30 | QQQ | buy | 5 | 5 | 662.43 | filled | market |
| 15:50:00 | 15:50:03 | QQQ | buy | 5 | 5 | 661.13 | filled | market |
| 15:50:00 | 15:50:01 | SPY | buy | 5 | 5 | 722.01 | filled | market |
| 15:50:31 | 15:50:35 | QQQ | buy | 5 | 5 | 660.73 | filled | market |

## Fill quality (share orders)

**Average slip +0.52 bps a fill over 10 fills, so about +1.04 bps a round trip. The rules were tested at 1 bp a round trip (2 bp for Volt).** Positive means the fill was worse than expected.

| Elf | Fills | Average slip (bps) | Worst (bps) |
|---|---|---|---|
| Dusk | 2 | -0.89 | -0.45 |
| Nimble | 2 | +18.73 | +42.59 |
| Dash | 3 | -7.52 | -2.03 |
| Bell | 3 | -2.63 | -0.14 |

| Time | Elf | Order | Expected | Paid | Slip (bps) |
|---|---|---|---|---|---|
| 10:40:43 | Nimble | entry -5 QQQ | 664.42 | 661.59 | +42.59 |
| 10:45:21 | Bell | entry -5 SPY | 723.11 | 723.12 | -0.14 |
| 15:00:20 | Dusk | entry -5 QQQ | 661.23 | 661.318 | -1.33 |
| 15:00:23 | Dash | entry -5 QQQ | 661.18 | 661.314 | -2.03 |
| 15:30:20 | Nimble | exit 5 QQQ | 662.77 | 662.43 | -5.13 |
| 15:50:02 | Bell | close 3 SPY | 722.29 | 722.01 | -3.88 |
| 15:50:03 | Dash | close 3 QQQ | 661.81 | 661.13 | -10.27 |
| 15:50:02 | Bell | close 2 SPY | 722.29 | 722.01 | -3.88 |
| 15:50:03 | Dash | close 2 QQQ | 661.81 | 661.13 | -10.27 |
| 15:50:20 | Dusk | exit 5 QQQ | 660.76 | 660.73 | -0.45 |
