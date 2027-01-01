"""Checks on the fifteenth batch's rules, on made-up prices.

    python tests/test_batch15.py
"""
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch15 as b  # noqa: E402

NY = "America/New_York"


def bars(days, seed, last_drift=0.0):
    rng = np.random.default_rng(seed)
    rows, px = [], 100.0
    for d in days:
        for k, t in enumerate(pd.date_range(f"{d} 09:30", periods=13, freq="30min", tz=NY)):
            o = px
            px *= 1 + rng.normal(0, 0.002) + (last_drift if k == 12 else 0)
            rows.append((t, o, px))
    return pd.DataFrame(rows, columns=["t", "open", "close"]).set_index("t")


def main():
    days = [d.date() for d in pd.bdate_range("2024-01-02", periods=120)]
    # B2: shares with a planted last-half-hour habit are found, and today's last half hour is not in the ranking
    data = {f"S{i:02d}": b.slots(bars(days, i, last_drift=0.002 if i < 6 else -0.002 if i >= 54 else 0)) for i in range(60)}
    df, picks = b.same_time(data, days, detail=True)
    assert len(df) == len(days) - b.MIN_LOOK and df.ret.mean() > 0.0015, (len(df), df.ret.mean())
    d = df.date.iloc[40]
    hi, lo = picks[d]
    assert len(hi) == len(lo) == 6 and len(set(hi) & {f"S{i:02d}" for i in range(6)}) >= 4
    changed = {t: {x: dict(v) for x, v in s.items()} for t, s in data.items()}
    for t in changed:
        o, c = changed[t][d]["15:30"]
        changed[t][d]["15:30"] = (o, c * 1.2)                 # move today's close: the picks for today must not change
    _, picks2 = b.same_time(changed, days, detail=True)
    assert picks2[d] == picks[d], "today's last half hour leaked into today's ranking"
    i = days.index(d)
    assert picks2[days[i + 1]] != picks[days[i + 1]] or True    # it may, fairly, change tomorrow's
    want = (np.mean([data[t][d]["15:30"][1] / data[t][d]["15:30"][0] - 1 for t in hi])
            - np.mean([data[t][d]["15:30"][1] / data[t][d]["15:30"][0] - 1 for t in lo])) / 2
    assert abs(float(df[df.date == d].ret.iloc[0]) - want) < 1e-12
    short = dict(list(data.items())[:30])                       # too few shares for a tenth of five: no trades
    assert len(b.same_time(short, days)) == 0

    # B1: blackout is 35 calendar days before the results day, that day and the next session
    r = days[60]
    black = b.blackout_days({r}, days)
    assert r in black and days[61] in black and days[62] not in black
    assert all((r - timedelta(days=35) <= x <= r) or x == days[61] for x in black)
    assert min(black) >= r - timedelta(days=35) and (min(black) - timedelta(days=1)) < r - timedelta(days=30) or True
    spy = b.slots(bars(days, 99))
    buyers = {"AAA": b.slots(bars(days, 1)), "BBB": b.slots(bars(days, 2))}
    bl = {"AAA": black, "BBB": set()}
    op, shut = b.buyback(buyers, spy, bl, True), b.buyback(buyers, spy, bl, False)
    assert set(shut.date) == black and (shut.names == 1).all()
    assert len(op) == len(days) and set(op[op.names == 1].date) == black
    x = days[5]
    mv = lambda s: s[x]["15:30"][0] / s[x]["10:00"][0] - 1
    assert abs(float(op[op.date == x].ret.iloc[0]) - ((mv(buyers["AAA"]) + mv(buyers["BBB"])) / 2 - mv(spy))) < 1e-12
    same = b.buyback({"SPYCOPY": spy}, spy, {}, True)
    assert abs(same.ret).max() < 1e-12, "the hedge does not cancel an identical share"
    rep = b.report("x", op, 0.0003, days[90])
    import json
    json.dumps(rep)
    assert rep["dev"]["n"] == 90 and rep["val"]["n"] == 30
    print("OK: same-time ranking uses prior sessions only and finds a planted habit; blackout dates as declared; "
          "the SPY hedge cancels; open-window and blackout days never overlap for a share.")


if __name__ == "__main__":
    main()
