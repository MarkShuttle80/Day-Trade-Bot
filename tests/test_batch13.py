"""Checks the thirteenth batch on made-up data. Run: python tests/test_batch13.py"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch13 as b
from test_batch9 import fine_walk_bars


def minute_walk(days=120, seed=3, noise=0.0004):
    rng, out, px = np.random.default_rng(seed), [], 400.0
    for d in pd.bdate_range("2022-01-03", periods=days):
        path = px * np.exp(np.cumsum(rng.normal(0, noise, (390, 5)).ravel())).reshape(390, 5)
        o = np.concatenate([[px], path[:-1, -1]])
        out.append(pd.DataFrame(dict(open=o, high=np.maximum(o, path.max(1)), low=np.minimum(o, path.min(1)), close=path[:, -1],
                                     volume=rng.integers(1e4, 1e5, 390)), index=pd.date_range(f"{d.date()} 09:30", periods=390, freq="1min", tz=b.TZ)))
        px = path[-1, -1]
    return pd.concat(out).astype(float)


def slow_cross(bars):
    """The cross rule written a second way: a plain loop over one price list, no shared code."""
    out, ema = {}, None
    for d, g in bars.groupby(bars.index.date):
        if b.early_close(d):
            continue
        pv = vol = 0.0
        was, pos, entry, ret, n = None, 0, 0.0, 0.0, 0
        for m, r in enumerate(g.itertuples()):
            if m == 380 and pos:
                ret += pos * (r.open / entry - 1); pos = 0
            if m % 3 == 0 and m >= 15 and m < 380 and was is not None and turned:
                if pos:
                    ret += pos * (r.open / entry - 1); pos = 0
                if m <= 360:
                    pos, entry, n = (1 if was else -1), r.open, n + 1
            pv += (r.high + r.low + r.close) / 3 * r.volume; vol += r.volume
            if m % 3 == 2:
                ema = r.close if ema is None else ema + 0.2 * (r.close - ema)
                now = ema > pv / vol
                turned, was = was is not None and now != was, now
        if n:
            out[d] = (ret, n)
    return out


def main():
    # calendar
    assert b.early_close(date(2024, 11, 29)) and b.early_close(date(2024, 12, 24)) and b.early_close(date(2023, 7, 3))
    assert not b.early_close(date(2026, 7, 2)) and not b.early_close(date(2024, 11, 22)) and not b.early_close(date(2020, 7, 2))
    r = b.report_days(date(2024, 1, 1), date(2024, 12, 31))
    assert date(2024, 1, 10) in r and date(2024, 1, 17) not in r and date(2024, 6, 19) not in r and date(2024, 7, 3) in r
    assert date(2024, 11, 27) in r and date(2024, 12, 25) not in r and all(d.weekday() == 2 for d in r)
    row = dict(security_term="9-Year 11-Month", original_security_term="10-Year", inflation_index_security="No", floating_rate="No",
               closing_time_comp="01:00 PM", auction_date="2024-02-07", offering_amt="42000000000")
    assert b.parse_auctions([row]) == {date(2024, 2, 7)}
    # a 3-year issue relabelled as a 10-year after its result, a test auction, and three ordinary exclusions
    for k, v in (("security_term", "3-Year"), ("offering_amt", "25000000"), ("security_term", "7-Year"),
                 ("inflation_index_security", "Yes"), ("closing_time_comp", "11:30 AM")):
        assert not b.parse_auctions([dict(row, **{k: v})]), (k, v)
    assert [b.years_offered(x) for x in ("10-Year", "19-Year 10-Month", "29-Year 11-Month", "7-Year", "2-Year", "")] == [10, 20, 30, None, None, None]

    bars = fine_walk_bars(days=700, seed=12)
    dates = sorted(set(bars.index.date))
    some = set(dates[::7])
    fns = dict(auction=lambda x: b.auction_day(x, some), month_end=b.month_end, oil=lambda x: b.oil_report(x, set(dates), 0.001))
    for name, fn in fns.items():
        full = fn(bars).set_index("date").ret.astype(float)
        assert len(full) > 40, name
        part = fn(bars[bars.index.date < dates[400]]).set_index("date").ret.astype(float)
        assert part.equals(full[full.index < dates[400]]), (name, "future days leak")
    # by hand, from clock times
    px = lambda d, t: bars.loc[pd.Timestamp(f"{d} {t}", tz=b.TZ), "open"]
    x = b.auction_day(bars, some).iloc[9]
    d = x.date
    assert abs(x.ret - (1 - px(d, "12:55") / px(d, "09:35") + px(d, "15:50") / px(d, "13:05") - 1)) < 1e-12 and x.trades == 2
    parts = sum(b.auction_day(bars, some, leg).ret.iloc[9] for leg in ("before", "after"))
    assert abs(parts - x.ret) < 1e-12
    for x in b.oil_report(bars, set(dates), 0.001).head(30).itertuples():
        move = bars.loc[pd.Timestamp(f"{x.date} 10:30", tz=b.TZ), "close"] / px(x.date, "10:30") - 1
        assert abs(move) >= 0.001 and abs(x.ret + np.sign(move) * (px(x.date, "11:00") / px(x.date, "10:35") - 1)) < 1e-12
    halted = bars.drop(bars.loc[f"{d} 09:35":f"{d} 09:45"].index)       # a halt moves the fill to the next bar
    y = b.auction_day(halted, {d}).iloc[0]
    assert abs(y.ret - (1 - px(d, "12:55") / px(d, "09:50") + px(d, "15:50") / px(d, "13:05") - 1)) < 1e-12
    m = b.month_end(bars)
    assert m.groupby([pd.Timestamp(d).to_period("M") for d in m.date]).size().max() == 3
    assert len(m) + len(b.month_end(bars, others=True)) == len(b.sessions(bars))

    w = minute_walk()
    got = b.ema_vwap_cross(w)
    want = slow_cross(w)
    assert set(got.date) == set(want), "the two versions trade on different days"
    assert all(abs(g.ret - want[g.date][0]) < 1e-10 and g.trades == want[g.date][1] for g in got.itertuples())
    md = sorted(set(w.index.date))
    part = b.ema_vwap_cross(w[w.index.date < md[60]])
    assert np.allclose(part.ret.astype(float), got[got.date < md[60]].ret.astype(float))
    holes = w.drop(w.index[[1000, 1500, 2001]])
    assert len(b.minute_days(holes)) == len(b.minute_days(w))

    ts = {}
    for name in fns:
        r = []
        for s in range(70, 74):
            y = fine_walk_bars(days=700, seed=s)
            ds = sorted(set(y.index.date))
            r.append(dict(auction=lambda: b.auction_day(y, set(ds)), month_end=lambda: b.month_end(y), oil=lambda: b.oil_report(y, set(ds), 0.001))[name]().ret.astype(float))
        r = pd.concat(r)
        ts[name] = r.mean() / r.std() * len(r) ** 0.5
    r = pd.concat([b.ema_vwap_cross(minute_walk(seed=s)).ret.astype(float) for s in range(5)])
    ts["cross"] = r.mean() / r.std() * len(r) ** 0.5
    assert all(abs(t) < 3 for t in ts.values()), ts
    print(f"OK: thirteenth batch has no look-ahead, matches hand checks and a second version, no bias on random data ({ {k: round(float(v), 2) for k, v in ts.items()} }).")


if __name__ == "__main__":
    main()
