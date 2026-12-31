"""Checks Dusk's successor on made-up data. Run: python tests/test_dusk2.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dusk2 import basket, late_flow
from test_batch9 import fine_walk_bars


def main():
    b = fine_walk_bars(days=500, seed=41)
    full = late_flow(b).set_index("date").ret.astype(float)
    dates = sorted(set(b.index.date))
    for cut in (200, 377):
        part = late_flow(b[b.index.date < dates[cut]]).set_index("date").ret.astype(float)
        assert part.equals(full[full.index < dates[cut]]), "future days leak"
    after = b.index.hour * 60 + b.index.minute >= 15 * 60        # everything from 15:00 on, on the last day only
    c = b.copy(); c.loc[after & (b.index.date == dates[-1]), ["open", "high", "low", "close"]] *= 1.03
    assert set(late_flow(c).date) == set(full.index), "bars after the decision change who trades"
    d = full.index[50]                                             # one trade by hand
    g, prev = b[b.index.date == d], b[b.index.date < d]["close"].iloc[-1]
    side = np.sign(g["close"].iloc[65] / prev - 1)
    t = lambda h, m: g["open"].iloc[(h * 60 + m - 570) // 5]
    assert g.index[66].strftime("%H:%M") == "15:00" and abs(full[d] - side * (t(15, 50) / t(15, 0) - 1)) < 1e-12
    r = pd.concat([late_flow(fine_walk_bars(days=700, seed=s)).ret.astype(float) for s in range(60, 66)])
    tt = r.mean() / r.std() * len(r) ** 0.5
    assert abs(tt) < 3, tt
    x = basket([pd.DataFrame(dict(date=[1, 2], ret=[0.02, 0.01])), pd.DataFrame(dict(date=[2], ret=[0.03]))])
    assert np.allclose(x.ret, [0.02, 0.02])
    print(f"OK: no look-ahead, fills at 15:00 and 15:50, no bias on random data (t {tt:.2f}, {len(r)} trades).")


if __name__ == "__main__":
    main()
