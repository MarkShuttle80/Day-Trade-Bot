"""Checks on the twelfth batch's code, on made-up prices. Results on these mean nothing; the point is that each
rule does what its declaration says and never reads a price from after its decision time.

    python tests/test_batch12.py
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch12 as b  # noqa: E402
from batch7 import FLAT, _days  # noqa: E402
from engine import synthetic_bars  # noqa: E402


def later_changed(bars, after_bar, factor=1.07):
    """The same prices up to and including `after_bar` each day; everything later moved."""
    out = bars.copy()
    pos = out.groupby(out.index.date).cumcount().values
    out.loc[pos > after_bar, ["open", "high", "low", "close"]] *= factor
    return out


def main():
    # P1: the return is exactly the short from the 09:35 open to the 15:50 open, and the filter is a subset.
    g = synthetic_bars(days=120, seed=3)
    every, gap = b.short_by_day(g), b.short_by_day(g, True)
    days = _days(g)
    d, day = days[7]
    want = -(day["open"].values[FLAT] / day["open"].values[1] - 1)
    assert abs(float(every[every.date == d].ret.iloc[0]) - want) < 1e-12
    assert 0 < len(gap) < len(every) and set(gap.date) <= set(every.date)
    for dd in gap.date:
        i = [x for x, _ in days].index(dd)
        assert days[i][1]["open"].iloc[0] > days[i - 1][1]["close"].iloc[-1]

    # P2: picks use nothing after 10:00; the result is half the gap between leaders and laggards; market-neutral.
    sec = {f"S{i}": synthetic_bars(days=90, seed=20 + i) for i in range(9)}
    df, picks = b.sector_rank(sec, detail=True)
    df2, picks2 = b.sector_rank({s: later_changed(x, b.TEN) for s, x in sec.items()}, detail=True)
    assert picks == picks2 and len(picks) > 80, "sector picks changed when later prices changed"
    d = df.date.iloc[10]
    lg, sh = picks[d]
    mv = lambda s: dict(_days(sec[s]))[d]["open"].values[FLAT] / dict(_days(sec[s]))[d]["open"].values[b.TEN + 1] - 1
    assert abs(float(df[df.date == d].ret.iloc[0]) - (np.mean([mv(s) for s in lg]) - np.mean([mv(s) for s in sh])) / 2) < 1e-12
    same = {s: sec["S0"] for s in sec}              # identical funds: leaders and laggards move together
    assert abs(b.sector_rank(same).ret).max() < 1e-12, "not market-neutral"
    late = b.sector_rank(sec, entry_bar=72)
    assert set(late.date) == set(df.date)

    # P3: only the chosen weekday, always towards the strike, inside the declared distance, nothing read after 14:30.
    bas = {f"B{i}": synthetic_bars(days=300, start_price=60 + 35 * i, seed=40 + i) for i in range(8)}
    fri, calls = b.pinning(bas, detail=True)
    _, calls2 = b.pinning({s: later_changed(x, b.HALF_TWO) for s, x in bas.items()}, detail=True)
    assert calls == calls2 and len(calls) > 30, f"pinning calls changed when later prices changed ({len(calls)})"
    for (d, s), (side, k) in calls.items():
        assert d.weekday() == 4
        px = dict(_days(bas[s]))[d]["close"].values[b.HALF_TWO]
        assert 0.003 <= abs(px / k - 1) <= 0.010 and side == (-1 if px > k else 1)
        assert k % (5 if px > 100 else 2.5) == 0
    third = b.pinning(bas, only_third=True)
    assert 0 < len(third) < len(fri) and all(b.third_friday(d) for d in third.date)
    assert all(d.weekday() == 1 for d in b.pinning(bas, weekday=1).date)
    # a share that walks straight to its strike earns the gap; one that runs away loses about the stop distance
    one = synthetic_bars(days=10, seed=5)
    fr = [d for d, _ in _days(one) if d.weekday() == 4][0]
    idx = one.index[one.index.date == fr]
    one.loc[idx, ["open", "high", "low", "close"]] = 100.6
    hit = one.copy()
    hit.loc[idx[b.HALF_TWO + 3:], ["open", "high", "low", "close"]] = 99.9
    r = b.pinning({"X": hit})
    assert abs(float(r[r.date == fr].ret.iloc[0]) - (1 - 100.0 / 100.6)) < 1e-9
    miss = one.copy()
    miss.loc[idx[b.HALF_TWO + 3:], ["open", "high", "low", "close"]] = 102.0
    r = b.pinning({"X": miss})
    assert abs(float(r[r.date == fr].ret.iloc[0]) + (102.0 / 100.6 - 1)) < 1e-9, "a gap through the stop fills at the worse open"

    # P5: the weekend move uses Friday 16:00 and Monday 09:00 New York and nothing later.
    hours = pd.date_range("2025-01-01 00:00", "2025-03-31 23:00", freq="1h", tz="America/New_York")
    rng = np.random.default_rng(9)
    px = 50000 * np.exp(np.cumsum(rng.normal(0, 0.004, len(hours))))
    btc = pd.DataFrame(dict(close=px), index=hours)
    mv = b.weekend_moves(btc)
    mon = date(2025, 2, 10)
    a0 = btc.loc[pd.Timestamp("2025-02-07 15:00", tz="America/New_York"), "close"]
    a1 = btc.loc[pd.Timestamp("2025-02-10 08:00", tz="America/New_York"), "close"]
    assert abs(mv[mon] - (a1 / a0 - 1)) < 1e-12 and all(d.weekday() == 0 for d in mv)
    changed = btc.copy()
    changed.loc[changed.index >= pd.Timestamp("2025-02-10 09:00", tz="America/New_York"), "close"] *= 0.5
    assert b.weekend_moves(changed)[mon] == mv[mon], "the weekend move read a price from after 09:00 on Monday"
    q = synthetic_bars(days=64, seed=8)                       # sessions from 2 January 2025
    sessions = [d for d, _ in _days(q)]
    crash = {d: -0.05 for d in sessions if d.weekday() == 0}
    crash[sessions[0] - timedelta(days=700)] = -0.09          # a Monday with no share data is skipped
    w = b.weekend_short([q], crash)
    assert len(w) == sum(d.weekday() == 0 for d in sessions) and set(w.date) <= set(sessions)
    assert len(b.weekend_short([q], {d: -0.01 for d in crash})) == 0
    d = w.date.iloc[2]
    o = dict(_days(q))[d]["open"].values
    assert abs(float(w[w.date == d].ret.iloc[0]) + (o[FLAT] / o[1] - 1)) < 1e-12

    # the report itself runs end to end (it once failed on a year grouping)
    rep = b.report("check", every, 0.0001, every.date.iloc[60])
    assert rep["dev"]["n"] == 60 and rep["val"]["n"] == len(every) - 60 and sum(1 for _ in rep["by_year"]) >= 1
    import json as _json
    _json.dumps(rep)

    # costs come off once per day traded
    net = b.after_costs(every, 0.0001)
    assert abs(float((every.ret - net.ret).mean()) - 0.0001) < 1e-12
    print(f"OK: gold {len(every)} days; sectors {len(picks)} days, picks fixed at 10:00 and market-neutral; "
          f"pinning {len(calls)} calls on Fridays only, towards the strike; weekend moves {len(mv)} Mondays, no look-ahead.")


if __name__ == "__main__":
    main()
