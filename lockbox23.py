"""Open the lock-box ONCE for weak closes in 13 country funds (batch 23, C2) and record the verdict under rule 12.

    python -u lockbox23.py --out results

C2 only. C1 (the one-day exit) is the same idea and was the weaker of the two, so its lock-box stays shut.
It refuses if results/lockbox.json already holds the entry. Before the lock-box year is used, a second, separately
written version of the rule is run on the data already seen and must give the same daily results.
Rule 12: develop t above 2.5 on 100 or more trades, validate positive, lock-box positive, and t above 3 across
all three periods together, at the declared 4 bp a round trip.
"""
import argparse
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

import batch23
from batch12 import stats

NAME = "Weak closes in 13 country funds (C2)"
COST, NY = 0.0004, ZoneInfo("America/New_York")
LOCKBOX_START = date(2025, 12, 29)
LAST_DAY = date(2026, 12, 31)


def second_opinion(funds, below=0.10, above=0.5, cost=COST):
    """The same rule written again with plain loops over trades: {date: result on the whole pot}, purchases [dates]."""
    day, buys = {}, []
    for d in funds.values():
        rows = [(x, float(r.high), float(r.low), float(r.close)) for x, r in d.iterrows()]
        holding = False
        for i, (x, hi, lo, cl) in enumerate(rows):
            where = (cl - lo) / (hi - lo) if hi > lo else 0.5
            if holding:
                day[x] = day.get(x, 0.0) + cl / rows[i - 1][3] - 1.0
                if where > above:
                    day[x] -= cost / 2
                    holding = False
            elif where < below:
                day[x] = day.get(x, 0.0) - cost / 2
                holding = True
                buys.append(x)
    return {x: v / len(funds) for x, v in day.items()}, sorted(buys)


def same_days(rows, again, tol=1e-12):
    a = dict(zip(rows.date, rows.ret))
    return all(abs(a.get(x, 0.0) - again.get(x, 0.0)) < tol for x in set(a) | set(again))


def verdict(rows, buys, dev_end):
    part = lambda lo, hi: rows.ret[[(lo is None or x >= lo) and (hi is None or x < hi) for x in rows.date]]
    dev, val, box = part(None, dev_end), part(dev_end, LOCKBOX_START), part(LOCKBOX_START, None)
    sd, sv, sb, sa = stats(dev), stats(val), stats(box), stats(rows.ret)
    n = sum(x < dev_end for x in buys)
    ok = bool(sd["t"] > 2.5 and n >= 100 and sv["mean_bps"] > 0 and sb["mean_bps"] > 0 and sa["t"] > 3)
    return dict(sb, combined_t=sa["t"], passed=ok, develop=sd, validate=sv, purchases_develop=n,
                purchases_lockbox=sum(x >= LOCKBOX_START for x in buys), purchases_total=len(buys))


def load(client, sym, end):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    df = batch23._ask(lambda: client.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame.Day, start=datetime(2016, 1, 4, tzinfo=NY),
                                                                     end=end, feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df.droplevel(0), sym)
    if df is None or df.empty:
        raise SystemExit(f"no bars for {sym}: lock-box NOT opened")
    df.index = [x.date() for x in df.index.tz_convert(NY)]
    return df[~df.index.duplicated()][["open", "high", "low", "close"]].astype(float)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    path = Path(a.out) / "lockbox.json"
    opened = json.loads(path.read_text()) if path.exists() else {}
    if NAME in opened:
        raise SystemExit("The lock-box has already been opened for this rule. It opens once.")
    from alpaca.data.historical import StockHistoricalDataClient
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])

    # 1. Only data already seen: the second version must agree, and the develop and validate result must be the one reported.
    seen = {s: load(client, s, datetime(2025, 12, 29, tzinfo=NY) - timedelta(minutes=1)) for s in batch23.COUNTRIES}
    rows, _, _ = batch23.book(seen, COST, above=0.5)
    again, buys = second_opinion(seen)
    days = sorted(set().union(*[set(d.index) for d in seen.values()]))
    dev_end = days[int(len(days) * 0.75)]
    told = next(r for r in json.loads((Path(a.out) / "batch23.json").read_text())["results"] if r["strategy"].startswith("C2"))
    now = stats(rows.ret[[x < dev_end for x in rows.date]])
    check = dict(identical=same_days(rows, again), days=len(rows), purchases=len(buys), develop_to=str(dev_end), develop_t_now=now["t"], develop_t_reported=told["dev"]["t"])
    print("independent check on data already seen:", json.dumps(check), flush=True)
    if not check["identical"] or abs(now["t"] - told["dev"]["t"]) > 0.05:
        raise SystemExit("the versions disagree: lock-box NOT opened")

    # 2. Open it.
    full = {s: load(client, s, datetime(2027, 1, 1, tzinfo=NY)) for s in batch23.COUNTRIES}
    assert all(d.index[-1] == LAST_DAY for d in full.values()), {s: str(d.index[-1]) for s, d in full.items()}
    for f in seen:                                            # the second download must hold the same history as the first
        old = full[f][[x < LOCKBOX_START for x in full[f].index]]
        assert list(old.index) == list(seen[f].index) and np.allclose(old.close.pct_change().dropna(), seen[f].close.pct_change().dropna(), atol=2e-4), f
    rows, _, extra = batch23.book(full, COST, above=0.5)
    again, buys = second_opinion(full)
    assert same_days(rows, again)
    rec = verdict(rows, buys, dev_end)
    box = lambda x: x.ret[[z >= LOCKBOX_START for z in x.date]]
    rec.update(first_day=str(LOCKBOX_START), last_day=str(LAST_DAY), at_8bp=stats(box(batch23.book(full, 0.0008, above=0.5)[0])),
               before_costs=stats(box(batch23.book(full, 0.0, above=0.5)[0])), above_usual=stats(box(extra)),
               worst_day_pct=round(float(rows.ret.min() * 100), 2), holds_overnight=True, independent_check=check)
    by_fund = {}
    for s, d in full.items():
        r, _, _ = batch23.book({s: d}, COST, above=0.5)
        by_fund[s] = round(float(box(r).sum() * 100), 1)
    rec["lockbox_total_pct_by_fund"] = by_fund
    opened[NAME] = rec
    path.write_text(json.dumps(opened, indent=1, default=float))
    print(NAME, json.dumps(rec, default=float), flush=True)


if __name__ == "__main__":
    main()
