"""Checks on the bitcoin day-trend rule, on made-up prices.

    python tests/test_crypto_desk.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import crypto_desk as cd  # noqa: E402


def main():
    idx = pd.date_range("2025-03-01 00:00", "2025-05-31 23:00", freq="1h", tz="UTC")
    rng = np.random.default_rng(4)
    c = 60000 * np.exp(np.cumsum(rng.normal(0, 0.006, len(idx))))
    o = np.r_[60000, c[:-1]]
    btc = pd.DataFrame(dict(open=o, close=c), index=idx)
    t = cd.day_trend(btc)
    assert 5 < len(t) < 80
    for d in t.date:
        g = btc[btc.index.date == d]
        assert g["close"].values[7] / g["open"].values[0] - 1 >= 0.01
        assert abs(float(t[t.date == d].ret.iloc[0]) - (g["open"].values[23] / g["open"].values[8] - 1)) < 1e-12
    # nothing from 08:00 onwards decides the trade
    later = btc.copy()
    later.loc[later.index.hour >= 8, ["open", "close"]] *= 1.3
    fix = later.copy()
    for d in sorted(set(btc.index.date))[1:]:          # keep each day's 00:00 open as it was
        fix.loc[pd.Timestamp(d, tz="UTC"), "open"] = btc.loc[pd.Timestamp(d, tz="UTC"), "open"]
    assert list(cd.day_trend(fix).date) == list(t.date), "the decision read a price from 08:00 or later"
    # a day with a missing hour is skipped; the weekend version trades only Saturdays and Sundays
    gap = btc.drop(btc.index[btc.index.date == t.date.iloc[0]][5])
    assert t.date.iloc[0] not in list(cd.day_trend(gap).date)
    w = cd.day_trend(btc, weekend_only=True)
    assert all(d.weekday() >= 5 for d in w.date) and set(w.date) <= set(t.date)
    ny = cd.day_trend(btc, 14, 21, 0.015)
    for d in ny.date:
        g = btc[btc.index.date == d]
        assert g["close"].values[13] / g["open"].values[0] - 1 >= 0.015
    rep = cd.report("x", t, t.date.iloc[len(t) // 2])
    assert abs(rep["taker"]["dev"]["mean_bps"] - rep["maker"]["dev"]["mean_bps"] + 20) < 0.02
    import json
    json.dumps(rep)
    print(f"OK: {len(t)} trades, long only, decided on prices before 08:00 UTC, costs 50 and 30 bps reported.")


if __name__ == "__main__":
    main()
