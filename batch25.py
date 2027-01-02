"""Twenty-fifth research batch, 2 January 2027: does the bounce work on funds listed in London?

Mark asked whether the desk can work UK markets so its day starts earlier. Our broker (Alpaca) lists US shares only.
Trading 212's API covers Invest and Stocks ISA accounts, buys only, and has a practice mode, and the bounce rules
only ever buy. So the first question is whether the idea exists in London-listed funds, on their own London closes.

Free daily prices (Yahoo), adjusted for dividends. Develop on every year before 2016, validate on 2016 to
28 December 2025. Costs 10 bp a round trip before 2016 and 5 bp after: London fund spreads are wider than New York's,
and there is no stamp duty on these funds. Declared in research/log.md before running; nothing from 29 December 2025
on is kept.

  ISF.L   iShares Core FTSE 100 (UK shares, in pounds)
  IUSA.L  iShares Core S&P 500, London line (US shares priced in pounds at the London close, 16:30 UK)
  EQQQ.L  Invesco Nasdaq-100, London line
Rules, unchanged from the passes: the RSI(2) bounce (R) and three falls and a bounce (F). Six tests.

London prices from this source carry bad ticks (a price out by 100, a day repeated). A day is dropped when its close
is more than 20% from both the day before and the day after. The count dropped is reported.

    python -u batch25.py --out results
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from batch22 import rsi_bounce, three_falls
from batch24 import LOCKBOX_START, judge
from decades import fetch
import batch24

FUNDS = ("ISF.L", "IUSA.L", "EQQQ.L")


def clean(d):
    """Drop single-day bad ticks and days with no range information. Returns (frame, days dropped)."""
    c = d["close"]
    up, down = c / c.shift(1) - 1, c / c.shift(-1) - 1
    bad = (up.abs() > 0.20) & (down.abs() > 0.20) & (np.sign(up) == np.sign(down))
    odd = (d["high"] < d[["open", "close"]].max(axis=1) * 0.999) | (d["low"] > d[["open", "close"]].min(axis=1) * 1.001)
    keep = ~(bad | odd)
    return d[keep], int((~keep).sum())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    batch24.OLD_COST, batch24.NEW_COST = 0.0010, 0.0005
    out = []
    for s in FUNDS:
        raw = fetch(s)
        raw = raw[[t < LOCKBOX_START for t in raw.index]]
        d, dropped = clean(raw)
        print(f"{s}: {len(d)} days from {d.index[0]} to {d.index[-1]}, {dropped} dropped as bad ticks", flush=True)
        for tag, rule in (("R RSI(2) bounce", rsi_bounce), ("F three falls and a bounce", three_falls)):
            r = judge(f"{tag}, {s}", d, rule(d))
            r.update(fund=s, days=len(d), first_day=str(d.index[0]), dropped=dropped)
            out.append(r)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch25.json").write_text(json.dumps(out, indent=1, default=float))
    f = lambda x: f"{x['mean_bps']:+} bps (t {x['t']}, {x['n']}), worst {x['worst_trade_pct']}%, deepest fall {x['deepest_fall_pct']}%, above market {x['above_market_bps']} (t {x['above_market_t']})"
    for r in out:
        print(f"{r['name']} | develop {f(r['develop'])} | validate {f(r['validate'])} | clears {r['clears']}", flush=True)


if __name__ == "__main__":
    main()
