"""The luck check must tell a planted edge from pure chance. Run: python tests/test_luck.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import luck_check as lc
import research
from engine import synthetic_bars


def with_trend(bars, seed=1):
    rng, out = np.random.default_rng(seed), []
    for _, g in bars.groupby(bars.index.date):
        o = g["open"].iloc[0]
        steps = np.diff(np.log(np.concatenate([[o], g["close"].values])))
        drift = rng.choice([-1, 1]) * 0.00035 if rng.random() < 0.5 else 0.0   # half the days trend all day
        c = o * np.exp(np.cumsum(steps * 0.6 + drift))
        op = np.concatenate([[o], c[:-1]])
        out.append(pd.DataFrame(dict(open=op, high=np.maximum(op, c), low=np.minimum(op, c), close=c,
                                     volume=g["volume"].values), index=g.index))
    return pd.concat(out)


def main():
    base = synthetic_bars(days=500, seed=5)
    research.LOCKBOX_START = base.index[-120 * 78].date()
    cand = lc.CANDIDATES["noise-qqq"]
    real = lc.check("noise-qqq", cand, with_trend(base), 148, 40)
    assert real["verdict"] == "Luck unlikely" and real["passed"] == 6, real["verdict"]
    for seed in (5, 9):
        fake = lc.check("noise-qqq", cand, synthetic_bars(days=500, seed=seed), 148, 40)
        assert fake["verdict"] == "Looks like luck", (seed, fake["verdict"], fake["passed"])
    lc.report([real], 148)
    print("luck check: planted edge recognised (6 of 6), two no-edge cases rejected: pass")


if __name__ == "__main__":
    main()
