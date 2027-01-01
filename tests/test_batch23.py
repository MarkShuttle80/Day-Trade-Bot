"""Checks on the twenty-third batch, on made-up prices.

    python tests/test_batch23.py
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch22 as b22  # noqa: E402
import batch23 as b  # noqa: E402
from engine import synthetic_bars  # noqa: E402


def day(prices, d="2024-03-04"):
    idx = pd.date_range(f"{d} 09:30", periods=78, freq="5min", tz="America/New_York")
    p = np.array(prices, dtype=float)
    return pd.DataFrame(dict(open=p, high=p + 0.01, low=p - 0.01, close=p, volume=1.0), index=idx)


def main():
    # K. Strikes, the busiest one, and the trade.
    assert b.strikes_near(500.0)[0] == 495 and b.strikes_near(500.0)[-1] == 505
    assert b.busiest({500: 10, 501: 30, 499: 30}) == 499 and b.busiest({500: 0}) is None and b.busiest({}) is None
    p = np.full(78, 500.0)
    p[40:] = 503.0                                         # 12:50 onwards
    r = b.pin_trade(day(p), 502)
    assert r[1] == "strike" and abs(r[0] - (502 / 500 - 1)) < 1e-12
    r = b.pin_trade(day(p), 498)                           # the wrong way: held to 15:30
    assert r[1] == "time" and abs(r[0] + (503 / 500 - 1)) < 1e-12
    assert b.pin_trade(day(p), 500) is None, "at the strike: no trade"
    late = np.full(78, 500.0)
    late[72:] = 510.0                                      # 15:30 onwards must not matter
    assert abs(b.pin_trade(day(late), 502)[0]) < 1e-12
    asked = []
    bars = pd.concat([day(p, "2024-03-04"), day(p, "2025-12-30"), day(p, "2024-01-03")])

    def vol(d, ks):
        asked.append(d)
        return {k: (9 if k == 502 else 1) for k in ks}
    df, _ = b.pin_days(bars, vol)
    assert asked == [date(2024, 3, 4)] and len(df) == 1, "only days with option history, never the lock-box"
    # No look-ahead: changing everything after 12:05 leaves which trade is taken unchanged.
    syn = synthetic_bars(days=25, seed=4)
    pick, again = {}, {}
    full, _ = b.pin_days(syn, lambda d, ks: pick.setdefault(d, ks) and {ks[0]: 1})
    cut = syn.copy()
    cut.loc[cut.index.strftime("%H:%M") > "12:05", ["open", "high", "low", "close"]] *= 1.03
    moved, _ = b.pin_days(cut, lambda d, ks: again.setdefault(d, ks) and {ks[0]: 1})
    assert pick == again and len(full) > 10 and list(full.date) == list(moved.date)

    # C. Holdings: a weak close is held one session (C1) or until the upper half (C2).
    days = [x.date() for x in pd.bdate_range("2023-01-02", periods=7)]
    cl = [10.6, 10.05, 10.3, 10.04, 10.5, 10.8, 10.9]
    d = pd.DataFrame(dict(open=cl, high=11.0, low=10.0, close=cl), index=days)
    assert list(b.positions(d)) == [0, 1, 0, 1, 0, 0, 0]
    assert list(b.positions(d, above=0.5)) == [0, 1, 1, 1, 1, 0, 0]
    rows, bought, _ = b.book({"A": d, "B": d.assign(close=10.6)}, 0.0004)
    got = dict(zip(rows.date, rows.ret))
    assert abs(got[days[2]] - ((10.3 / 10.05 - 1) - 0.0002) / 2) < 1e-12, "half the pot, exit cost paid on the exit day"
    assert abs(got[days[1]] + 0.0001) < 1e-12 and bought == {"A": [days[1], days[3]], "B": []}
    # With one fund the upper-half version must add up to batch22's separately written rule.
    rng = np.random.default_rng(5)
    many = [x.date() for x in pd.bdate_range("2018-01-01", periods=900)]
    c = 100 * np.cumprod(1 + rng.normal(0.0002, 0.012, 900))
    h, lo = c * (1 + rng.uniform(0, 0.01, 900)), c * (1 - rng.uniform(0, 0.01, 900))
    m = pd.DataFrame(dict(open=c, high=h, low=lo, close=c), index=many)
    ref = b22.ibs_bounce(m, 0.10)
    bk, n, _ = b.book({"A": m}, 0.0, above=0.5)
    assert abs(len(n["A"]) - len(ref)) <= 60                # batch22 waits a session before re-entering; the book does not
    first = ref.iloc[0]
    i = many.index(first.date)
    seg = bk[(bk.date > many[i]) & (bk.date <= many[i + first.held])]
    assert abs((1 + seg.ret).prod() - 1 - first.ret) < 1e-12
    short, _, _ = b.book({"A": m.iloc[:600]}, 0.0004, above=0.5)
    long, _, _ = b.book({"A": m}, 0.0004, above=0.5)
    assert np.allclose(short.ret.values[:-1], long.ret.values[:len(short) - 1]), "later days must not change earlier ones"

    # Diagnostic: if the 15:55 price IS the close, both versions are the same rule.
    same = m.assign(px=m.close, hi55=m.high, lo55=m.low)
    x, y = b22.ibs_bounce(same, 0.10), b.live_ibs(same)
    assert list(x.date) == list(y.date) and np.allclose(x.ret, y.ret)
    x, y = b22.rsi_bounce(same), b.live_rsi(same)
    assert list(x.date) == list(y.date) and np.allclose(x.ret, y.ret), (len(x), len(y))
    f = b.at_1555(day(np.r_[np.full(77, 500.0), 520.0]))
    assert f.px.iloc[0] == 500 and f.close.iloc[0] == 520 and f.hi55.iloc[0] < 501 and f.high.iloc[0] > 519
    g = day(np.full(78, 500.0))
    halted = g.drop(g.index[3:6])                           # a trading halt: three bars missing, the day still counts
    assert len(b.at_1555(halted)) == 1 and b.at_1555(halted).full.iloc[0]
    assert not b.at_1555(g.iloc[:42]).full.iloc[0], "an early close is history, not a decision day"
    w = same.assign(full=True)
    i = list(w.index).index(b.live_ibs(w).iloc[0].date)
    w.iloc[i, w.columns.get_loc("full")] = False
    assert b.live_ibs(w).iloc[0].date != w.index[i]
    print("batch 23 checks passed")


if __name__ == "__main__":
    main()
