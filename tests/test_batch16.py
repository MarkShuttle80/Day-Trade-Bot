"""Checks on the end-of-day reversal rule, on made-up prices.

    python tests/test_batch16.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch15 as b15  # noqa: E402
import batch16 as b  # noqa: E402

NY = "America/New_York"


def bars(days, seed, give_back=0.0):
    """Each day the share drifts, then in the last half hour gives back `give_back` of its move since the open."""
    rng = np.random.default_rng(seed)
    rows, px = [], 100.0
    for d in days:
        start = px
        for k, t in enumerate(pd.date_range(f"{d} 09:30", periods=13, freq="30min", tz=NY)):
            o = px
            px = o * (1 + rng.normal(0, 0.004)) if k < 12 else o * (1 - give_back * (o / start - 1))
            rows.append((t, o, px))
    return pd.DataFrame(rows, columns=["t", "open", "close"]).set_index("t")


def main():
    days = [d.date() for d in pd.bdate_range("2024-01-02", periods=60)]
    data = {f"S{i:02d}": b15.slots(bars(days, i, give_back=0.3)) for i in range(60)}
    for since in ("open", "prior close"):
        df, picks = b.end_of_day_reversal(data, days, since, detail=True)
        assert len(df) == len(days) - 1
        if since == "open":
            assert df.ret.mean() > 0.002 and (df.ret > 0).mean() > 0.95, "a planted give-back was not found"
        d = df.date.iloc[30]
        losers, winners = picks[d]
        assert len(losers) == len(winners) == 6 and not set(losers) & set(winners)
        last = lambda t: data[t][d]["15:30"][1] / data[t][d]["15:30"][0] - 1
        assert abs(float(df[df.date == d].ret.iloc[0]) - (np.mean([last(t) for t in losers]) - np.mean([last(t) for t in winners])) / 2) < 1e-12
        changed = {t: {x: dict(v) for x, v in s.items()} for t, s in data.items()}
        for t in changed:
            o, c = changed[t][d]["15:30"]
            changed[t][d]["15:30"] = (o, c * (1.5 if t < "S30" else 0.5))
        _, picks2 = b.end_of_day_reversal(changed, days, since, detail=True)
        assert picks2[d] == picks[d], "today's last half hour leaked into today's ranking"
        base = lambda t: data[t][d]["09:30"][0] if since == "open" else data[t][days[days.index(d) - 1]]["15:30"][1]
        sc = {t: data[t][d]["15:30"][0] / base(t) - 1 for t in data}
        assert max(sc[t] for t in losers) <= min(sc[t] for t in winners)
    flat = {f"S{i:02d}": b15.slots(bars(days, i)) for i in range(60)}
    assert abs(b.end_of_day_reversal(flat, days, "open").ret.mean()) < 0.001
    print("OK: losers bought and winners shorted, ranked on prices up to 15:30 only; a planted give-back is found; none where none was planted.")


if __name__ == "__main__":
    main()
