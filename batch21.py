"""Twenty-first research batch, 1 January 2027: "trade the failure of the expected move" (Mark's hybrid note).
Declared in research/log.md before running. Develop and validate only: nothing from the lock-box is downloaded.

The note's core is one measurable thing: is QQQ moving more or less than its largest shares and the wider market
say it should? Reason for a trade: a push in the fund alone, with no matching move in what it holds, is index
buying or selling that arbitrage takes back. The other side is whoever pushed the fund.

30-minute bars from January 2016. Each day, QQQ's bar return is fitted on the same bar's returns of SPY, NVDA,
AAPL, MSFT, AMZN, META and GOOGL over the prior 60 sessions only. Today's gap between actual and expected is
measured with that fit. Signal: the first bar closing 10:00 to 14:30 whose gap is at least 2 standard deviations
of the fit's own gaps. Trade QQQ against the gap from the next bar's open. 1 bp a round trip.
  (1) out one bar later (30 minutes)
  (2) out at 15:30

The rest of the note (a 0 to 100 score with weights, three learned classes, a trade selector) is not tested: every
weight and class is a setting fitted to the past, and four of its five inputs failed on their own today.

    python -u batch21.py --out results
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import report
from batch19 import LAST, fetch

DRIVERS = ("SPY", "NVDA", "AAPL", "MSFT", "AMZN", "META", "GOOGL")
SYMBOLS = ("QQQ",) + DRIVERS
FIT, WIDE = 60, 2.0


def gaps(q, drivers, fit=FIT):
    """(dates, gap[day, bar], sd[day]): QQQ's bar return less what a fit on the prior `fit` sessions expects."""
    days = sorted(set(q["open"].index).intersection(*[set(x["open"].index) for x in drivers]))
    r = lambda t: (t["close"].loc[days] / t["open"].loc[days] - 1).values
    y, X = r(q), np.stack([r(x) for x in drivers], axis=2)            # [day, bar], [day, bar, driver]
    gap, sd = np.full(y.shape, np.nan), np.full(len(days), np.nan)
    for i in range(fit, len(days)):
        A = X[i - fit:i].reshape(-1, X.shape[2])
        A1 = np.column_stack([np.ones(len(A)), A])
        beta, *_ = np.linalg.lstsq(A1, y[i - fit:i].reshape(-1), rcond=None)
        sd[i] = (y[i - fit:i].reshape(-1) - A1 @ beta).std()
        gap[i] = y[i] - (beta[0] + X[i] @ beta[1:])
    return days, gap, sd


def expectation_failure(q, drivers, hold=1, wide=WIDE, detail=False):
    days, gap, sd = gaps(q, drivers)
    rows, seen = [], {}
    for i, d in enumerate(days):
        if not np.isfinite(sd[i]) or sd[i] <= 0:
            continue
        for k in range(0, 10):                       # bars closing 10:00 to 14:30
            if abs(gap[i, k]) >= wide * sd[i]:
                side = -1.0 if gap[i, k] > 0 else 1.0
                out = LAST if hold is None else min(k + 1 + hold, LAST)
                rows.append((d, side * (q["open"].at[d, out] / q["open"].at[d, k + 1] - 1), 1))
                seen[d] = (k, side)
                break
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, seen) if detail else df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    d = fetch(SYMBOLS)
    missing = [s for s in SYMBOLS if s not in d]
    if missing:
        raise SystemExit(f"no bars for {missing}")
    days = list(d["QQQ"]["open"].index)
    assert max(days) < datetime(2025, 12, 29).date(), "lock-box data must not be loaded"
    dev_end = days[int(len(days) * 0.75)]
    drivers = [d[s] for s in DRIVERS]
    out = [report("X1 expectation failure, QQQ: out after one bar", expectation_failure(d["QQQ"], drivers, 1), 0.0001, dev_end),
           report("X2 expectation failure, QQQ: out at 15:30", expectation_failure(d["QQQ"], drivers, None), 0.0001, dev_end)]
    _, gap, sd = gaps(d["QQQ"], drivers)
    meta = dict(first=str(days[0]), last=str(days[-1]), days=len(days), develop_to=str(dev_end),
                typical_gap_bps=round(float(np.nanmedian(sd)) * 1e4, 2))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch21.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1, default=float))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", {k: float(v) for k, v in r["dev"].items()},
              "| val", {k: float(v) for k, v in r["val"].items()}, "|", r["by_year"])


if __name__ == "__main__":
    main()
