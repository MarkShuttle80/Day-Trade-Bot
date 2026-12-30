"""Download 5-minute bars for the S&P 500 from Alpaca for the stocks-in-play back-test.

    python sip/fetch_universe.py --out data_sip

Writes gz CSVs (datetime in New York time, ticker, open, high, low, close, volume) in the layout
the day trade desk's dt_sip_backtest.py reads. Stops before the lock-box (29 December 2025).
"""
import argparse
import os
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

NY = ZoneInfo("America/New_York")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data_sip")
    p.add_argument("--start", default="2024-01-02")
    p.add_argument("--end", default="2025-12-27")
    p.add_argument("--chunk", type=int, default=10)
    p.add_argument("--limit", type=int, default=0, help="only the first N tickers, for a quick check")
    a = p.parse_args()
    tickers = [t.strip().replace("-", ".") for t in open(Path(__file__).parent / "universe.txt")
               if t.strip() and not t.startswith("#")]
    if a.limit:
        tickers = tickers[:a.limit]
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    start = datetime.fromisoformat(a.start).replace(tzinfo=NY)
    end = datetime.fromisoformat(a.end).replace(hour=23, tzinfo=NY)
    Path(a.out).mkdir(exist_ok=True)
    rows = failed = 0
    for i in range(0, len(tickers), a.chunk):
        group = tickers[i:i + a.chunk]
        for attempt in range(3):
            try:
                req = StockBarsRequest(symbol_or_symbols=group, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                                       start=start, end=end, feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)
                df = client.get_stock_bars(req).df
                break
            except Exception as e:
                print(f"chunk {i}: {type(e).__name__} {str(e)[:100]}", flush=True)
                df = None
                time.sleep(10)
        if df is None or df.empty:
            failed += len(group)
            continue
        df = df.reset_index().rename(columns={"symbol": "ticker", "timestamp": "datetime"})
        df["datetime"] = df["datetime"].dt.tz_convert("America/New_York").dt.tz_localize(None)
        df = df.set_index("datetime").between_time("09:30", "15:55").reset_index()
        df[["datetime", "ticker", "open", "high", "low", "close", "volume"]].to_csv(
            Path(a.out) / f"chunk_{i:04d}.csv.gz", index=False)
        rows += len(df)
        print(f"{i + len(group)}/{len(tickers)} tickers, {rows:,} bars", flush=True)
        time.sleep(1)
    print(f"done: {rows:,} bars, {failed} tickers failed")


if __name__ == "__main__":
    main()
