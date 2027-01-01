"""Open the lock-box ONCE for the Treasury calendar rule (batch 18) and record the verdict under rule 12.

    python batch13.py --dates && python lockbox18.py --data data --out results

It refuses to run if results/lockbox.json already holds this candidate. Before opening, it re-derives the develop
and validate days with a second, separately written version of the rule and stops if the two disagree.
Rule 12: develop t above 2.5, validate positive, lock-box positive, and t above 3 across all three periods together.
"""
import argparse
import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from batch13 import TREASURY, early_close, parse_auctions
from batch18 import treasury_calendar
from engine import load_bars
from research import LOCKBOX_START, stats

NAME = "Treasury calendar TLT"
COST = 0.0001          # a trade, as declared
START, VAL = date(2016, 1, 1), date(2023, 1, 1)


def second_opinion(bars, auctions):
    """The same rule written a different way: {date: (return before costs, trades)}."""
    by_day = {d: g for d, g in bars.groupby(bars.index.date)}
    months = {}
    for d in sorted(by_day):
        months.setdefault((d.year, d.month), []).append(d)
    final = max(months)                 # the data may stop part way through its last month: leave that month out
    last_three = {d for k, ds in months.items() if k != final for d in ds[-3:]}
    out = {}
    for d, g in by_day.items():
        if early_close(d):
            continue
        px = lambda hhmm: g["open"][g.index.strftime("%H:%M") >= hhmm]
        if d in auctions:
            legs = [px(t) for t in ("09:35", "12:55", "13:05", "15:50")]
            if all(len(x) for x in legs):
                a, b, c, e = (x.iloc[0] for x in legs)
                out[d] = ((a - b) / a + (e - c) / c, 2)
        elif d in last_three and len(g) == 78:
            o = g["open"].values
            out[d] = (o[76] / o[1] - 1, 1)
    return out


def lockbox_auctions():
    q = {"fields": "auction_date,security_type,security_term,original_security_term,inflation_index_security,"
                   "floating_rate,closing_time_comp,offering_amt",
         "filter": f"auction_date:gte:{LOCKBOX_START},security_type:in:(Note,Bond)", "page[size]": "5000"}
    with urllib.request.urlopen(f"{TREASURY}?{urllib.parse.urlencode(q)}", timeout=60) as r:
        got = json.load(r)
    return parse_auctions(got["data"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    book = Path(a.out) / "lockbox.json"
    opened = json.loads(book.read_text()) if book.exists() else {}
    if NAME in opened:
        raise SystemExit(f"The lock-box has already been opened for {NAME}. It opens once.")
    bars = load_bars(Path(a.data) / "TLT.csv")
    seen = bars[bars.index.date < LOCKBOX_START]
    old = {date.fromisoformat(x) for x in json.loads((Path(a.data) / "auctions.json").read_text())}

    # 1. Independent re-check on the data already seen. Nothing from the lock-box is read yet.
    first = treasury_calendar(seen, old)
    first = first[first.date >= START]
    again = second_opinion(seen, old)
    again = {d: v for d, v in again.items() if d >= START}
    final = max((d.year, d.month) for d in set(seen.index.date))
    a_days = {d for d in first.date if (d.year, d.month) != final or d in old}
    b_days = set(again)
    worst = max((abs(float(r.ret) - again[r.date][0]) for r in first.itertuples() if r.date in again), default=0.0)
    check = dict(days_first=len(a_days), days_second=len(b_days), only_first=sorted(map(str, a_days - b_days))[:10],
                 only_second=sorted(map(str, b_days - a_days))[:10], largest_gap_bps=round(worst * 1e4, 4))
    print("independent check:", json.dumps(check), flush=True)
    if len(a_days ^ b_days) > 1 or worst > 1e-9:
        (Path(a.out) / "lockbox18_check.json").write_text(json.dumps(check, indent=1))
        raise SystemExit("The two versions of the rule disagree. Lock-box NOT opened.")

    # 2. Open the lock-box.
    box = bars[bars.index.date >= LOCKBOX_START]
    new = lockbox_auctions()
    raw = treasury_calendar(box, new)
    net = (raw["ret"].astype(float) - COST * raw["trades"])
    seen_net = first["ret"].astype(float) - COST * first["trades"]
    dev, val = seen_net[first.date < VAL], seen_net[first.date >= VAL]
    lb, allp = stats(net), stats(pd.concat([seen_net, net], ignore_index=True))
    passed = bool(stats(dev)["t"] > 2.5 and stats(val)["mean_bps"] > 0 and lb["mean_bps"] > 0 and allp["t"] > 3)
    net2 = raw["ret"].astype(float) - 0.0002 * raw["trades"]
    rec = dict(lb, first_day=str(raw.date.min()), last_day=str(raw.date.max()), combined_t=allp["t"], combined_days=allp["n"],
               passed=passed, develop=stats(dev), validate=stats(val), at_2bp=stats(net2),
               days_by_kind=raw["kind"].value_counts().to_dict(), auctions_in_lockbox=len(new),
               by_kind_bps={k: round(float(v) * 1e4, 2) for k, v in net.groupby(raw["kind"]).mean().items()},
               formed_after_the_fact=True, independent_check=check)
    opened[NAME] = rec
    book.write_text(json.dumps(opened, indent=1, default=float))
    print(NAME, json.dumps(rec, default=float))


if __name__ == "__main__":
    main()
