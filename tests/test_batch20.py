"""Checks on the twentieth batch's rules, on made-up prices.

    python tests/test_batch20.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch19 as b19  # noqa: E402
import batch20 as b  # noqa: E402

NY = "America/New_York"


def make(days, seed, vol=0.002, giveback=0.0, drift=None, start_px=100.0):
    """30-minute bars. `giveback`: bars 4 and 5 hand back that share of the move from the open to 11:30.
    `drift`: {date: per-bar drift} added to every bar of that day."""
    rng = np.random.default_rng(seed)
    rows, px = [], start_px
    for d in days:
        o0 = px
        for k, t in enumerate(pd.date_range(f"{d} 09:30", periods=13, freq="30min", tz=NY)):
            o = px
            step = rng.normal(0, vol) + (drift or {}).get(d, 0.0)
            if giveback and k == 4:
                owed = -giveback * (o / o0 - 1)
                step = owed / 2
            elif giveback and k == 5:
                step = owed / 2
            px = o * (1 + step)
            rows.append((t, o, px, 1000.0))
    return pd.DataFrame(rows, columns=["t", "open", "close", "volume"]).set_index("t")


def alter_after(frame, day, bar, factor=1.4):
    out = frame.copy()
    m = (out.index.date == day) & (out.index.hour * 60 + out.index.minute >= 570 + 30 * bar)
    out.loc[m, ["open", "close"]] *= factor
    return out


def main():
    days = [d.date() for d in pd.bdate_range("2022-01-03", periods=300)]

    # E. A planted give-back after 11:30 is found; none is found at the 13:00 control or on plain prices.
    x = b19.table(make(days, 1, giveback=0.6))
    df = b.euro_close(x)
    assert len(df) > 60 and df.ret.mean() > 0.001, f"planted give-back not found: {len(df)} {df.ret.mean()}"
    plain = b.euro_close(b19.table(make(days, 2)))
    assert abs(plain.ret.mean()) < 0.0006, "found a reversal in plain prices"
    assert df.date.min() > days[b.LOOK - 1], "traded before there was any history"
    d0 = df.date.iloc[7]
    raw = make(days, 1, giveback=0.6)
    late = b.euro_close(b19.table(alter_after(raw, d0, 5)))
    assert d0 in set(late.date), "the signal used prices after 11:30"

    # M. Fund and shares built to disagree on chosen days.
    rng = np.random.default_rng(3)
    hollow_days = {d: 0.0015 for d in days[30::7]}
    step_days = {d: 0.0015 for d in days[33::7]}
    q = make(days, 4, vol=0.0003, drift={**hollow_days, **step_days})
    megas_raw = [make(days, 10 + i, vol=0.0003, drift={**{d: -0.0015 for d in hollow_days}, **step_days}) for i in range(6)]
    Q, M = b19.table(q), [b19.table(m) for m in megas_raw]
    h, seen_h = b.breadth(Q, M, "hollow", detail=True)
    s, seen_s = b.breadth(Q, M, "in step", detail=True)
    assert set(hollow_days) <= set(h.date) and all(seen_h[d][1] == -1.0 for d in hollow_days), "hollow highs not shorted"
    assert set(step_days) <= set(s.date) and all(seen_s[d][1] == 1.0 for d in step_days), "in-step highs not bought"
    assert not (set(hollow_days) & set(s.date)) or all(seen_s[d][0] > seen_h[d][0] for d in set(hollow_days) & set(s.date))
    d0 = sorted(hollow_days)[3]
    k0 = seen_h[d0][0]
    again = b.breadth(b19.table(alter_after(q, d0, k0 + 1, 0.7)), M, "hollow", detail=True)[1]
    assert again[d0] == seen_h[d0], "the breadth signal used later prices"
    # A missing share on a day means no trade that day.
    short = [M[0]] + [{c: f.drop(index=d0) for c, f in m.items()} for m in M[1:2]] + M[2:]
    assert d0 not in set(b.breadth(Q, short, "hollow").date)

    # V. New low with the volatility fund falling: buy. New low with it rising: nothing.
    fall = {d: -0.002 for d in days[5::4]}
    sp = make(days, 20, vol=0.0002, drift=fall)
    calm = make(days, 21, vol=0.0001, drift={d: -0.001 for d in fall})         # falls with shares: divergence
    scared = make(days, 22, vol=0.0001, drift={d: 0.003 for d in fall})        # rises as shares fall: normal
    S = b19.table(sp)
    v1, seen = b.vix_against_price(S, b19.table(calm), detail=True)
    v2 = b.vix_against_price(S, b19.table(scared))
    assert set(fall) <= set(v1.date) and all(seen[d] == (1, 1.0) for d in fall), "divergence at a new low not bought"
    assert not (set(fall) & set(v2.date)), "bought a new low while the volatility fund was rising"
    d0 = sorted(fall)[2]
    assert b.vix_against_price(b19.table(alter_after(sp, d0, 2, 1.3)), b19.table(calm), detail=True)[1][d0] == (1, 1.0)

    # extreme(): a close equal to an earlier one is not a new high.
    t = b19.table(make(days[:2], 30))
    t["close"].iloc[0, :] = [101, 101, 100, 102, 99, 99, 103, 98, 100, 100, 100, 100, 100]
    t["open"].iloc[0, 0] = 100
    d = t["close"].index[0]
    assert [b.extreme(t, d, k) for k in range(1, 8)] == [0, 0, 1, -1, 0, 1, -1]
    print("batch 20 checks passed")


if __name__ == "__main__":
    main()
