"""Checks on the overnight and multi-day rules, on made-up prices.

    python tests/test_batch22.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch22 as b  # noqa: E402


def main():
    days = [x.date() for x in pd.bdate_range("2023-01-02", periods=260)]
    # N. Every night gains 0.1%, every day loses 0.1%.
    o, c, px = [], [], 100.0
    for _ in days:
        px *= 1.001
        o.append(px)
        px *= 0.999
        c.append(px)
    d = pd.DataFrame(dict(open=o, close=c), index=days)
    n = b.night(d)
    assert len(n) == len(days) - 1 and np.allclose(n.ret, 0.001) and n.date.iloc[0] == days[0]

    # T. One trade a month, second-to-last session to the third session of the next month.
    t = b.turn_of_month(pd.DataFrame(dict(open=1.0, close=np.arange(1.0, 261.0)), index=days))
    first = t.date.iloc[0]
    jan = [x for x in days if x.month == 1]
    feb = [x for x in days if x.month == 2]
    assert first == jan[-2] and len(t) == 11, (first, len(t))
    want = (days.index(feb[2]) + 1) / (days.index(jan[-2]) + 1) - 1
    assert abs(t.ret.iloc[0] - want) < 1e-12

    # R. Closes: three falls, then up. Enter at the third fall's close, leave at the first higher close.
    c = [10, 9, 8, 7, 7.5, 8, 7.9, 7.8, 7.7, 7.6, 7.5, 7.4, 7.3, 9, 9.1]
    r = b.three_falls(pd.DataFrame(dict(open=c, close=c), index=days[:len(c)]))
    assert list(r.date) == [days[3], days[8]], list(r.date)
    assert abs(r.ret.iloc[0] - (7.5 / 7 - 1)) < 1e-12
    assert abs(r.ret.iloc[1] - (9 / 7.7 - 1)) < 1e-12, "should leave at the fifth session's close when no bounce comes"
    # Prices after the exit change nothing; no trade opens while another is held.
    c2 = c[:14] + [1.0]
    r2 = b.three_falls(pd.DataFrame(dict(open=c2, close=c2), index=days[:len(c2)]))
    assert list(r2.ret) == list(r.ret)
    # Q. RSI(2): two straight falls from a flat start take it to 0; exit needs a close above the prior day's HIGH.
    c = [10.0] * 12 + [9.5, 9.0, 9.2, 9.4, 9.9, 10.0]
    h = [x + 0.3 for x in c]
    q = b.rsi_bounce(pd.DataFrame(dict(open=c, close=c, high=h), index=days[:len(c)]))
    assert b.rsi(pd.Series(c)).iloc[13] < 1
    assert list(q.date) == [days[12]] and q.held.iloc[0] == 4, (list(q.date), list(q.held))   # 9.9 > 9.4 + 0.3
    assert abs(q.ret.iloc[0] - (9.9 / 9.5 - 1)) < 1e-12
    up = pd.Series(np.linspace(10, 20, 30))
    assert b.rsi(up).iloc[-1] > 99 or np.isnan(b.rsi(up).iloc[-1])
    # V. Fear gauge at a 20-day high with RSI(5) above 70 on day i: buy the NEXT open, sell above yesterday's high.
    n = 40
    c = [100.0] * n
    o = [100.0] * n
    h = [100.5] * n
    v = [15.0] * n
    v[30], v[31] = 18.0, 25.0                      # a two-day spike: signal on 30 and 31; only the first is taken
    o[31], c[31], h[31] = 97.0, 98.0, 98.5
    c[32], h[32] = 99.5, 99.8                      # closes above day 31's high of 98.5: out
    dd = pd.DataFrame(dict(open=o, close=c, high=h), index=days[:n])
    vt = b.vix_spike(dd, pd.Series(v, index=days[:n]))
    assert list(vt.date) == [days[31]], list(vt.date)
    assert abs(vt.ret.iloc[0] - (99.5 / 97.0 - 1)) < 1e-12 and vt.held.iloc[0] == 2
    v2 = list(v)
    v2[32] = 99.0                                   # a later reading changes nothing already decided
    assert list(b.vix_spike(dd, pd.Series(v2, index=days[:n])).date)[:1] == [days[31]]
    assert len(b.vix_spike(dd, pd.Series([15.0] * n, index=days[:n]))) == 0

    # I. Internal bar strength: close at the low buys; first later close in the upper half sells.
    hi = [11.0, 11.0, 11.0, 11.0, 11.0, 11.0]
    lo = [10.0, 10.0, 10.0, 10.0, 10.0, 10.0]
    cl = [10.6, 10.05, 10.3, 10.5, 10.8, 10.9]           # day 1 is 0.05; day 3 is exactly 0.5 (not above); day 4 sells
    ib = b.ibs_bounce(pd.DataFrame(dict(open=cl, high=hi, low=lo, close=cl), index=days[:6]), 0.10)
    assert list(ib.date) == [days[1]] and ib.held.iloc[0] == 3 and abs(ib.ret.iloc[0] - (10.8 / 10.05 - 1)) < 1e-12
    flat = b.ibs_bounce(pd.DataFrame(dict(open=[10.0] * 5, high=[10.0] * 5, low=[10.0] * 5, close=[10.0] * 5), index=days[:5]), 0.2)
    assert len(flat) == 0, "a day with no range is not a signal"

    # daily(): the day's high is the highest of its half-hour highs.
    tbl = {k: pd.DataFrame(np.tile(np.arange(13.0) + v, (2, 1)), index=days[:2]) for k, v in (("open", 1), ("close", 2), ("high", 3))}
    dd = b.daily(tbl)
    assert dd.high.iloc[0] == 15 and dd.open.iloc[0] == 1 and dd.close.iloc[0] == 14
    print("batch 22 checks passed")


if __name__ == "__main__":
    main()
