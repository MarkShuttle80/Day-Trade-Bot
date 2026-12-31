"""Checks the eleventh research batch on made-up data. Run: python tests/test_batch11.py

1. No look-ahead across days: cutting the data off after any day leaves every earlier result unchanged.
2. No look-ahead inside a day: scrambling each day's bars after a cut-off leaves every trade entered before it
   entered on the same bar and side.
3. No bias: on a random market every rule earns about nothing before costs.
4. Month-end dates, and exact fills on hand-made days.
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch11 as b
from test_batch9 import fine_walk_bars
from test_batch10 import busy


def early_from(bars, seed):
    """Made-up 04:00 to 09:25 bars that end at each day's open."""
    rng, rows = np.random.default_rng(seed), []
    for d, g in bars.groupby(bars.index.date):
        t = pd.date_range(f"{d} 04:00", periods=66, freq="5min", tz="America/New_York")
        walk = np.cumsum(rng.normal(0, 0.0006, 67))
        p = g["open"].iloc[0] * np.exp(walk - walk[-1])
        rows.append(pd.DataFrame(dict(open=p[:-1], high=np.maximum(p[:-1], p[1:]) * 1.0001,
                                      low=np.minimum(p[:-1], p[1:]) * 0.9999, close=p[1:], volume=1000.0), index=t))
    return pd.concat(rows)


def rules(spy, other, early):
    out = [(n, lambda x, y, e, fn=fn: fn(x)) for n, _, _, fn in b.SINGLE]
    out += [(n, lambda x, y, e, fn=fn: fn(x, e)) for n, _, _, fn in b.EARLY]
    out += [(n, lambda x, y, e, fn=fn: fn(x, y)) for n, _, _, fn in b.PAIRS[:2]]
    return out


def same(x, y):
    return list(x.index) == list(y.index) and np.allclose(x.ret.values.astype(float), y.ret.values.astype(float))


def main():
    x, y = busy(fine_walk_bars(days=700, seed=21)), busy(fine_walk_bars(days=700, seed=22))
    e = early_from(x, 5)
    dates = sorted(set(x.index.date))
    all_rules = rules(x, y, e)
    for name, fn in all_rules:
        full = fn(x, y, e).set_index("date")
        for cut in (300, 537):
            c = dates[cut]
            part = fn(x[x.index.date < c], y[y.index.date < c], e[e.index.date < c]).set_index("date")
            assert same(part, full[full.index < c]), (name, "future days leak")

    # inside the day: record every entry through the shared fill routine, then scramble the afternoon
    seen, orig = [], b.bracket

    def record(g, first, side, stop=None, target=None, flat=b.FLAT):
        seen.append((g.index[0].date(), first, side, round(float(stop), 6)))
        return orig(g, first, side, stop, target, flat)

    b.bracket = record
    late = (x.index.hour * 60 + x.index.minute) >= 12 * 60        # bar 30 opens at 12:00
    z = x.copy()
    z.loc[late, ["open", "high", "low", "close"]] *= 1.004
    for name, fn in all_rules:
        seen.clear(); fn(x, y, e); one = {s for s in seen if s[1] < 30}
        seen.clear(); fn(z, y, e); two = {s for s in seen if s[1] < 30}
        if name.startswith("large candle"):      # its yardstick rightly contains earlier afternoons
            continue
        assert one == two, (name, "later bars change an earlier entry", len(one ^ two))
    b.bracket = orig

    worst = 0.0
    totals = {n: [] for n, _ in all_rules}
    for seed in (31, 32, 33, 34):
        p, q = busy(fine_walk_bars(days=700, seed=seed)), busy(fine_walk_bars(days=700, seed=seed + 50))
        for name, fn in all_rules:
            totals[name].append(fn(p, q, early_from(p, seed)))
    for name, parts in totals.items():
        r = pd.concat(parts)["ret"].astype(float)
        t = r.mean() / (r.std() / np.sqrt(len(r))) if len(r) > 5 else 0.0
        worst = max(worst, abs(t))
        print(f"  {name:42s} {len(r):5d} days, {r.mean() * 1e4:+6.2f} bps, t {t:+.2f}")
    assert worst < 3.5, "a rule makes or loses money on random data before costs"

    assert b.month_sessions(2025, 12)[-4:] == [date(2025, 12, 26), date(2025, 12, 29), date(2025, 12, 30), date(2025, 12, 31)]
    assert b.month_sessions(2024, 3)[-1] == date(2024, 3, 28) and b.month_sessions(2021, 12)[-1] == date(2021, 12, 31)

    # hand-made: SPY up 5 points on the month, TLT flat. Short SPY, buy TLT, half each.
    idx, ps, pt = [], [], []
    for d in b.month_sessions(2024, 4) + b.month_sessions(2024, 5):
        t = pd.date_range(f"{d} 09:30", periods=78, freq="5min", tz="America/New_York")
        idx.append(t); ps.append(np.full(78, 100.0 if d.month == 4 else 105.0)); pt.append(np.full(78, 100.0))
    idx = idx[0].append(idx[1:])
    ps, pt = np.concatenate(ps), np.concatenate(pt)
    last = np.array([t.date() == date(2024, 5, 31) and t.hour * 60 + t.minute >= 15 * 60 for t in idx])
    ps = np.where(last, 104.0, ps)
    mk = lambda v: pd.DataFrame(dict(open=v, high=v, low=v, close=v, volume=1.0), index=idx)
    r = b.month_end_rebalance(mk(ps), mk(pt)).set_index("date").ret
    assert list(r.index) == b.month_sessions(2024, 5)[-4:] and abs(r.iloc[-1] - 0.5 * (1 / 105)) < 1e-12 and r.iloc[0] == 0

    print("OK: eleventh batch has no look-ahead, no bias on random data, and exact fills on hand-made days.")


if __name__ == "__main__":
    main()
