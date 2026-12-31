"""Checks the elf watch on made-up data. Run: python tests/test_watch.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch9
import elf_watch as w
from batch7 import after_costs
from research import at_cost, noise_band
from test_batch9 import fine_walk_bars
from test_batch10 import busy


def main():
    b = busy(fine_walk_bars(days=700, seed=3))
    for rule, want in ((w.ORB, after_costs(batch9.orb_vwap(b), 0.0001)), ("noise", at_cost(0.0001, noise_band, b))):
        got = w.results(b, 0.0001, rule, {})
        assert list(got.date) == list(want.date) and np.allclose(got.net, want.ret.astype(float)), "not the elf's own rule"
        assert (got.gross >= got.net - 1e-12).all()
    rng = np.random.default_rng(1)
    base = rng.normal(0.0006, 0.005, 1500)
    good, bad = np.r_[base, rng.normal(0.0006, 0.005, 250)], np.r_[base, rng.normal(-0.0015, 0.005, 250)]
    assert w.health(good)["verdict"] == "Steady" and w.health(bad)["verdict"] == "Faded"
    assert w.health(base[:300])["verdict"] == "Too short to judge"
    false = np.mean([w.health(rng.normal(0.0005, 0.006, 1750))["verdict"] != "Steady" for _ in range(1000)])
    s = w.market_state(b)
    c = b.copy(); last = s.index[-1]
    c.loc[c.index.date == last, "high"] *= 2
    assert w.market_state(c).iloc[-1] == s.iloc[-1], "today leaks into today's volatility reading"
    print(f"OK: watch runs the elves' own rules, spots a fade, and flags a healthy 5 bps elf {false:.0%} of the time by chance.")


if __name__ == "__main__":
    main()
