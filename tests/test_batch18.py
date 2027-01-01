"""Checks on the Treasury calendar rule: it is the two thirteenth-batch rules, unchanged, joined without overlap.

    python tests/test_batch18.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch18 as b  # noqa: E402
from batch11 import month_sessions  # noqa: E402
from batch13 import auction_day, month_end  # noqa: E402
from engine import synthetic_bars  # noqa: E402


def main():
    bars = synthetic_bars(days=260, seed=11)
    days = sorted(set(bars.index.date))
    ends = [d for d in days if d in month_sessions(d.year, d.month)[-3:]]
    auctions = set(days[5::17]) | {ends[0], ends[4]}          # two auction days fall on month-end days
    raw = b.treasury_calendar(bars, auctions)
    a, m = auction_day(bars, auctions), month_end(bars)
    assert raw.date.is_unique and list(raw.date) == sorted(raw.date)
    assert set(raw.date) == set(a.date) | set(m.date)
    for _, r in raw.iterrows():
        src = a if r.date in set(a.date) else m
        want = src[src.date == r.date].iloc[0]
        assert abs(r.ret - want.ret) < 1e-15 and r.trades == want.trades
        assert r.kind == ("auction" if r.date in set(a.date) else "month-end")
    assert raw[raw.date == ends[0]].kind.iloc[0] == "auction" and raw[raw.date == ends[0]].trades.iloc[0] == 2
    s1, s2 = b.summarise(raw, 0.0001, start=days[0], val=days[180]), b.summarise(raw, 0.0002, start=days[0], val=days[180])
    assert s1["develop"]["n"] + s1["validate"]["n"] == len(raw) == s1["both_periods"]["n"]
    assert s2["develop"]["mean_bps"] < s1["develop"]["mean_bps"]
    assert sum(s1["days_by_kind"].values()) == len(raw)
    print(f"OK: {len(raw)} days, {int((raw.kind == 'auction').sum())} auction and {int((raw.kind == 'month-end').sum())} month-end, "
          "each exactly the thirteenth-batch trade, no day counted twice.")


if __name__ == "__main__":
    main()
