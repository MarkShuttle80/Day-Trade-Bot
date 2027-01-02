"""Checks on made-up prices for batch 28 (breakout over weeks, the opening gap, turnaround Tuesday, the night)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import batch28 as b

days = [x.date() for x in pd.bdate_range("2010-01-04", periods=700)]
rng = np.random.default_rng(0)

# W: a steady rise, then a fall. It must buy a close at a 50-day high and leave on the first close at a 25-day low.
c = np.array(list(100 + rng.normal(0, 0.2, 60)) + list(np.linspace(101, 130, 80)) + list(np.linspace(129, 90, 60)) + list(90 + rng.normal(0, 0.2, 500)))
d = pd.DataFrame(dict(open=c, close=c, high=c, low=c), index=days)
w = b.breakout(d)
assert len(w) >= 1
for _, t in w.iterrows():
    i = days.index(t.date); j = i + int(t.held)
    assert c[i] >= max(c[i - 49:i + 1]) - 1e-12, "entry must be a 50-day high close"
    assert all(c[k] > min(c[k - 24:k + 1]) for k in range(i + 1, j)), "must not stay past a 25-day low"
    assert c[j] <= min(c[j - 24:j + 1]) + 1e-12 or j == len(c) - 1
    assert abs(t.ret - (c[j] / c[i] - 1)) < 1e-12
big = w[w.held > 40]
assert len(big) == 1 and big.ret.iloc[0] > 0.1, "the long rise must be one trade"

# D: bought on a Monday that closed below Friday, sold at Tuesday's close.
c2 = 100 * np.cumprod(1 + rng.normal(0, 0.01, 700))
d2 = pd.DataFrame(dict(open=c2, close=c2, high=c2, low=c2), index=days)
t = b.tuesday(d2)
assert len(t) > 40 and all(x.weekday() == 0 for x in t.date)
for n in (0, 3, len(t) - 1):
    k = days.index(t.date.iloc[n])
    assert c2[k] < c2[k - 1] and abs(t.ret.iloc[n] - (c2[k + 1] / c2[k] - 1)) < 1e-12

# N and G follow their definitions, and the gap rule only uses what was known at the open.
o = c2 * (1 + rng.normal(0, 0.003, 700))
d3 = pd.DataFrame(dict(open=o, close=c2, high=np.maximum(o, c2), low=np.minimum(o, c2)), index=days)
n = b.night(d3)
assert len(n) == 699 and abs(n.ret.iloc[5] - (o[6] / c2[5] - 1)) < 1e-12
gap = o[1:] / c2[:-1] - 1
for side in (-1, 1):
    g = b.gap_day(d3, side)
    assert len(g) > 30
    for m in (0, 7, len(g) - 1):
        k = days.index(g.date.iloc[m])
        usual = np.abs(gap[k - 1 - b.LOOK:k - 1]).mean()          # the 20 gaps before today's
        assert gap[k - 1] * side >= usual - 1e-12 and abs(g.ret.iloc[m] - (c2[k] / o[k] - 1)) < 1e-12
    later = d3.copy(); later.iloc[400:, :] *= 1.5
    g2 = b.gap_day(later, side)
    assert list(g2.date[g2.date < days[399]]) == list(g.date[g.date < days[399]]), "later prices must not change earlier trades"
print("batch 28 checks passed:", len(w), "breakouts,", len(t), "Tuesdays")
