"""Checks the ninth research batch on synthetic data. Run: python tests/test_batch9.py

1. No look-ahead across days: cutting the data off after any day leaves every earlier result unchanged.
2. No look-ahead inside a day: changing bars after a trade has ended cannot change that trade.
3. No built-in bias: on random-walk data the cautious and generous fill bounds sit either side of zero.
4. A hand-made trade exits at the stop, the target and the time limit as expected.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch9 as b9
from engine import synthetic_bars


def fine_walk_bars(days=900, seed=4, sub=20):
    """5-minute bars built from a finer random walk, so each high and low is a price the walk really reached.
    engine.synthetic_bars adds wicks the walk never trades back from, which penalises any tight stop."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2021-01-04", periods=days)
    out, price = [], 400.0
    for d in dates:
        price *= np.exp(rng.normal(0, 0.004))
        vol = 0.01 * rng.uniform(0.6, 1.8)
        path = price * np.exp(np.cumsum(rng.normal(0, vol / np.sqrt(78 * sub), 78 * sub))).reshape(78, sub)
        opens = np.concatenate([[price], path[:-1, -1]])
        idx = pd.date_range(f"{d.date()} 09:30", periods=78, freq="5min", tz="America/New_York")
        out.append(pd.DataFrame(dict(open=opens, high=np.maximum(path.max(axis=1), opens),
                                     low=np.minimum(path.min(axis=1), opens), close=path[:, -1],
                                     volume=rng.integers(50_000, 500_000, 78)), index=idx))
        price = path[-1, -1]
    return pd.concat(out)


def main():
    bars = synthetic_bars(days=320, seed=21)
    dates = sorted(set(bars.index.date))
    global WALK
    WALK = fine_walk_bars()
    for name, _, _, fn in b9.VARIANTS:
        full = fn(bars).set_index("date")
        assert len(full) > 5, (name, "too few trades to test", len(full))
        for cut in (150, 260):
            part = fn(bars[bars.index.date < dates[cut]]).set_index("date")
            want = full[full.index < dates[cut]]
            assert len(part) == len(want) and np.allclose(part.ret.values.astype(float), want.ret.values.astype(float)), (name, "future days leak")
        # shock the last bars of one day at a time: that day's trades which ended before bar 60 must be unchanged
        seen = {}
        orig = b9.exit_at

        def spy(g, first, direction, stop, target, flat=b9.FLAT):
            r, end = orig(g, first, direction, stop, target, flat)
            seen.setdefault(tag, []).append((g.index[0].date(), first, direction, round(r, 10), end))
            return r, end
        b9.exit_at = spy
        tag = "all"; fn(bars)
        days_with_early = sorted({x[0] for x in seen["all"] if x[4] < 60 and x[0] >= dates[60]})[:12]
        assert days_with_early, (name, "no early trades to test")
        for day in days_with_early:
            window = bars[(bars.index.date >= dates[dates.index(day) - 45]) & (bars.index.date <= day)]
            tag = "a"; seen["a"] = []; fn(window)
            shocked = window.copy()
            late = np.array([(ts.date() == day) and (ts.hour * 60 + ts.minute >= 9 * 60 + 30 + 62 * 5) for ts in shocked.index])
            shocked.loc[late, ["open", "high", "low", "close"]] *= 1.03
            tag = "b"; seen["b"] = []; fn(shocked)
            early = [x for x in seen["a"] if x[0] == day and x[4] < 60]
            after = [x for x in seen["b"] if x[0] == day]
            assert early and all(x in after for x in early), (name, "later bars changed an earlier trade", day)
        b9.exit_at = orig
        rw, ts = WALK, {}
        for cautious in (True, False):
            b9.CAUTIOUS = cautious
            r = fn(rw)["ret"].values.astype(float)
            ts[cautious] = r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))
        b9.CAUTIOUS = True
        # on a random walk the truth is zero: the cautious figure must not be above it, nor the generous below
        assert ts[True] < 3.2 and ts[False] > -3.2 and ts[True] <= ts[False] + 1e-9, (name, "bias on random data", ts)
    # hand-made exits
    idx = pd.date_range("2025-03-03 09:30", periods=78, freq="5min", tz="America/New_York")
    g = pd.DataFrame(dict(open=100.0, high=100.2, low=99.8, close=100.0, volume=1000), index=idx)
    assert b9.exit_at(g, 5, 1, 99.0, 101.0) == (0.0, b9.FLAT)
    g2 = g.copy(); g2.iloc[10, g2.columns.get_loc("low")] = 98.5
    r, k = b9.exit_at(g2, 5, 1, 99.0, 101.0); assert k == 10 and abs(r + 0.01) < 1e-12
    g3 = g.copy(); g3.iloc[12, g3.columns.get_loc("high")] = 101.5
    r, k = b9.exit_at(g3, 5, 1, 99.0, 101.0); assert k == 12 and abs(r - 0.01) < 1e-12
    g4 = g.copy(); g4.iloc[9, [0, 1, 2, 3]] = [98.0, 98.2, 97.9, 98.0]
    r, k = b9.exit_at(g4, 5, 1, 99.0, 101.0); assert k == 9 and abs(r + 0.02) < 1e-12    # gap fills at the open
    print("batch 9: no look-ahead across or inside days, no bias on random data, exits as expected: pass")


if __name__ == "__main__":
    main()
