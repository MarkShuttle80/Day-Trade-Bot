"""Checks on the twenty-fourth batch's new rules, on made-up prices.

    python tests/test_batch24.py
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch22  # noqa: E402
import batch24 as b  # noqa: E402


def main():
    rng = np.random.default_rng(2)
    days = [x.date() for x in pd.bdate_range("2010-01-04", periods=1500)]
    c = 100 * np.cumprod(1 + rng.normal(0.0003, 0.011, 1500))
    d = pd.DataFrame(dict(open=c, close=c, high=c * (1 + np.abs(rng.normal(0, 0.004, 1500))), low=c * 0.99), index=days)
    base = batch22.rsi_bounce(d)

    # T. Every entry is above the 200-day average and is also an entry the plain rule could make; none before day 200.
    t = b.rsi_trend(d)
    avg = d["close"].rolling(200).mean()
    r = batch22.rsi(d["close"], 2)
    assert len(t) > 20 and all(d.close[x] > avg[x] and r[x] < 15 for x in t.date) and t.date.min() >= days[200]
    assert len(t) < len(base)

    # S. With a stop nobody could hit, it is the plain rule. With 5%, no trade ends more than a day's move past -5%,
    #    and a trade that never falls 5% is left alone.
    same = b.rsi_stop(d, stop=0.99)
    assert len(same) == len(base) and np.allclose(same.ret.values, base.ret.values)
    crash = d.copy()
    i0 = days.index(base.date.iloc[5])
    for k in range(1, 8):
        for col in ("open", "close", "high", "low"):
            crash.iloc[i0 + k, crash.columns.get_loc(col)] = crash.iloc[i0][col if col != "high" else "close"] * (1 - 0.02 * k)
    crash.iloc[i0 + 8:] = crash.iloc[i0 + 8:] * (crash.iloc[i0 + 7]["close"] / d.iloc[i0 + 7]["close"])    # no snap back afterwards
    s, plain = b.rsi_stop(crash), batch22.rsi_bounce(crash)
    row = s[s.date == days[i0]].iloc[0]
    assert row.held == 3 and abs(row.ret + 0.06) < 1e-9, (row.held, row.ret)          # first close 5% or more down is day 3
    assert plain[plain.date == days[i0]].iloc[0].ret < -0.13 < row.ret, "the stop must cut this loss"

    # H. Take out a Monday and a Thursday: the trade is the last session before each, bought the session before that.
    hol = {days[300], days[603]}
    assert days[300].weekday() == 0 and days[603].weekday() == 3
    dd = d[[x not in hol for x in d.index]]
    h = b.pre_holiday(dd)
    kept = list(dd.index)
    assert len(h) == 2
    for x, row in zip(sorted(hol), h.itertuples()):
        before = max(k for k in kept if k < x)
        i = kept.index(before)
        assert row.date == kept[i - 1] and abs(row.ret - (dd.close[before] / dd.close[kept[i - 1]] - 1)) < 1e-12
    assert len(b.pre_holiday(d)) == 0, "no missing weekday, no holiday"

    # judge(): lock-box days never counted, costs by era, deepest fall is of the run of trades.
    long_days = [x.date() for x in pd.bdate_range("2012-01-03", "2026-06-30")]
    c2 = 100 * np.cumprod(1 + rng.normal(0.0003, 0.011, len(long_days)))
    d2 = pd.DataFrame(dict(open=c2, close=c2, high=c2 * 1.003, low=c2 * 0.997), index=long_days)
    j = b.judge("x", d2, batch22.rsi_bounce(d2))
    tr = batch22.rsi_bounce(d2)
    assert j["develop"]["n"] == sum(x < b.OURS_FROM for x in tr.date)
    assert j["validate"]["n"] == sum(b.OURS_FROM <= x < b.LOCKBOX_START for x in tr.date)
    old = tr[[x < b.OURS_FROM for x in tr.date]].ret
    assert abs(j["develop"]["mean_bps"] - round((old.mean() - 0.0005) * 1e4, 2)) < 0.02
    assert b.deepest_fall([0.01, -0.02, -0.03, 0.04]) == -5.0
    print("batch 24 checks passed")


if __name__ == "__main__":
    main()
