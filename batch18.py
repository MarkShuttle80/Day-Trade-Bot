"""Eighteenth research batch, 1 January 2027: the Treasury calendar, the two TLT near misses taken together.
Declared in research/log.md before running. Develop and validate only: the price file is cut at the lock-box as it
is read.

Mark asked whether near misses can be combined or changed to help them pass. Changing a failed rule's settings until
it passes is tuning and is not done here. Joining two unchanged rules that share one reason is a fair new idea, on
three conditions: it is counted as a new attempt, it is said plainly that it was formed AFTER both parts were seen
(so its develop figure flatters it), and the only honest test left is the lock-box, opened once.

The shared reason: on known dates a price-insensitive flow hits long Treasuries. Before a long-bond auction dealers
sell to make room and buy back after it; in the last three sessions of a month index funds must buy to lengthen.

Rule, on TLT, both parts exactly as tested in the thirteenth batch:
  - a 10, 20 or 30-year auction day: short 09:35 to 12:55, long 13:05 to 15:50 (two trades);
  - otherwise one of the last three sessions of the month: long 09:35 to 15:50 (one trade);
  - a day that is both takes the auction trade only.
1 bp a trade as tested; 2 bp a trade is reported beside it because TLT's one-cent spread is nearer that today.

    python batch13.py --dates && python batch18.py --data data --out results
"""
import argparse
import json
from datetime import date
from pathlib import Path

import pandas as pd

from batch7 import after_costs
from batch13 import LONG, auction_day, month_end
from engine import load_bars
from research import LOCKBOX_START, stats


def treasury_calendar(bars, auctions):
    """One row per day traded: the auction trade on auction days, else the month-end trade on month-end days."""
    a = auction_day(bars, auctions)
    m = month_end(bars)
    m = m[~m.date.isin(set(a.date))]
    out = pd.concat([a.assign(kind="auction"), m.assign(kind="month-end")], ignore_index=True)
    return out.sort_values("date").reset_index(drop=True)


def summarise(raw, cost, start=LONG[0], val=LONG[1]):
    net = after_costs(raw, cost)
    net["ret"] = net["ret"].astype(float)
    net = net[net.date >= start]
    st = {k: dict(stats(part["ret"]), trades=int(part["trades"].sum()))
          for k, part in dict(develop=net[net.date < val], validate=net[net.date >= val]).items()}
    every = stats(net["ret"])
    years = {int(y): round(float(v) * 1e4, 1) for y, v in net["ret"].groupby(net["date"].map(lambda d: d.year)).mean().items()}
    clears = bool(st["develop"]["t"] > 2.5 and st["develop"]["n"] >= 100 and st["validate"]["mean_bps"] > 0)
    return dict(st, both_periods=every, clears=clears, by_year=years,
                days_by_kind=raw[raw.date >= start]["kind"].value_counts().to_dict())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    tlt = load_bars(Path(a.data) / "TLT.csv")
    tlt = tlt[tlt.index.date < LOCKBOX_START]
    auctions = {date.fromisoformat(x) for x in json.loads((Path(a.data) / "auctions.json").read_text())}
    raw = treasury_calendar(tlt, auctions)
    out = dict(meta=dict(lockbox_from=str(LOCKBOX_START), develop_to=str(LONG[1]), auctions=len(auctions)),
               at_1bp=summarise(raw, 0.0001), at_2bp=summarise(raw, 0.0002))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch18.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main()
