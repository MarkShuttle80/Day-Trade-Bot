"""Twenty-eighth research batch, 2 January 2027: looking for a third idea on the long daily history.

The desk has two ideas, trend inside the day and the bounce over days. These are four others, on SPY from 1993 and
QQQ from 1999, develop before 2016 at 5 bp a round trip, validate 2016 to 28 December 2025 at 1 bp (batch24.judge).
Declared in research/log.md before running; nothing from 29 December 2025 on is kept.

  W  breakout over weeks: buy a close at a 50-day high, sell a close at a 25-day low. Reason: large investors build
     positions slowly, so a new high tends to be followed by more buying. Because it only ever holds the fund, the
     fair yardstick is what it makes ABOVE the fund's own rise over the same sessions, not the raw figure.
  G  the opening gap, a day trade: the fund opens away from yesterday's close by at least its usual gap.
     Gd: opens down, buy the open, sell the close.   Gu: opens up, buy the open, sell the close.
  D  turnaround Tuesday: Monday closes lower than Friday; buy Monday's close, sell Tuesday's close. Reason: weekend
     worry is sold on Monday and bought back.
  N  the night premium on the long history: buy every close, sell the next open (batch 22 found it positive since
     2016 but short of the bar). The 5 bp charged before 2016 is most of what a night earns, so expect a fail.

    python -u batch28.py --out results
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from batch24 import LOCKBOX_START, judge
from decades import fetch

LOOK = 20


def breakout(d, up=50, down=25):
    c, days = d["close"].values, list(d.index)
    hi = d["close"].rolling(up).max().values
    lo = d["close"].rolling(down).min().values
    rows, i = [], up
    while i < len(c) - 1:
        if c[i] >= hi[i]:
            j = i + 1
            while j < len(c) - 1 and c[j] > lo[j]:
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def gap_day(d, side):
    gap = d["open"] / d["close"].shift(1) - 1
    usual = gap.abs().rolling(LOOK).mean().shift(1)
    pick = ((gap <= -usual) if side < 0 else (gap >= usual)) & usual.notna() & (usual > 0)
    r = (d["close"] / d["open"] - 1)[pick]
    return pd.DataFrame(dict(date=list(r.index), ret=r.values, trades=1, held=0))


def tuesday(d):
    days, c = list(d.index), d["close"].values
    rows = []
    for i in range(1, len(days) - 1):
        if days[i].weekday() == 0 and days[i - 1].weekday() == 4 and days[i + 1].weekday() == 1 and c[i] < c[i - 1]:
            rows.append((days[i], c[i + 1] / c[i] - 1, 1, 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def night(d):
    r = (d["open"].shift(-1) / d["close"] - 1).dropna()
    return pd.DataFrame(dict(date=list(r.index), ret=r.values, trades=1, held=0))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    out = []
    for s in ("SPY", "QQQ"):
        x = fetch(s)
        d = x[[t < LOCKBOX_START for t in x.index]]
        assert max(d.index) < LOCKBOX_START
        for name, tr in ((f"W breakout over weeks, {s}", breakout(d)), (f"Gd gap down, buy the open, {s}", gap_day(d, -1)),
                         (f"Gu gap up, buy the open, {s}", gap_day(d, 1)), (f"D turnaround Tuesday, {s}", tuesday(d)),
                         (f"N night premium, {s}", night(d))):
            r = judge(name, d, tr)
            r["average_sessions_held"] = round(float(tr["held"].mean()), 1) if len(tr) else 0
            if name.startswith("W"):          # a rule that only holds the fund is judged on what it adds to the fund's own rise
                r["clears"] = bool((r["develop"]["above_market_t"] or 0) > 2.5 and r["develop"]["n"] >= 100 and (r["validate"]["above_market_bps"] or 0) > 0)
            out.append(r)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch28.json").write_text(json.dumps(out, indent=1, default=float))
    f = lambda x: f"{x['mean_bps']:+} bps (t {x['t']}, {x['n']}), win {x['win']:.0%}, worst {x['worst_trade_pct']}%, deepest fall {x['deepest_fall_pct']}%, above market {x['above_market_bps']} (t {x['above_market_t']})"
    for r in out:
        print(f"{r['name']} | held {r['average_sessions_held']} | develop {f(r['develop'])} | validate {f(r['validate'])} | clears {r['clears']}", flush=True)


if __name__ == "__main__":
    main()
