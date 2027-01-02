"""Twenty-sixth research batch, 2 January 2027: two UK day trades that free data can test.

The bounce failed in London (batch 25), but that was one idea. A London DAY trade, in at the 08:00 open and out at
the 16:30 close, can be tested on free daily prices because it needs only the open and the close. London opens after
a whole US evening and an Asian night, so the open is where the overnight news lands:

  G  gap down, then buy: the fund opens lower than yesterday's close by at least its usual gap. Buy the open, sell
     the close. Reason: the open overshoots on thin early books and the day gives some back.
  U  gap up, then buy: it opens higher by at least its usual gap. Buy the open, sell the close. Reason: the opposite
     story, that overnight strength carries through the London day.
Both only buy, as a Stocks ISA must. "Usual" is the average absolute gap of the prior 20 sessions.

  ISF.L   iShares Core FTSE 100          MIDD.L  iShares FTSE 250 (more domestic, less tied to the US evening)
Four tests. Develop on every year before 2016 at 10 bp a round trip, validate on 2016 to 28 December 2025 at 5 bp.
Declared in research/log.md before running. One warning on the data: the "open" in a free daily file is the first
recorded trade, which for a fund can be a few minutes after 08:00 and at a wide spread.

    python -u batch26.py --out results
"""
import argparse
import json
from pathlib import Path

import pandas as pd

import batch24
from batch24 import LOCKBOX_START, judge
from batch25 import clean
from decades import fetch

FUNDS = ("ISF.L", "MIDD.L")
LOOK = 20


def gap_day(d, side):
    """side -1: trade days that open at least the usual gap BELOW yesterday's close; +1: above. Buy open, sell close."""
    gap = d["open"] / d["close"].shift(1) - 1
    usual = gap.abs().rolling(LOOK).mean().shift(1)
    pick = (gap <= -usual) if side < 0 else (gap >= usual)
    pick &= usual.notna() & (usual > 0)
    r = (d["close"] / d["open"] - 1)[pick]
    return pd.DataFrame(dict(date=list(r.index), ret=r.values, trades=1, held=0))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    batch24.OLD_COST, batch24.NEW_COST = 0.0010, 0.0005
    out = []
    for s in FUNDS:
        raw = fetch(s)
        d, dropped = clean(raw[[t < LOCKBOX_START for t in raw.index]])
        same = float((d["open"] == d["close"].shift(1)).mean())
        print(f"{s}: {len(d)} days from {d.index[0]}, {dropped} dropped; open equal to the prior close on {same:.1%} of days", flush=True)
        for tag, side in (("G gap down, buy the open", -1), ("U gap up, buy the open", 1)):
            r = judge(f"{tag}, {s}", d, gap_day(d, side))
            r.update(fund=s, first_day=str(d.index[0]), dropped=dropped, open_equals_prior_close=round(same, 3))
            out.append(r)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch26.json").write_text(json.dumps(out, indent=1, default=float))
    f = lambda x: f"{x['mean_bps']:+} bps (t {x['t']}, {x['n']}), win {x['win']:.0%}, worst {x['worst_trade_pct']}%, deepest fall {x['deepest_fall_pct']}%"
    for r in out:
        print(f"{r['name']} | develop {f(r['develop'])} | validate {f(r['validate'])} | clears {r['clears']}", flush=True)


if __name__ == "__main__":
    main()
