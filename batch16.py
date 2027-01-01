"""Sixteenth research batch, 1 January 2027: the end-of-day reversal in individual shares. Declared in
research/log.md before running. Develop and validate only: nothing from the lock-box is downloaded.

Reason: a 2025 study (Baltussen, Da and Soebhag, "End-of-day reversal") finds that a share's return over the early
part of the day NEGATIVELY predicts its return against other shares in the last half hour, separately from the
index's own late-day momentum. They attribute it to retail investors buying the day's attention-grabbing winners
early, and to short-sellers cutting risk before the close. The other side is whoever chased the day's move.

Rule: about 120 large US shares, 30-minute bars from January 2016. At 15:30 rank shares on their return so far.
Buy the bottom tenth, short the top tenth, equal weight, and leave at the close. 4 bp a round trip.
  (1) ranked on the return from the prior close to 15:30 (overnight included, as in the study);
  (2) ranked on the return from today's open to 15:30.

    python -u batch16.py --out results
"""
import argparse
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from batch15 import report, slots
from news_moves import UNIVERSE

COST, TENTH = 0.0004, 0.10


def end_of_day_reversal(day_slots, sessions, since="prior close", tenth=TENTH, detail=False):
    """One row per day: half of (losers minus winners) over the last half hour. The ranking uses prices up to the
    15:30 open only."""
    rows, picks = [], {}
    for i, d in enumerate(sessions):
        if i == 0:
            continue
        p = sessions[i - 1]
        score = {}
        for t, s in day_slots.items():
            if d in s and (since == "open" or p in s):
                base = s[d]["09:30"][0] if since == "open" else s[p]["15:30"][1]
                score[t] = s[d]["15:30"][0] / base - 1
        n = int(len(score) * tenth)
        if n < 5:
            continue
        ranked = sorted(score, key=lambda t: (score[t], t))
        losers, winners = ranked[:n], ranked[-n:]
        last = lambda t: day_slots[t][d]["15:30"][1] / day_slots[t][d]["15:30"][0] - 1
        rows.append((d, float(np.mean([last(t) for t in losers]) - np.mean([last(t) for t in winners])) / 2, 1))
        picks[d] = (tuple(losers), tuple(winners))
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, picks) if detail else df


def main():
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from zoneinfo import ZoneInfo
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    NY = ZoneInfo("America/New_York")
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    first, last = datetime(2016, 1, 4, tzinfo=NY), datetime(2025, 12, 29, tzinfo=NY) - timedelta(minutes=1)
    data = {}
    for i, sym in enumerate(UNIVERSE):
        for n in range(4):
            try:
                time.sleep(0.35)
                df = client.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(30, TimeFrameUnit.Minute),
                                                            start=first, end=last, feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
                if df is not None and len(df):
                    df = df.droplevel(0)
                    df.index = df.index.tz_convert(NY)
                    df = df[["open", "close"]].astype(float).between_time("09:30", "15:30")
                    data[sym] = slots(df[~df.index.duplicated()])
                break
            except Exception as e:
                print(f"{sym} retry {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(15)
        if i % 20 == 0:
            print(f"bars {i}/{len(UNIVERSE)} {sym}", flush=True)
    sessions = sorted(set().union(*[set(s) for s in data.values()]))
    dev_end = sessions[int(len(sessions) * 0.75)]
    out = [report("End-of-day reversal: ranked from the prior close to 15:30", end_of_day_reversal(data, sessions), COST, dev_end),
           report("End-of-day reversal: ranked from the open to 15:30", end_of_day_reversal(data, sessions, "open"), COST, dev_end)]
    meta = dict(shares=len(data), first=str(sessions[0]), last=str(sessions[-1]), develop_to=str(dev_end))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch16.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", r["dev"], "| val", r["val"], "|", r["by_year"])


if __name__ == "__main__":
    main()
