"""Download 5-minute bars for SPY, QQQ and IWM from Alpaca into data/.

Needs ALPACA_API_KEY and ALPACA_SECRET_KEY in the environment (paper keys work).
The free plan allows full-market history as long as it is over 15 minutes old.

    python fetch_history.py --months 24
"""
import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

SYMBOLS = ("SPY", "QQQ", "IWM")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--months", type=int, default=24)
    p.add_argument("--out", default="data")
    p.add_argument("--symbols", default=",".join(SYMBOLS), help="comma-separated tickers")
    a = p.parse_args()

    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set. Add ALPACA_API_KEY and ALPACA_SECRET_KEY as repository secrets.")
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    end = datetime.now(timezone.utc) - timedelta(minutes=20)
    start = end - timedelta(days=30.5 * a.months)
    Path(a.out).mkdir(exist_ok=True)
    for sym in a.symbols.split(","):
        req = StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                               start=start, end=end, feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)
        df = client.get_stock_bars(req).df.droplevel(0).reset_index()
        df = df[["timestamp", "open", "high", "low", "close", "volume"]]
        df.to_csv(Path(a.out) / f"{sym}.csv", index=False)
        print(f"{sym}: {len(df)} bars, {df.timestamp.iloc[0]} to {df.timestamp.iloc[-1]}")


if __name__ == "__main__":
    main()
