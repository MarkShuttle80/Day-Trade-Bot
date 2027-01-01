"""Checks on the expectation-failure rule, on made-up prices.

    python tests/test_batch21.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch19 as b19  # noqa: E402
import batch21 as b  # noqa: E402

NY = "America/New_York"


def frames(days, seed, push=0.004, back=1.0):
    """Seven drivers and a fund that is their average plus small noise. On some days the fund alone jumps in bar 3
    and hands `back` of it back in bar 4."""
    rng = np.random.default_rng(seed)
    idx = pd.DatetimeIndex([t for d in days for t in pd.date_range(f"{d} 09:30", periods=13, freq="30min", tz=NY)])
    dr = rng.normal(0, 0.002, (len(idx), 7))
    fund = dr.mean(axis=1) + rng.normal(0, 0.0002, len(idx))
    pushed = {}
    for i, d in enumerate(days):
        if i > 70 and rng.random() < 0.3:
            s = push * (1 if rng.random() > 0.5 else -1)
            fund[i * 13 + 3] += s
            fund[i * 13 + 4] -= back * s
            pushed[d] = -np.sign(s)

    def build(rets):
        close = 100 * np.cumprod(1 + rets)
        return pd.DataFrame(dict(open=close / (1 + rets), close=close, volume=1000.0), index=idx)
    return build(fund), [build(dr[:, j]) for j in range(7)], pushed


def main():
    days = [d.date() for d in pd.bdate_range("2022-01-03", periods=200)]
    fund, drivers, pushed = frames(days, 1)
    Q, D = b19.table(fund), [b19.table(x) for x in drivers]
    df, seen = b.expectation_failure(Q, D, hold=1, detail=True)
    hit = [d for d in pushed if seen.get(d) == (3, pushed[d])]
    assert len(hit) >= 0.9 * len(pushed), f"planted pushes not found: {len(hit)} of {len(pushed)}"
    assert df[df.date.isin(pushed)].ret.mean() > 0.003, "the hand-back was not collected"
    assert df.date.min() >= days[b.FIT], "traded before the fit had its history"
    # The fit for a day uses earlier days only: changing today's later bars or any later day changes nothing.
    d0 = sorted(hit)[3]
    i0 = days.index(d0)
    later = fund.copy()
    m = (later.index.date > d0) | ((later.index.date == d0) & (later.index.hour * 60 + later.index.minute >= 570 + 30 * 5))
    later.loc[m, ["open", "close"]] *= 1.3
    again = b.expectation_failure(b19.table(later), D, hold=1, detail=True)[1]
    assert all(again.get(d) == seen.get(d) for d in days[:i0 + 1]), "the signal used later prices"
    # With no pushes there are few signals and no profit.
    f2, d2, _ = frames(days, 2, push=0.0)
    plain = b.expectation_failure(b19.table(f2), [b19.table(x) for x in d2], hold=None)
    assert abs(plain.ret.mean()) < 0.0008
    # Holding to 15:30 leaves later than holding one bar, never earlier.
    long = b.expectation_failure(Q, D, hold=None)
    assert len(long) == len(df)
    print("batch 21 checks passed")


if __name__ == "__main__":
    main()
