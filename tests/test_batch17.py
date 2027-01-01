"""Checks the seventeenth batch on made-up data. Run: python tests/test_batch17.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch17 as b
from batch13 import early_close
from test_batch9 import fine_walk_bars


def follow(x, first, side, stop, goal=None):
    """Second version of the exit: x is a list of (open, high, low, close)."""
    for k in range(first, 76):
        o, h, l, _ = x[k]
        if side == 1 and l <= stop:
            return min(o, stop) / x[first][0] - 1
        if side == -1 and h >= stop:
            return 1 - max(o, stop) / x[first][0]
        if goal and (h >= goal if side == 1 else l <= goal):
            return side * (goal / x[first][0] - 1)
    return side * (x[76][0] / x[first][0] - 1)


def slow(bars):
    """Both rules written a second way, from the declaration, with plain lists."""
    quiet, failed, past, vols = {}, {}, [], []
    for d, g in bars.groupby(bars.index.date):
        x, v = list(g[["open", "high", "low", "close"]].itertuples(index=False, name=None)), list(g.volume)
        if not early_close(d):
            box_at = lambda k: (max(y[1] for y in x[k - 5:k + 1]), min(y[2] for y in x[k - 5:k + 1]))
            ranges = {k: box_at(k)[0] / box_at(k)[1] - 1 for k in range(11, 60)}
            if len(past) >= 20:
                small = [k for k in ranges if all(ranges[k] < p[k] for p in past[-20:])]
                for k in range(12, 66):
                    live = [q for q in small if q < k]
                    if live and k - live[-1] <= 6:
                        top, low = box_at(live[-1])
                        if x[k][3] > top or x[k][3] < low:
                            side = 1 if x[k][3] > top else -1
                            quiet[d] = follow(x, k + 1, side, low if side == 1 else top)
                            break
            past.append(ranges)
            top, low = max(y[1] for y in x[:3]), min(y[2] for y in x[:3])
            for k in range(5, 66, 3):
                before = (vols + v[:k - 2])[-60:]
                typ = sum((y[1] + y[2] + y[3]) / 3 * w for y, w in zip(x[:k + 1], v)) / sum(v[:k + 1])
                side = 1 if x[k][3] > max(top, typ) else -1 if x[k][3] < min(low, typ) else 0
                if not side or len(before) < 60 or sum(v[k - 2:k + 1]) < 1.25 * 3 * sum(before) / 60:
                    continue
                for j in range(k + 1, k + 7):
                    if low < x[j][3] < top:
                        far = max(y[1] for y in x[k - 2:j + 1]) if side == 1 else min(y[2] for y in x[k - 2:j + 1])
                        e = x[j + 1][0]
                        if (low < e < far) if side == 1 else (far < e < top):
                            failed[d] = follow(x, j + 1, -side, far, low if side == 1 else top)
                        break
                break
        vols = (vols + v)[-60:]
    return quiet, failed


def main():
    bars = fine_walk_bars(days=420, seed=17)
    dates = sorted(set(bars.index.date))
    for fn, want in zip((b.compression, b.failed_move), slow(bars)):
        got = fn(bars).set_index("date").ret.astype(float)
        assert len(got) > 40 and set(got.index) == set(want), (fn.__name__, len(got), len(want))
        assert all(abs(got[d] - want[d]) < 1e-12 for d in want), fn.__name__
        part = fn(bars[bars.index.date < dates[300]]).set_index("date").ret.astype(float)
        assert part.equals(got[got.index < dates[300]]), (fn.__name__, "future days leak")
        r = pd.concat([fn(fine_walk_bars(days=600, seed=s)).ret.astype(float) for s in range(80, 86)])
        t = r.mean() / r.std() * len(r) ** 0.5
        assert abs(t) < 3, (fn.__name__, t)
        print(f"OK: {fn.__name__} matches a second version on {len(got)} trades, no look-ahead, no bias on random data (t {t:.2f}, {len(r)} trades).")


if __name__ == "__main__":
    main()
