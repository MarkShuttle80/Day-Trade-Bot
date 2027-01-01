"""Nineteenth research batch, 1 January 2027: two ideas from Mark's list of ten (numbers 19 and 20). Declared in
research/log.md before running. Develop and validate only: nothing from the lock-box is downloaded.

30-minute bars from January 2016, full 13-bar days only. Bar k opens at 09:30 plus 30k minutes. A signal is read
at a bar's close and filled at the next bar's open. Every position leaves at the open of the 15:30 bar.

A. Bond shock (idea 20, a delayed reaction in another market). Reason: people who trade utilities, property
   shares and gold are slow to take in a sharp move in long Treasuries, because it is not their market. The other
   side is whoever trades those in the half hour after the shock without looking at bonds.
   Signal: the first 30-minute bar of the day, closing between 10:00 and 14:30, in which TLT moves at least three
   times its average 30-minute move of the prior 20 sessions.
     (1) TLT up: long XLU and XLRE, short SPY, half the pot a side. TLT down: the reverse. 2 bp a round trip.
     (2) TLT up: long GLD. TLT down: short GLD. 1 bp a round trip.

B. Absorption (idea 19), as far as bars allow. Reason: a large resting order soaks up the day's buyers or sellers;
   once they are spent, price moves back. The true version needs every trade marked as a buy or a sell, which we
   do not have. The bar version: the day has already moved at least its usual amount from the open, then a bar
   trades at least 1.5 times its usual volume and moves no more than a third of its usual amount. Trade against
   the day's move. First such bar of the day, closing between 10:30 and 14:30. 1 bp a round trip.
     (3) SPY  (4) QQQ  (5) IWM

    python -u batch19.py --out results
"""
import argparse
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import report

SYMBOLS = ("TLT", "XLU", "XLRE", "SPY", "GLD", "QQQ", "IWM")
LOOK, LAST = 20, 12          # sessions of history for "usual"; the bar that opens at 15:30
SHOCK, LOUD, STILL = 3.0, 1.5, 1 / 3


def table(bars):
    """{'open','close','volume': DataFrame of date by bar 0..12} for full 13-bar sessions."""
    keep = [(d, g) for d, g in bars.groupby(bars.index.date) if len(g) == 13]
    return {c: pd.DataFrame([g[c].values for _, g in keep], index=[d for d, _ in keep], dtype=float)
            for c in ("open", "high", "low", "close", "volume") if c in bars.columns}


def usual(frame, look=LOOK):
    """Each bar's average over the prior `look` sessions. Today is never included."""
    return frame.rolling(look).mean().shift(1)


def bond_shock(tlt, longs, shorts=(), mult=SHOCK, detail=False):
    """One row per day traded. `longs` and `shorts` are tables bought and sold when TLT jumps up (and the reverse
    when it drops). With both sides the result is half of long minus short, so it is on the whole pot."""
    r = tlt["close"] / tlt["open"] - 1
    norm = r.abs().mean(axis=1).rolling(LOOK).mean().shift(1)
    rows, seen = [], {}
    for d in r.index:
        if not np.isfinite(norm.get(d, np.nan)) or any(d not in x["open"].index for x in (*longs, *shorts)):
            continue
        for k in range(0, 10):                       # bars closing 10:00 to 14:30
            if abs(r.at[d, k]) >= mult * norm[d]:
                side = 1.0 if r.at[d, k] > 0 else -1.0
                leg = lambda x: x["open"].at[d, LAST] / x["open"].at[d, k + 1] - 1
                up = float(np.mean([leg(x) for x in longs]))
                down = float(np.mean([leg(x) for x in shorts])) if shorts else 0.0
                rows.append((d, side * (up - down) / (2 if shorts else 1), 1))
                seen[d] = (k, side)
                break
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, seen) if detail else df


def absorption(t, loud=LOUD, still=STILL, detail=False):
    """One row per day traded: against the day's move after a loud bar that went nowhere."""
    r = (t["close"] / t["open"] - 1).abs()
    move = t["close"].div(t["open"][0], axis=0) - 1
    u_r, u_v, u_m = usual(r), usual(t["volume"]), usual(move.abs())
    rows, seen = [], {}
    for d in r.index:
        for k in range(1, 10):                       # bars closing 10:30 to 14:30
            a, b, c = u_r.at[d, k], u_v.at[d, k], u_m.at[d, k]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                break
            if t["volume"].at[d, k] >= loud * b and r.at[d, k] <= still * a and abs(move.at[d, k]) >= c:
                side = -1.0 if move.at[d, k] > 0 else 1.0
                rows.append((d, side * (t["open"].at[d, LAST] / t["open"].at[d, k + 1] - 1), 1))
                seen[d] = (k, side)
                break
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, seen) if detail else df


def same_bar_link(tlt, a, b=None):
    """Not a trade: how closely the target moves with TLT inside the same half hour. Shows whether there is a
    relationship for a delay to exist in."""
    x = (tlt["close"] / tlt["open"] - 1).stack()
    y = (a["close"] / a["open"] - 1).stack()
    if b is not None:
        y = y - (b["close"] / b["open"] - 1).stack()
    j = pd.concat([x, y], axis=1, join="inner").dropna()
    return round(float(j.corr().iloc[0, 1]), 3)


def fetch(symbols=SYMBOLS, last=None):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from zoneinfo import ZoneInfo
    NY = ZoneInfo("America/New_York")
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    first, last = datetime(2016, 1, 4, tzinfo=NY), (last or datetime(2025, 12, 29, tzinfo=NY)) - timedelta(minutes=1)
    data = {}
    for sym in symbols:
        for n in range(6):
            try:
                time.sleep(1.0)
                df = client.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(30, TimeFrameUnit.Minute),
                                                            start=first, end=last, feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
                df = df.droplevel(0)
                df.index = df.index.tz_convert(NY)
                df = df[["open", "high", "low", "close", "volume"]].astype(float).between_time("09:30", "15:30")
                data[sym] = table(df[~df.index.duplicated()])
                print(f"bars {sym} {len(data[sym]['open'])} days", flush=True)
                break
            except Exception as e:
                print(f"{sym} retry {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(30)
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    d = fetch()
    missing = [s for s in SYMBOLS if s not in d]
    if missing:
        raise SystemExit(f"no bars for {missing}")
    days = list(d["TLT"]["open"].index)
    assert max(days) < datetime(2025, 12, 29).date(), "lock-box data must not be loaded"
    dev_end = days[int(len(days) * 0.75)]
    out = [report("A1 bond shock: XLU and XLRE against SPY", bond_shock(d["TLT"], (d["XLU"], d["XLRE"]), (d["SPY"],)), 0.0002, dev_end),
           report("A2 bond shock: GLD", bond_shock(d["TLT"], (d["GLD"],)), 0.0001, dev_end)]
    out += [report(f"B absorption: {s}", absorption(d[s]), 0.0001, dev_end) for s in ("SPY", "QQQ", "IWM")]
    meta = dict(first=str(days[0]), last=str(days[-1]), days=len(days), develop_to=str(dev_end),
                same_bar_link=dict(sectors_less_spy=same_bar_link(d["TLT"], d["XLU"], d["SPY"]), gld=same_bar_link(d["TLT"], d["GLD"])))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch19.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", r["dev"], "| val", r["val"], "|", r["by_year"])


if __name__ == "__main__":
    main()
