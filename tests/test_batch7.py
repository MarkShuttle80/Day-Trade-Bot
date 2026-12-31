"""Checks the seventh research batch on synthetic data. Run: python tests/test_batch7.py

  1. No look-ahead: cutting the data off after any day leaves every earlier result unchanged, and changing a
     day's bars after a trade's signal cannot change whether or which way it traded.
  2. No built-in bias: before costs, the average on random-walk data is not distinguishable from zero.
  3. Hand-made days give the exact entry, stop, target and time exits expected.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch7 as b7
from engine import TZ, synthetic_bars


def fns():
    return [(name, fn) for name, _, _, fn in b7.VARIANTS]


def no_lookahead(bars):
    dates = sorted(set(bars.index.date))
    for name, fn in fns():
        full = fn(bars).set_index("date")
        for cut in (150, 260):
            part = fn(bars[bars.index.date < dates[cut]]).set_index("date")
            want = full[full.index < dates[cut]]
            assert len(part) == len(want) and np.allclose(part.ret.values.astype(float), want.ret.values.astype(float)), (name, "future days leak")


def intraday_lookahead(bars):
    """Shock one day's bars after bar k. Trades signalled before k must open at the same time and side."""
    dates = sorted(set(bars.index.date))
    orig, seen = b7.bracket, []

    def spy(g, first, direction, *a, **kw):
        seen.append((g.index[0].date(), first, direction))
        return orig(g, first, direction, *a, **kw)
    b7.bracket = spy
    try:
        for name, fn in fns():
            seen.clear(); fn(bars); base = {s[0]: s for s in seen}
            checked = 0
            for day in dates[60:300:6]:
                if day not in base:
                    continue
                k = base[day][1]
                x = bars.copy()
                m = (x.index.date == day) & (np.arange(len(x)) - np.argmax(x.index.date == day) >= k)
                x.loc[m, ["open", "high", "low", "close"]] *= 1.0001   # a small shock from the entry bar on
                seen.clear(); fn(x); now = {s[0]: s for s in seen}
                assert now.get(day) == base[day], (name, day, base[day], now.get(day))
                checked += 1
            print(f"  {name}: {checked} entries unchanged by later bars" if checked else f"  {name}: no bracket entries here")
    finally:
        b7.bracket = orig


def unbiased():
    big = pd.concat([_shift(synthetic_bars(days=700, seed=s), i) for i, s in enumerate((3, 8, 21, 34))])
    for name, fn in fns():
        r = fn(big)
        n = len(r)
        t = r.ret.astype(float).mean() / (r.ret.astype(float).std() / math.sqrt(n)) if n > 20 else 0.0
        print(f"  {name:38} {n:5} days, {int(r.trades.sum()) if n else 0:5} trades, t before costs {t:+.2f}")
        assert abs(t) < 3.3, (name, t)


def _shift(bars, i):
    out = bars.copy()
    out.index = pd.DatetimeIndex([x + pd.DateOffset(years=3 * i) for x in out.index]) if i else out.index
    return out[~out.index.duplicated()]


def day(closes, date="2025-03-04", spread=0.0):
    idx = pd.date_range(f"{date} 09:30", periods=78, freq="5min", tz=TZ)
    c = np.asarray(closes, float)
    o = np.concatenate([[c[0]], c[:-1]])
    return pd.DataFrame(dict(open=o, high=np.maximum(o, c) + spread, low=np.minimum(o, c) - spread, close=c, volume=1000.0), index=idx)


def exact():
    g = day([100.0] * 10 + [101.0] * 68)
    assert abs(b7.bracket(g, 5, 1, 99, 100.5) - 0.005) < 1e-12                    # target
    g = day([100.0] * 10 + [98.0] * 68)
    assert abs(b7.bracket(g, 5, 1, 99, 103) + 0.01) < 1e-12                       # stop at its price
    g.iloc[10, g.columns.get_loc("open")] = 98.5
    assert abs(b7.bracket(g, 5, 1, 99, 103) + 0.015) < 1e-12                      # gap through the stop: worse open
    g = day(np.linspace(100, 101, 78))
    assert abs(b7.bracket(g, 5, -1) + (g["open"].iloc[76] / g["open"].iloc[5] - 1)) < 1e-12   # out at 15:50
    # Turnaround Tuesday: Monday falls 102 to 100, Tuesday opens at 100.2 and rises through the midpoint, 101
    mon, tue = day(np.linspace(102, 100, 78), "2025-03-03"), day(np.linspace(100.2, 102, 78), "2025-03-04")
    r = b7.turnaround_tuesday(pd.concat([mon, tue]))
    assert len(r) == 1 and abs(r.ret.iloc[0] - (101 / tue["open"].iloc[3] - 1)) < 1e-9, r
    net = b7.after_costs(pd.DataFrame(dict(date=[1], ret=[0.01], trades=[3])), 0.0001)
    assert abs(net.ret.iloc[0] - 0.0097) < 1e-12


if __name__ == "__main__":
    exact()
    bars = synthetic_bars(days=320, seed=4)
    no_lookahead(bars)
    intraday_lookahead(bars)
    unbiased()
    print("OK: seventh batch has no look-ahead, no bias on random data, and exact fills on hand-made days.")
