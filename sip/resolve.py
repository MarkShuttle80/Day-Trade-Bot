"""Settles the stocks-in-play result with 1-minute bars.

With 5-minute bars the desk's back-test cannot tell whether a trade's stop was hit in the same bar it
was entered, and the answer swings from heavily negative to positive on that one assumption. This
replays every shortlisted trade (top 20, stop 0.10 ATR) on 1-minute bars, where the gap is far smaller.

    python sip/resolve.py --trades results/sip_trades_top20.csv --out results/sip_resolved.txt
"""
import argparse
import math
import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

NY = ZoneInfo("America/New_York")
COST = 0.0006


def main():
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    p = argparse.ArgumentParser()
    p.add_argument("--trades", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int, default=0)
    a = p.parse_args()
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    trades = pd.read_csv(a.trades, parse_dates=["day"])
    if a.limit:
        trades = trades.tail(a.limit)
    rows, missing = [], 0
    for n, t in enumerate(trades.itertuples()):
        day = t.day.date()
        start = datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY)
        df = None
        for attempt in range(3):
            try:
                df = client.get_stock_bars(StockBarsRequest(
                    symbol_or_symbols=t.ticker, timeframe=TimeFrame.Minute, start=start,
                    end=start.replace(hour=16, minute=0), feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
                break
            except Exception:
                time.sleep(5)
        time.sleep(0.31)
        if df is None or df.empty:
            missing += 1
            continue
        b = df.droplevel(0)
        b.index = b.index.tz_convert("America/New_York")
        opening, later = b[b.index < start.replace(minute=35)], b[b.index >= start.replace(minute=35)]
        if opening.empty or later.empty:
            missing += 1
            continue
        level, dist = float(opening["high"].max()), float(t.entry - t.stop)
        hit = later[later["high"] > level]
        if hit.empty or dist <= 0:
            continue  # the 5-minute test entered on a touch this finer data does not confirm
        eb = hit.iloc[0]
        fill = max(float(eb["open"]), level)
        stop = fill - dist
        after = later[later.index > hit.index[0]]
        out = {}
        for case in ("cautious", "generous"):   # the entry minute itself is still ambiguous, but only one minute
            in_bar = eb["low"] <= stop if case == "cautious" else eb["close"] <= stop
            if in_bar:
                exit_px = stop
            else:
                hits = after[after["low"] <= stop]
                exit_px = min(stop, float(hits["open"].iloc[0])) if not hits.empty else float(b["close"].iloc[-1])
            out[case] = (exit_px - fill - COST * fill) / dist
        rows.append((t.day, t.ticker, out["cautious"], out["generous"]))
        if n % 500 == 0:
            print(f"{n}/{len(trades)}", flush=True)
    r = pd.DataFrame(rows, columns=["day", "ticker", "cautious", "generous"])
    lines = [f"Stocks in play resolved on 1-minute bars: top 20 by relative volume, stop 0.10 ATR, cost {COST:.2%}",
             f"{len(r)} trades replayed, {missing} without 1-minute data, of {len(trades)} from the 5-minute test"]
    for case in ("cautious", "generous"):
        d = r.groupby("day")[case].mean()
        mid = d.index[len(d) // 2]
        for name, s in (("all", d), ("first half", d[d.index < mid]), ("second half", d[d.index >= mid])):
            tt = s.mean() / (s.std() / math.sqrt(len(s))) if len(s) > 2 and s.std() > 0 else 0.0
            lines.append(f"{case:9} {name:12} {len(s)} days, mean {s.mean():+.3f}R a day, t {tt:.2f}")
        lines.append(f"{case:9} win rate {(r[case] > 0).mean():.0%}, average {r[case].mean():+.3f}R a trade")
    open(a.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
