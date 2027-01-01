"""Checks on the "sell only when dear" replay, on made-up prices.

    python tests/test_dear.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import paper_bot as pb  # noqa: E402
import replay_dear as rd  # noqa: E402
import replay_spreads as rs  # noqa: E402
import spread_bot as sb  # noqa: E402
from engine import Config, synthetic_bars  # noqa: E402


class FakeOptions:
    """Every option trades at a flat price all day: the straddle legs at `atm`, everything else by distance."""
    def __init__(self, atm):
        self.atm, self.calls, self.errors, self.asked = atm, 0, [], []

    def day_bars(self, symbols, day):
        self.calls += 1
        self.asked.append(list(symbols))
        idx = pd.date_range(f"{day} 09:30", periods=78, freq="5min", tz=rs.NY)
        out = {}
        for s in symbols:
            _, call, k = pb.parse_occ(s)
            out[s] = pd.Series(self.atm if s in self.straddle else max(0.05, 0.6 - 0.1 * abs(k - self.spot)), index=idx)
        return out


def main():
    bars = synthetic_bars(days=60, seed=2)
    usual = rd.realised_moves(bars)
    days = sorted(set(bars.index.date))
    assert min(usual) == days[rd.LOOK], "the realised figure must wait for 20 earlier sessions"
    # Today's own move is not in today's figure.
    d0 = days[30]
    b2 = bars.copy()
    b2.loc[b2.index.date == d0, "close"] *= 1.5
    assert abs(rd.realised_moves(b2)[d0] - usual[d0]) < 1e-12

    v, cfg = sb.VARIANTS["spread-put-spy"], Config()
    g = bars[bars.index.date == d0]
    spot = float(g[g.index < pd.Timestamp(f"{d0} 10:00", tz=rs.NY)]["close"].iloc[-1])
    fake = FakeOptions(atm=1.0)
    fake.spot = spot
    fake.straddle = {pb.occ_symbol("SPY", d0, round(spot), c) for c in (True, False)}
    data = rd.WithStraddle(fake)
    r, ratio = rd.one_day("spread-put-spy", v, cfg, d0, g, data, usual)
    assert fake.calls == 1 and fake.straddle <= set(fake.asked[0]), "the straddle must ride on the spread's own request"
    assert abs(ratio - (2.0 / spot) / usual[d0]) < 1e-9
    assert not isinstance(r, str), r

    rows = [("2024-03-01", 0.8, dict(base=dict(pnl=-10.0), stress=dict(pnl=-12.0))),
            ("2024-03-04", 1.1, dict(base=dict(pnl=5.0), stress=dict(pnl=3.0))),
            ("2024-03-05", 1.3, dict(base=dict(pnl=7.0), stress=None)),
            ("2024-03-06", None, dict(base=dict(pnl=9.0), stress=dict(pnl=8.0)))]
    pick = lambda level, case="base": [p for d, x, t in rows if t.get(case) and (level is None or (x is not None and x >= level))
                                       for p in [t[case]["pnl"]]]
    assert pick(None) == [-10.0, 5.0, 7.0, 9.0] and pick(1.0) == [5.0, 7.0] and pick(1.2) == [7.0] and pick(1.0, "stress") == [3.0]
    s = rd.summarise(rows, "2024-03-05", 1.0, "base")
    assert s["develop"]["n"] == 1 and s["validate"]["n"] == 1 and s["clears_rule_12"] is False
    print("dear checks passed")


if __name__ == "__main__":
    main()
