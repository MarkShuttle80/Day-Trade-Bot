"""Checks the tenth research batch on made-up data. Run: python tests/test_batch10.py

1. The rebuilt rule equals batch9.orb_vwap day for day (so the IWM run tests the rule that passed).
2. No look-ahead: cutting the data off after any day leaves every earlier result unchanged, and
   changing the leader's bars after its signal cannot change a trade already entered.
3. Confirmation logic: a confirmed trade never starts before the leader's signal and is the same way round.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch9 as b9
import batch10 as b10
from test_batch9 import fine_walk_bars


def busy(bars):
    shape = np.tile(1.8 - np.abs(np.linspace(-1, 1, 78)) * -1.0, len(bars) // 78)
    bars = bars.copy()
    bars["volume"] = (bars["volume"] * shape).astype(int)
    return bars


def main():
    iwm, spy = busy(fine_walk_bars(days=300, seed=7)), busy(fine_walk_bars(days=300, seed=8))
    # make the two move together, as the real funds do, so confirmations happen
    iwm[["open", "high", "low", "close"]] = (iwm[["open", "high", "low", "close"]].values * 0.35
                                             + spy[["open", "high", "low", "close"]].values * 0.65)
    a, b = b10.unchanged(iwm), b9.orb_vwap(iwm)
    assert list(a.date) == list(b.date) and np.allclose(a.ret.values.astype(float), b.ret.values.astype(float)), "rebuilt rule differs"
    dates = sorted(set(iwm.index.date))
    for name, _, fn in b10.VARIANTS:
        full = fn(iwm, spy).set_index("date")
        assert len(full) > 20, (name, "too few trades to test", len(full))
        for cut in (120, 240):
            part = fn(iwm[iwm.index.date < dates[cut]], spy[spy.index.date < dates[cut]]).set_index("date")
            want = full[full.index < dates[cut]]
            assert len(part) == len(want) and np.allclose(part.ret.values.astype(float), want.ret.values.astype(float)), (name, "future days leak")
    # the leader's later bars must not matter: scramble SPY after bar 66 (15:00), when no signal can still form
    late = np.array([t.hour * 60 + t.minute > 15 * 60 for t in spy.index.time])
    spy2 = spy.copy()
    spy2.loc[late, ["open", "high", "low", "close"]] *= 1.05
    for name, _, fn in b10.VARIANTS[1:]:
        x, y = fn(iwm, spy), fn(iwm, spy2)
        assert list(x.date) == list(y.date) and np.allclose(x.ret.values.astype(float), y.ret.values.astype(float)), (name, "leader's later bars leak")
    mine, lead = b10.qualifying(iwm), b10.qualifying(spy)
    seen, orig = [], b9.exit_at

    def spy_on(g, first, direction, stop, target, flat=b9.FLAT):
        seen.append((g.index[0].date(), first, direction))
        return orig(g, first, direction, stop, target, flat)
    b9.exit_at = spy_on
    b10.confirmed(iwm, spy)
    b9.exit_at = orig
    for d, first, side in seen:
        assert lead[d] and first - 1 >= lead[d][0][0] and side == lead[d][0][1], (d, "entered before or against the leader")
    n = [len(fn(iwm, spy)) for _, _, fn in b10.VARIANTS]
    print(f"batch 10: rebuilt rule equals the passing rule on {len(a)} days; no look-ahead; confirmed trades follow "
          f"the leader. Trades on made-up data: {n}: pass")


if __name__ == "__main__":
    main()
