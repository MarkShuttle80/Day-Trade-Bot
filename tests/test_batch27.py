"""Checks on the UK-morning rules and the data reader, on made-up prices.

    python tests/test_batch27.py
"""
import lzma
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch27 as b  # noqa: E402
import duka  # noqa: E402


def day(d, path, freq="5min", start="00:00"):
    idx = pd.date_range(f"{d} {start}", periods=len(path), freq=freq, tz="Europe/London")
    c = np.asarray(path, float)
    o = np.concatenate([[c[0]], c[:-1]])
    return pd.DataFrame(dict(open=o, high=np.maximum(o, c), low=np.minimum(o, c), close=c), index=idx)


def main():
    # The reader: two one-minute rows packed as the feed packs them.
    body = lzma.compress(duka.ROW.pack(0, 100, 101, 99, 102, 1.0) + duka.ROW.pack(60, 101, 103, 100, 104, 2.0))
    rows = duka.parse(body, date(2024, 6, 12))
    assert len(rows) == 2 and rows[1][1:] == (101, 104, 100, 103) and rows[1][0].minute == 1 and duka.parse(b"", date(2024, 6, 12)) == []
    m = pd.DataFrame([(r[0], r[1], r[2], r[3], r[4]) for r in rows], columns=["t", "open", "high", "low", "close"]).set_index("t").astype(float)
    m.index = m.index.tz_convert("Europe/London")
    five = duka.bars(m, "5min")
    assert len(five) == 1 and five.iloc[0].tolist() == [100.0, 104.0, 99.0, 103.0] and five.index[0].hour == 1      # 00:00 UTC is 01:00 in June

    flat = lambda n, px=100.0: [px] * n
    # F1. Range 08:00-08:30 is 100 to 100.5. A close above at 09:00 buys; price then runs to 102 by the end.
    p = flat(96) + [100, 100.5, 100.2, 100, 100.3, 100.1] + flat(6, 100.2) + [100.8] + list(np.linspace(100.9, 102, 88))
    f1 = b.range_break(day("2024-03-05", p))
    assert len(f1) == 1 and abs(f1.ret.iloc[0] - (102 / 100.8 - 1)) < 1e-9
    # ...and a close back below 100 stops it.
    p2 = flat(96) + [100, 100.5, 100.2, 100, 100.3, 100.1] + flat(6, 100.2) + [100.8, 100.4, 99.8] + flat(86, 103)
    f1 = b.range_break(day("2024-03-05", p2))
    assert len(f1) == 1 and abs(f1.ret.iloc[0] - (99.8 / 100.8 - 1)) < 1e-9
    # No break by 10:30: no trade, whatever happens later.
    p3 = flat(96) + [100, 100.5, 100.2, 100, 100.3, 100.1] + flat(24, 100.2) + flat(70, 105)
    assert len(b.range_break(day("2024-03-05", p3))) == 0

    # F2. Twenty-five days; the index moves 1% by 10:00 on the last (usual is 0.1%) and gives half back by 13:00.
    frames = []
    for k, d in enumerate(pd.bdate_range("2024-03-04", periods=25)):
        up = 0.01 if k == 24 else 0.001 * (1 if k % 2 else -1)
        path = flat(96) + list(np.linspace(100, 100 * (1 + up), 24)) + list(np.linspace(100 * (1 + up), 100 * (1 + up / 2), 36)) + flat(48, 100 * (1 + up / 2))
        frames.append(day(str(d.date()), path))
    allb = pd.concat(frames)
    f2 = b.morning_fade(allb)
    last = f2[f2.date == frames[-1].index[0].date()]
    assert len(last) == 1 and last.ret.iloc[0] > 0.004, f2.tail(2)
    assert f2.date.min() > frames[b.LOOK - 1].index[0].date()

    # X2. Asian range 1.2600 to 1.2650; at 07:15 a bar trades to 1.2660 and closes back at 1.2640: sell, out at 12:00.
    asia = list(np.linspace(1.2600, 1.2650, 28))
    q = asia + [1.2645, 1.2640] + list(np.linspace(1.2638, 1.2610, 18))
    g = day("2024-03-05", q, "15min")
    g.iloc[29, g.columns.get_loc("high")] = 1.2660
    x2 = b.sweep_fade(g)
    assert len(x2) == 1 and abs(x2.ret.iloc[0] - (-(1.2610 / 1.2640 - 1))) < 1e-9
    # X1 on the same day: no 15-minute CLOSE beyond the range, so no breakout trade.
    assert len(b.range_break(g, ("00:00", "07:00"), ("07:00", "09:00"), "12:00", "middle")) == 0

    # X3. A flat series with one jump at 10:00 that drifts back: fade it, out when it crosses the 20-bar average.
    e = flat(40, 0.8500) + [0.8560] + list(np.linspace(0.8555, 0.8500, 24))
    x3 = b.band_fade(day("2024-03-05", e, "15min"))
    assert len(x3) == 1 and x3.ret.iloc[0] > 0.002

    # judge(): split at 2023, costs taken off, fewer than 100 develop trades never clears.
    tr = pd.DataFrame(dict(date=[date(2020, 1, 2), date(2024, 1, 2)] * 40, ret=0.001, trades=1))
    j = b.judge("x", tr, 0.0002)
    assert j["develop"]["n"] == 40 and j["validate"]["n"] == 40 and abs(j["develop"]["mean_bps"] - 8.0) < 1e-6 and not j["clears"]
    print("batch 27 checks passed")


if __name__ == "__main__":
    main()
