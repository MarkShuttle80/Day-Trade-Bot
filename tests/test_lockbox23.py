"""Checks on the country-fund lock-box opener, on made-up prices.

    python tests/test_lockbox23.py
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch23  # noqa: E402
import lockbox23 as lb  # noqa: E402


def main():
    rng = np.random.default_rng(8)
    days = [x.date() for x in pd.bdate_range("2023-01-02", "2026-12-31")]
    n, funds = len(days), {}
    for s in ("A", "B", "C"):
        c = 50 * np.cumprod(1 + rng.normal(0.0002, 0.012, n))
        funds[s] = pd.DataFrame(dict(open=c, high=c * (1 + rng.uniform(0, 0.01, n)), low=c * (1 - rng.uniform(0, 0.01, n)), close=c), index=days)
    funds["B"] = funds["B"].drop(days[50])                    # a fund with a missing day
    rows, bought, _ = batch23.book(funds, lb.COST, above=0.5)
    again, buys = lb.second_opinion(funds)
    assert lb.same_days(rows, again) and sorted(x for v in bought.values() for x in v) == buys and len(buys) > 100
    again[days[100]] = again.get(days[100], 0) + 1e-6
    assert not lb.same_days(rows, again), "a difference must be caught"
    # Data up to the lock-box gives the same earlier results as data running past it.
    early = {s: d[[x < lb.LOCKBOX_START for x in d.index]] for s, d in funds.items()}
    a, b = (dict(zip(r.date, r.ret)) for r in (batch23.book(early, lb.COST, above=0.5)[0], rows))
    assert all(abs(a[x] - b[x]) < 1e-12 for x in a)
    good = pd.DataFrame(dict(date=days, ret=rng.normal(0.001, 0.005, n)))
    dev_end = date(2025, 1, 2)
    assert lb.verdict(good, days[:300], dev_end)["passed"]
    assert not lb.verdict(good, days[:50], dev_end)["passed"], "fewer than 100 trades cannot pass"
    bad = good.copy()
    bad.loc[[x >= lb.LOCKBOX_START for x in days], "ret"] = -0.0001 + rng.normal(0, 1e-6, sum(x >= lb.LOCKBOX_START for x in days))
    assert not lb.verdict(bad, days[:300], dev_end)["passed"], "a losing unseen year cannot pass"
    print("lock-box 23 checks passed")


if __name__ == "__main__":
    main()
