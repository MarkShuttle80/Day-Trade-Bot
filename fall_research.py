"""Recovery desk scoping test: what happens after a large-cap stock falls 20% in three months?

    python fall_research.py --out results

Rule, declared before running: a stock in the S&P 500 list closes 20% or more below its close
63 trading days earlier. Buy at the next day's close, hold 252 trading days. At least 63 days
between signals in the same stock. Compared with holding SPY over the same dates.
Caveat: today's index list is used for the whole period, so companies that failed or were
dropped are missing. That flatters the result.
"""
import argparse
import json
import math
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

DROP, LOOKBACK, HOLD, SPLIT = 0.20, 63, 252, "2021-01-01"


def fetch(tickers):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    end = datetime.now(timezone.utc) - timedelta(days=1)
    frames = []
    for i in range(0, len(tickers), 50):
        group = tickers[i:i + 50]
        for attempt in range(3):
            try:
                df = client.get_stock_bars(StockBarsRequest(
                    symbol_or_symbols=group, timeframe=TimeFrame.Day, start=datetime(2016, 1, 4, tzinfo=timezone.utc),
                    end=end, feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
                frames.append(df["close"].unstack(0))
                break
            except Exception as e:
                print(f"chunk {i}: {str(e)[:100]}", flush=True)
                time.sleep(10)
        time.sleep(0.5)
    wide = pd.concat(frames, axis=1)
    wide.index = pd.to_datetime(wide.index).tz_convert("America/New_York").normalize().tz_localize(None)
    return wide[~wide.index.duplicated()].sort_index()


def analyse(wide):
    spy = wide["SPY"]
    events = []
    for t in wide.columns:
        if t == "SPY":
            continue
        s = wide[t].dropna()
        if len(s) < LOOKBACK + HOLD + 5:
            continue
        chg = s / s.shift(LOOKBACK) - 1
        last = -10**9
        for i in range(LOOKBACK, len(s) - 1 - HOLD):
            if chg.iloc[i] <= -DROP and i - last >= LOOKBACK:
                last = i
                buy, sell = s.index[i + 1], s.index[i + 1 + HOLD]
                r = s.iloc[i + 1 + HOLD] / s.iloc[i + 1] - 1
                b = spy.get(sell, np.nan) / spy.get(buy, np.nan) - 1
                events.append((t, buy, r, b))
    ev = pd.DataFrame(events, columns=["ticker", "date", "ret", "spy"]).dropna()
    ev["excess"] = ev["ret"] - ev["spy"]

    def block(d):
        if len(d) < 10:
            return dict(events=len(d))
        cohorts = d.groupby(d["date"].dt.to_period("M"))["excess"].mean()   # signals cluster in sell-offs
        t = cohorts.mean() / (cohorts.std() / math.sqrt(len(cohorts))) if len(cohorts) > 2 else 0.0
        return dict(events=len(d), tickers=int(d.ticker.nunique()), months_with_signals=len(cohorts),
                    median_return=round(float(d.ret.median()), 4), mean_return=round(float(d.ret.mean()), 4),
                    median_spy_same_dates=round(float(d.spy.median()), 4),
                    median_excess=round(float(d.excess.median()), 4), mean_excess=round(float(d.excess.mean()), 4),
                    share_beat_spy=round(float((d.excess > 0).mean()), 3),
                    share_ended_higher=round(float((d.ret > 0).mean()), 3),
                    share_fell_further_20pct=round(float((d.ret <= -0.2).mean()), 3),
                    t_by_month=round(float(t), 2))
    return dict(rule=f"fall of {DROP:.0%} over {LOOKBACK} days, buy next close, hold {HOLD} days",
                first=str(ev.date.min().date()) if len(ev) else None, last=str(ev.date.max().date()) if len(ev) else None,
                all=block(ev), develop=block(ev[ev.date < SPLIT]), validate=block(ev[ev.date >= SPLIT]),
                by_year={str(y): block(g) for y, g in ev.groupby(ev.date.dt.year)})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    tickers = [t.strip().replace("-", ".") for t in open("sip/universe.txt") if t.strip() and not t.startswith("#")]
    res = analyse(fetch(tickers + ["SPY"]))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "fall_research.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("rule", "first", "last", "all", "develop", "validate")}, indent=1))


if __name__ == "__main__":
    main()
