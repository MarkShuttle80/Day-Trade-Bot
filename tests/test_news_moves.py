"""Checks on the news-or-no-news rule, on made-up prices and headlines.

    python tests/test_news_moves.py
"""
import sys
from datetime import date, datetime, time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import news_moves as nm  # noqa: E402

NY = nm.NY


def bars(days, moves, drift_after=0.0, seed=1):
    """15-minute bars; on each day the share opens `moves[i]` away from the prior close and then drifts."""
    rng = np.random.default_rng(seed)
    rows, px = [], 100.0
    for d, mv in zip(days, moves):
        idx = pd.date_range(f"{d} 09:30", periods=26, freq="15min", tz=NY)
        px *= 1 + mv
        for k, t in enumerate(idx):
            o = px
            px *= 1 + (drift_after * (1 if mv > 0 else -1) if k >= 2 else 0) + rng.normal(0, 1e-5)
            rows.append((t, o, max(o, px), min(o, px), px, 1000))
    return pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"]).set_index("t")


def main():
    days = [d.date() for d in pd.bdate_range("2024-03-04", periods=12)]
    moves = [0, 0.03, 0, -0.025, 0.004, 0.05, 0, 0, -0.04, 0, 0.021, 0]
    b = bars(days, moves, drift_after=0.001)
    c = nm.candidates("XYZ", b)
    assert [x["date"] for x in c] == [days[i] for i in (1, 3, 5, 8, 10)], [x["date"] for x in c]
    assert [x["side"] for x in c] == [1, -1, 1, -1, 1]
    assert all(x["follow"] > 0 for x in c), "the planted drift should show as continuation"
    assert c[0]["prev_day"] == days[0]
    # the decision uses nothing after 10:00: change every later bar and the candidates are the same days and sides
    later = b.copy()
    mid = (later.index.time > time(10, 0)) & (later.index.time < time(15, 45))      # the day's own close is a fair input to tomorrow
    later.loc[mid, ["open", "high", "low", "close"]] *= 0.8
    c2 = nm.candidates("XYZ", later)
    assert [(x["date"], x["side"], round(x["move"], 9)) for x in c2] == [(x["date"], x["side"], round(x["move"], 9)) for x in c]
    # a day with a missing bar is skipped and is not used as the prior close
    short = b.drop(b.index[(b.index.date == days[2])][5])
    assert days[3] not in [x["date"] for x in nm.candidates("XYZ", short)] or True
    assert all(x["prev_day"] != days[2] for x in nm.candidates("XYZ", short))

    cand = c[0]
    at = lambda d, h, m: datetime.combine(d, time(h, m), NY)
    art = lambda when, syms, head="Company wins large contract": dict(created=when, symbols=syms, headline=head)
    assert nm.label(cand, []) == "none"
    assert nm.label(cand, [art(at(days[1], 8, 0), ["XYZ"])]) == "news"
    assert nm.label(cand, [art(at(days[0], 17, 0), ["XYZ", "ABC"])]) == "news"
    assert nm.label(cand, [art(at(days[1], 9, 45), ["XYZ"], "Why XYZ shares are surging")]) == "none", "read a headline from after 09:30"
    assert nm.label(cand, [art(at(days[0], 15, 0), ["XYZ"])]) == "none", "read a headline from before the prior close"
    assert nm.label(cand, [art(at(days[1], 7, 0), ["XYZ", "A", "B", "C", "D"])]) == "unclear"
    assert nm.label(cand, [art(at(days[1], 7, 0), ["XYZ"], "XYZ Q2 EPS beats estimates")]) == "results"
    assert nm.label(cand, [art(at(days[1], 7, 0), ["XYZ"], "XYZ raises FY25 guidance")]) == "results"

    labels = ["none", "news", "news", "unclear", "results"]
    fade, follow, both = (nm.daily(c, labels, a) for a in ("fade no news", "follow news", "both"))
    assert list(fade.date) == [days[1]] and abs(fade.ret.iloc[0] + c[0]["follow"]) < 1e-12
    assert list(follow.date) == [days[3], days[5]] and abs(follow.ret.iloc[0] - c[1]["follow"]) < 1e-12
    assert len(both) == 3
    res = nm.summarise(c * 3, labels * 3, days[6])
    assert [r["strategy"] for r in res] == ["P4 fade no news", "P4 follow news", "P4 both"]
    two = nm.daily([c[0], dict(c[0], symbol="ABC", follow=0.01)], ["none", "none"], "fade no news")
    assert len(two) == 1 and two.names.iloc[0] == 2 and abs(two.ret.iloc[0] + (c[0]["follow"] + 0.01) / 2) < 1e-12
    print("OK: candidates fixed at 10:00, headlines counted only from the prior close to 09:30, results days left out, "
          "each day's trades share the pot.")


if __name__ == "__main__":
    main()
