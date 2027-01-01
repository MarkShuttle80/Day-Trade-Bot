"""Checks on the bond-shock and absorption rules, on made-up prices.

    python tests/test_batch19.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch19 as b  # noqa: E402
from batch12 import report  # noqa: E402

NY = "America/New_York"


def make(days, seed, vol=0.001, follow=None, lag=0.0, reverse=0.0):
    """30-minute bars. `follow` is another frame: each bar adds `lag` times that frame's move in the bar before.
    `reverse` plants a give-back after a loud bar that went nowhere."""
    rng = np.random.default_rng(seed)
    rows, px = [], 100.0
    for d in days:
        start, prev, owed = px, 0.0, 0.0
        for k, t in enumerate(pd.date_range(f"{d} 09:30", periods=13, freq="30min", tz=NY)):
            o = px
            step = rng.normal(0, vol)
            volume = 1000.0
            if follow is not None and k > 0:
                f = follow.loc[t - pd.Timedelta(minutes=30)]
                step += lag * (f["close"] / f["open"] - 1)
            if reverse and k == 0:
                step = 0.01 * (1 if rng.random() > 0.5 else -1) if rng.random() < 0.3 else step
            if reverse and k == 3 and abs(o / start - 1) > 0.008:
                step, volume, owed = 0.0, 5000.0, -reverse * (o / start - 1)
            elif owed and k == 4:
                step, owed = owed, 0.0
            px = o * (1 + step)
            rows.append((t, o, px, volume))
            prev = step
    return pd.DataFrame(rows, columns=["t", "open", "close", "volume"]).set_index("t")


def main():
    days = [d.date() for d in pd.bdate_range("2022-01-03", periods=400)]

    # A. A bond that jumps now and then, and a follower that takes half of it one bar later.
    rng = np.random.default_rng(1)
    tlt = make(days, 1)
    jump = rng.random(len(tlt)) < 0.02
    tlt.loc[jump, "close"] = tlt.loc[jump, "open"] * (1 + 0.012 * np.where(rng.random(jump.sum()) > 0.5, 1, -1))
    slow = make(days, 2, follow=tlt, lag=0.5)
    flat = make(days, 3)
    T, S, F = b.table(tlt), b.table(slow), b.table(flat)
    df, seen = b.bond_shock(T, (S,), (F,), detail=True)
    assert len(df) > 30 and df.ret.mean() > 0.001, f"a planted delay was not found: {len(df)} {df.ret.mean()}"
    none = b.bond_shock(T, (F,), ())
    assert abs(none.ret.mean()) < 0.0008, "found a delay where none was planted"
    # Nothing after the entry bar's open may change which days trade or which way.
    d0 = df.date.iloc[10]
    k0, side0 = seen[d0]
    late = tlt.copy()
    m = (late.index.date == d0) & (late.index.hour * 60 + late.index.minute >= 570 + 30 * (k0 + 1))
    late.loc[m, ["open", "close"]] *= 1.5
    assert b.bond_shock(b.table(late), (S,), (F,), detail=True)[1][d0] == (k0, side0), "the signal used later prices"
    # The first 20 sessions have no history and must not trade.
    assert df.date.min() > days[b.LOOK - 1]
    # The result is on the whole pot: half a side when hedged.
    one = b.bond_shock(T, (S,), ())
    two = b.bond_shock(T, (S,), (S,))
    assert abs(two.ret).max() < 1e-12 and len(one) == len(two)

    # B. A loud bar that goes nowhere after a big day move, then a give-back.
    x = make(days, 5, reverse=0.5)
    X = b.table(x)
    df, seen = b.absorption(X, detail=True)
    assert len(df) > 20 and df.ret.mean() > 0.002, f"a planted give-back was not found: {len(df)} {df.ret.mean()}"
    assert all(k == 3 for k, _ in seen.values()), "traded a bar that was not loud and still"
    quiet = b.absorption(b.table(make(days, 6)))
    assert len(quiet) < 8, "signals on flat volume"
    d0 = df.date.iloc[5]
    late = x.copy()
    m = (late.index.date == d0) & (late.index.hour * 60 + late.index.minute >= 570 + 30 * 4)
    late.loc[m, ["open", "close", "volume"]] *= 1.3
    assert b.absorption(b.table(late), detail=True)[1][d0] == seen[d0], "the signal used later prices"

    # The report runs end to end on these results.
    r = report("check", df, 0.0001, days[300])
    assert r["dev"]["n"] + r["val"]["n"] == len(df)
    # Short days are dropped.
    assert len(b.table(x.iloc[:-1])["open"]) == len(days) - 1
    print("batch 19 checks passed")


if __name__ == "__main__":
    main()
